"""Dated moisture-alert replay for an applied decision-reliability case study.

The alert is a within-series low-moisture proxy. It is not an irrigation volume
or a claim that a crop requires water. All decision features predate the target.
"""

from __future__ import annotations

from datetime import date, timedelta
from math import ceil, sqrt


DELAYS = (0, 1, 3)
PRIMARY_DELAY = 1
METHODS = ("persistence", "cost_persistence", "query_persistence", "cost_trend", "query_trend", "calibrated_query", "online_query")
FP_COST, FN_COST, ABSTAIN_COST, QUERY_COST = 2.0, 4.0, .60, .12
QUERY_PERIOD, MAX_AGE = 5, 30
QUERY_MARGIN_GRID = (-1.0, .01, .025, .05, .10, .25, .50, 1.0, 2.0, None)  # None = always eligible
ONLINE_WINDOW_DAYS = 60
ONLINE_MIN_RESIDUALS = 20


def quantile(values: list[float], fraction: float) -> float:
    if not values:
        raise ValueError("Empty quantile")
    ordered = sorted(values)
    return ordered[max(0, ceil(len(ordered) * fraction) - 1)]


def make_case(rows: list[dict], index: int, delay: int) -> dict:
    now = date.fromisoformat(rows[index]["date"])
    arrived_cutoff = now - timedelta(days=1 + delay)
    nominal_cutoff = now - timedelta(days=1)
    arrived = [r for r in rows[:index] if r["value"] is not None and date.fromisoformat(r["date"]) <= arrived_cutoff]
    nominal = [r for r in rows[:index] if r["value"] is not None and date.fromisoformat(r["date"]) <= nominal_cutoff]
    last = arrived[-1] if arrived else None
    previous = arrived[-2] if len(arrived) >= 2 else None
    age = (now - date.fromisoformat(last["date"])).days if last else None
    if age is not None and age > MAX_AGE:
        last, previous, age = None, None, None
    pending = nominal[-1] if nominal and (last is None or nominal[-1]["date"] > last["date"]) else None
    return {"date": rows[index]["date"], "target": rows[index]["value"],
            "source_date": last["date"] if last else None, "last_value": last["value"] if last else None,
            "previous_date": previous["date"] if previous else None,
            "previous_value": previous["value"] if previous else None,
            "pending_date": pending["date"] if pending else None,
            "pending_value": pending["value"] if pending else None, "age": age}


def after_query(case: dict) -> dict:
    if case["pending_date"] is None or case["pending_date"] >= case["date"]:
        raise ValueError("No earlier pending record")
    return dict(case, previous_date=case["source_date"], previous_value=case["last_value"],
                source_date=case["pending_date"], last_value=case["pending_value"],
                age=(date.fromisoformat(case["date"]) - date.fromisoformat(case["pending_date"])).days)


def predict(case: dict, model: str, scale: float) -> float | None:
    value = case["last_value"]
    if value is None:
        return None
    if model == "persistence" or case["previous_value"] is None:
        return value
    gap = (date.fromisoformat(case["source_date"]) - date.fromisoformat(case["previous_date"])).days
    if gap <= 0:
        raise ValueError("History not chronological")
    slope = (value - case["previous_value"]) / gap
    cap = .10 * scale
    slope = min(cap, max(-cap, slope))
    return max(0.0, value + slope * case["age"])


def fit(rows: list[dict], delay: int) -> dict:
    """Threshold uses calibration only; signed errors use its first 2/3."""
    valid = [r["value"] for r in rows if r["value"] is not None]
    if len(rows) < 30 or len(valid) < 30:
        raise ValueError("Fewer than 30 calibration dates or measurements")
    threshold = quantile(valid, .25)
    scale = max(quantile(valid, .75) - quantile(valid, .25), 1e-6)
    split = max(20, int(len(rows) * 2 / 3))
    residuals = {"persistence": [], "trend": []}
    for i in range(split):
        if rows[i]["value"] is None:
            continue
        case = make_case(rows[:split], i, delay)
        if case["last_value"] is None:
            continue
        for model in residuals:
            forecast = predict(case, model, scale)
            residuals[model].append((rows[i]["value"] - forecast) / sqrt(case["age"]))
    if min(len(v) for v in residuals.values()) < 20:
        raise ValueError("Fewer than 20 dated residuals")
    fitted = {"threshold": threshold, "scale": scale, "residuals": residuals,
            "delay": delay, "calibration_dates": len(rows),
            "residual_support": {model: len(v) for model, v in residuals.items()}}
    # Select a query margin on the last calibration third only. The grid
    # contains never (-1) and always (inf) as explicit simple comparators.
    candidate_scores = []
    for margin in QUERY_MARGIN_GRID:
        fitted["query_margin"] = margin
        metrics = score(run(rows, split, fitted, delay, "calibrated_query"), threshold)
        candidate_scores.append({"margin": margin, "loss": metrics["loss_per_measured_date"],
                                 "queries": metrics["queries"], "measured_dates": metrics["measured_targets"]})
    supported = [item for item in candidate_scores if item["loss"] is not None]
    fitted["query_margin"] = min(
        supported, key=lambda item: (item["loss"], item["queries"],
                                     float("inf") if item["margin"] is None else item["margin"])
    )["margin"] if supported else -1.0
    fitted["selection_calibration"] = {"start_index": split, "candidate_scores": candidate_scores}
    return fitted


def action(case: dict, fitted: dict, model: str) -> dict:
    forecast = predict(case, model, fitted["scale"])
    if forecast is None:
        return {"advice": None, "probability_low": None, "forecast": None}
    errors = fitted["residuals"][model]
    cut = (fitted["threshold"] - forecast) / sqrt(case["age"])
    probability = (1 + sum(error < cut for error in errors)) / (len(errors) + 2)
    choices = ((FP_COST * (1 - probability), 1), (FN_COST * probability, 0))
    best_loss, best = min(choices, key=lambda item: (item[0], item[1]))
    return {"advice": best if best_loss < ABSTAIN_COST else None,
            "probability_low": probability, "forecast": forecast}


def decide(case: dict, fitted: dict, method: str, token_available: bool) -> dict:
    if method not in METHODS:
        raise ValueError(method)
    model = "trend" if "trend" in method else "persistence"
    if method == "persistence":
        advice = int(case["last_value"] < fitted["threshold"]) if case["last_value"] is not None else None
        return {"advice": advice, "queried": False, "source_date": case["source_date"],
                "age_after": case["age"], "forecast": case["last_value"], "probability_low": None}
    first = action(case, fitted, model)
    can_query = method.startswith("query_") or method in ("calibrated_query", "online_query")
    margin = (abs(case["last_value"] - fitted["threshold"]) / fitted["scale"]
              if case["last_value"] is not None else float("inf"))
    margin_allowed = (method != "calibrated_query" or fitted["query_margin"] is None or
                      margin <= fitted["query_margin"])
    queried = can_query and margin_allowed and first["advice"] is None and token_available and case["pending_date"] is not None
    updated = after_query(case) if queried else case
    chosen = action(updated, fitted, model) if queried else first
    return {"advice": chosen["advice"], "queried": queried,
            "source_date": case["pending_date"] if queried else case["source_date"],
            "age_after": updated["age"], "forecast": chosen["forecast"],
            "probability_low": chosen["probability_low"]}


def online_residuals(rows: list[dict], index: int, delay: int, scale: float) -> list[float]:
    """Use only labels whose arrival date precedes the current decision."""
    now = date.fromisoformat(rows[index]["date"])
    earliest = now - timedelta(days=ONLINE_WINDOW_DAYS)
    latest = now - timedelta(days=1 + delay)
    result = []
    for i in range(index):
        stamp = date.fromisoformat(rows[i]["date"])
        if not earliest <= stamp <= latest or rows[i]["value"] is None:
            continue
        historical = make_case(rows, i, delay)
        predicted = predict(historical, "persistence", scale)
        if predicted is not None:
            result.append((rows[i]["value"] - predicted) / sqrt(historical["age"]))
    return result


def run(rows: list[dict], start: int, fitted: dict, delay: int, method: str) -> list[dict]:
    output = []
    used = False
    for index in range(start, len(rows)):
        if (index - start) % QUERY_PERIOD == 0:
            used = False
        case = make_case(rows, index, delay)
        active = fitted
        if method == "online_query":
            recent = online_residuals(rows, index, delay, fitted["scale"])
            if len(recent) >= ONLINE_MIN_RESIDUALS:
                active = dict(fitted, residuals=dict(fitted["residuals"], persistence=recent))
        decision = decide(case, active, method, not used)
        used |= decision["queried"]
        output.append({"case": case, "decision": decision})
    return output


def score(items: list[dict], threshold: float) -> dict:
    measured = [r for r in items if r["case"]["target"] is not None]
    queried = sum(r["decision"]["queried"] for r in items)
    total = QUERY_COST * queried
    for row in measured:
        target, advice = row["case"]["target"], row["decision"]["advice"]
        total += (ABSTAIN_COST if advice is None else
                  FP_COST if advice == 1 and target >= threshold else
                  FN_COST if advice == 0 and target < threshold else 0.0)
    return {"dates": len(items), "measured_targets": len(measured),
            "issued": sum(r["decision"]["advice"] is not None for r in items),
            "queries": queried, "positive_reference": sum(r["case"]["target"] < threshold for r in measured),
            "missed_positive": sum(r["case"]["target"] < threshold and r["decision"]["advice"] != 1 for r in measured),
            "false_positive": sum(r["case"]["target"] >= threshold and r["decision"]["advice"] == 1 for r in measured),
            "loss_per_measured_date": total / len(measured) if measured else None,
            "brier_on_available_predictions": (
                sum((r["decision"].get("probability_low") - int(r["case"]["target"] < threshold)) ** 2
                    for r in measured if r["decision"].get("probability_low") is not None) /
                sum(r["decision"].get("probability_low") is not None for r in measured)
                if any(r["decision"].get("probability_low") is not None for r in measured) else None),
            "prediction_count": sum(r["decision"].get("probability_low") is not None for r in measured)}
