"""Frozen cost-sensitive evidence-value policy for point-sensor advice.

All values supplied to decisions are dated past observations. The current target is
used only by the evaluation scorer, never by the policy.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta
from math import ceil, isfinite, sqrt
from typing import Iterable


DELAYS = (0, 1, 3)
PRIMARY_DELAY = 1
FALSE_POSITIVE_COST = 2.0
FALSE_NEGATIVE_COST = 4.0
ABSTAIN_COST = 0.60
QUERY_COST = 0.12
MAX_AGE = 30
QUERY_PERIOD = 5
MIN_RESIDUALS = 20
MIN_BAND_QUERIES = 10
MIN_POOLED_QUERIES = 20
METHODS = (
    "persistence", "age_one", "interval_stable", "loss_no_query",
    "query_every_abstention", "cev",
)


def finite_quantile(values: Iterable[float], fraction: float) -> float:
    ordered = sorted(float(v) for v in values if v is not None and isfinite(v))
    if not ordered:
        raise ValueError("No finite values")
    return ordered[max(0, ceil(fraction * len(ordered)) - 1)]


def age_band(age: int | None) -> str:
    if age is None:
        return "unavailable"
    if age <= 1:
        return "1"
    if age <= 3:
        return "2_3"
    if age <= 7:
        return "4_7"
    return "8_30"


def _valid_history(rows: list[dict], index: int, extra_delay: int) -> list[dict]:
    decision_date = date.fromisoformat(rows[index]["date"])
    cutoff = decision_date - timedelta(days=1 + extra_delay)
    return [r for r in rows[:index] if r["value"] is not None and date.fromisoformat(r["date"]) <= cutoff]


def dated_case(rows: list[dict], index: int, extra_delay: int) -> dict:
    """Make the information clock explicit; no test-day target enters history."""
    decision_date = date.fromisoformat(rows[index]["date"])
    history = _valid_history(rows, index, extra_delay)
    nominal = _valid_history(rows, index, 0)
    last = history[-1] if history else None
    pending = nominal[-1] if nominal and (last is None or nominal[-1]["date"] > last["date"]) else None
    age = (decision_date - date.fromisoformat(last["date"])).days if last else None
    if age is not None and age > MAX_AGE:
        last = None
        age = None
    return {
        "date": rows[index]["date"], "target": rows[index]["value"],
        "source_date": last["date"] if last else None,
        "last_value": last["value"] if last else None,
        "age": age,
        "pending_date": pending["date"] if pending else None,
        "pending_value": pending["value"] if pending else None,
        "delay": extra_delay,
    }


def fit_residuals(rows: list[dict], delay: int) -> list[float]:
    residuals = []
    for i, row in enumerate(rows):
        if row["value"] is None:
            continue
        case = dated_case(rows, i, delay)
        if case["last_value"] is not None:
            residuals.append((row["value"] - case["last_value"]) / sqrt(case["age"]))
    return residuals


def dry_probability(case: dict, threshold: float, residuals: list[float]) -> float | None:
    if case["last_value"] is None or len(residuals) < MIN_RESIDUALS:
        return None
    cut = (threshold - case["last_value"]) / sqrt(case["age"])
    return (1 + sum(e < cut for e in residuals)) / (len(residuals) + 2)


def _loss_action(case: dict, threshold: float, residuals: list[float]) -> dict:
    p = dry_probability(case, threshold, residuals)
    if p is None:
        return {"advice": None, "probability_dry": None, "predicted_loss": ABSTAIN_COST}
    choices = ((FALSE_POSITIVE_COST * (1 - p), 1), (FALSE_NEGATIVE_COST * p, 0))
    predicted_loss, action = min(choices, key=lambda item: (item[0], item[1]))
    if predicted_loss >= ABSTAIN_COST:
        return {"advice": None, "probability_dry": p, "predicted_loss": ABSTAIN_COST}
    return {"advice": action, "probability_dry": p, "predicted_loss": predicted_loss}


def queried_case(case: dict) -> dict:
    if case["pending_date"] is None or case["pending_date"] >= case["date"]:
        raise ValueError("No valid past pending record")
    age = (date.fromisoformat(case["date"]) - date.fromisoformat(case["pending_date"])).days
    return dict(case, source_date=case["pending_date"], last_value=case["pending_value"], age=age)


def fit_policy(calibration_rows: list[dict], delay: int) -> dict:
    """First two thirds fit residuals; last third estimates query value."""
    if len(calibration_rows) < 30:
        raise ValueError("At least 30 calibration dates are required")
    valid = [r["value"] for r in calibration_rows if r["value"] is not None]
    if len(valid) < 30:
        raise ValueError("At least 30 measured calibration targets are required")
    threshold = finite_quantile(valid, .25)
    split = max(20, int(len(calibration_rows) * 2 / 3))
    residuals = fit_residuals(calibration_rows[:split], delay)
    if len(residuals) < MIN_RESIDUALS:
        raise ValueError("Insufficient dated calibration residuals")
    query_losses: dict[str, list[float]] = defaultdict(list)
    # Cases are formed from the full calibration history, while their targets
    # are never used to estimate the post-query value.
    for i in range(split, len(calibration_rows)):
        case = dated_case(calibration_rows, i, delay)
        if case["pending_date"] is None or _loss_action(case, threshold, residuals)["advice"] is not None:
            continue
        updated = _loss_action(queried_case(case), threshold, residuals)
        query_losses[age_band(case["age"])].append(updated["predicted_loss"])
    pooled = [v for values in query_losses.values() for v in values]
    return {
        "threshold": threshold, "residuals": residuals, "delay": delay,
        "query_value_by_age_band": {
            band: sum(values) / len(values) for band, values in query_losses.items()
            if len(values) >= MIN_BAND_QUERIES
        },
        "query_support_by_age_band": {band: len(values) for band, values in query_losses.items()},
        "query_value_pooled": sum(pooled) / len(pooled) if len(pooled) >= MIN_POOLED_QUERIES else None,
        "query_support_pooled": len(pooled),
        "residual_support": len(residuals),
        "calibration_dates": len(calibration_rows),
    }


def query_value(case: dict, fitted: dict) -> float | None:
    band = age_band(case["age"])
    return fitted["query_value_by_age_band"].get(band, fitted["query_value_pooled"])


def interval_action(case: dict, fitted: dict) -> int | None:
    if case["last_value"] is None:
        return None
    residuals = fitted["residuals"]
    if len(residuals) < MIN_RESIDUALS:
        return None
    width = finite_quantile((abs(v) for v in residuals), .90) * sqrt(case["age"])
    lower = max(0.0, case["last_value"] - width)
    upper = min(1.0, case["last_value"] + width)
    threshold = fitted["threshold"]
    return 1 if upper < threshold else 0 if lower >= threshold else None


def decide(case: dict, fitted: dict, method: str, token_available: bool = True) -> dict:
    """One decision. The caller owns the method-specific sequential token bucket."""
    if method not in METHODS:
        raise ValueError(method)
    threshold = fitted["threshold"]
    residuals = fitted["residuals"]
    queried = False
    action = None
    predicted_loss = None
    if method == "persistence":
        action = int(case["last_value"] < threshold) if case["last_value"] is not None else None
    elif method == "age_one":
        action = int(case["last_value"] < threshold) if case["last_value"] is not None and case["age"] <= 1 else None
    elif method == "interval_stable":
        action = interval_action(case, fitted)
    else:
        first = _loss_action(case, threshold, residuals)
        action = first["advice"]
        predicted_loss = first["predicted_loss"]
        should_query = method in ("query_every_abstention", "cev") and action is None and token_available and case["pending_date"] is not None
        if should_query and method == "cev":
            estimate = query_value(case, fitted)
            should_query = estimate is not None and QUERY_COST + estimate < ABSTAIN_COST
        if should_query:
            queried = True
            second = _loss_action(queried_case(case), threshold, residuals)
            action = second["advice"]
            predicted_loss = second["predicted_loss"]
    return {
        "advice": action, "issued": action is not None, "queried": queried,
        "query_cost": QUERY_COST if queried else 0.0,
        "source_date": case["pending_date"] if queried else case["source_date"],
        "predicted_min_loss": predicted_loss,
    }


def run_method(rows: list[dict], start_index: int, fitted: dict, delay: int, method: str) -> list[dict]:
    """Score a suffix with full past history; refill on test dates 1, 6, 11, ..."""
    decisions = []
    spent_in_period = False
    for index in range(start_index, len(rows)):
        if (index - start_index) % QUERY_PERIOD == 0:
            spent_in_period = False
        case = dated_case(rows, index, delay)
        decision = decide(case, fitted, method, token_available=not spent_in_period)
        if decision["queried"]:
            spent_in_period = True
        decisions.append(dict(case=case, decision=decision))
    return decisions


def score(decisions: list[dict], threshold: float) -> dict:
    measured = [item for item in decisions if item["case"]["target"] is not None]
    def loss(item: dict) -> float:
        target = item["case"]["target"]
        action = item["decision"]["advice"]
        if action is None:
            return ABSTAIN_COST
        return (FALSE_POSITIVE_COST if action == 1 and target >= threshold else
                FALSE_NEGATIVE_COST if action == 0 and target < threshold else 0.0)
    issued = [v for v in decisions if v["decision"]["issued"]]
    scored_issued = [v for v in measured if v["decision"]["issued"]]
    positive = [v for v in measured if v["case"]["target"] < threshold]
    queries = sum(v["decision"]["queried"] for v in decisions)
    return {
        "dates": len(decisions), "measured_targets": len(measured),
        "issued": len(issued), "scored_issued": len(scored_issued),
        "coverage_all_dates": len(issued) / len(decisions) if decisions else None,
        "coverage_measured_dates": len(scored_issued) / len(measured) if measured else None,
        "positive_reference_targets": len(positive),
        "positive_reference_prevalence": len(positive) / len(measured) if measured else None,
        "policy_disagreement_scored": sum(int(v["decision"]["advice"] != int(v["case"]["target"] < threshold)) for v in scored_issued) / len(scored_issued) if scored_issued else None,
        "false_positive_advice": sum(v["decision"]["advice"] == 1 and v["case"]["target"] >= threshold for v in scored_issued),
        "missed_positive_reference": sum(v["decision"]["advice"] != 1 for v in positive),
        "queries": queries, "query_cost_total": QUERY_COST * queries,
        "mean_declared_loss_measured_dates": (sum(loss(v) for v in measured) + QUERY_COST * queries) / len(measured) if measured else None,
    }
