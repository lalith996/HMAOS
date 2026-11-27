"""Prespecified retrospective cotton subprofile alert and record-request replay.

Every method observes the same prior measurements. A request simulates making
the most recent delayed *past* record available at the current decision.
The archive does not measure communication delays or real request outcomes.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from math import sqrt

THRESHOLD = .65  # FAO cotton p extrapolated to the measured 40--120 cm subprofile
DELAY_DAYS = 10
QUERY_EVERY = 4
FP, FN, ABSTAIN, QUERY = 2.0, 4.0, .6, .12
VALUE_MARGIN = .05  # leave-one-development-experiment-out equal-year selection
METHODS = ("persistence", "cost", "query_abstain", "query_all", "near_threshold", "value_of_record")


def fit_residuals(records: list[dict]) -> list[float]:
    by_plot = defaultdict(list)
    for row in records:
        by_plot[(row["experiment"], row["plot"])].append(row)
    residuals = []
    for rows in by_plot.values():
        rows.sort(key=lambda r: r["date"])
        for previous, current in zip(rows, rows[1:]):
            age = (date.fromisoformat(current["date"]) - date.fromisoformat(previous["date"])).days
            if age > 0:
                residuals.append((current["depletion"] - previous["depletion"]) / sqrt(age))
    if len(residuals) < 100:
        raise ValueError("Insufficient development transitions")
    return sorted(residuals)


def make_cases(records: list[dict]) -> list[dict]:
    by_plot = defaultdict(list)
    for row in records:
        by_plot[(row["experiment"], row["plot"])].append(row)
    result = []
    for key, rows in by_plot.items():
        rows.sort(key=lambda r: r["date"])
        for index, current in enumerate(rows):
            today = date.fromisoformat(current["date"])
            older = [r for r in rows[:index] if (today - date.fromisoformat(r["date"])).days >= DELAY_DAYS]
            waiting = [r for r in rows[:index] if (today - date.fromisoformat(r["date"])).days < DELAY_DAYS]
            result.append({"experiment": key[0], "site": current["site"], "plot": key[1],
                           "date": current["date"], "index": index, "target": current["depletion"],
                           "last": older[-1]["depletion"] if older else None,
                           "last_date": older[-1]["date"] if older else None,
                           "pending": waiting[-1]["depletion"] if waiting else None,
                           "pending_date": waiting[-1]["date"] if waiting else None})
    return sorted(result, key=lambda r: (r["experiment"], r["plot"], r["date"]))


def probability(last: float | None, age: int | None, residuals: list[float]) -> float | None:
    if last is None or age is None or age <= 0:
        return None
    boundary = (THRESHOLD - last) / sqrt(age)
    return (1 + sum(r >= boundary for r in residuals)) / (len(residuals) + 2)


def choose(p: float | None) -> tuple[int | None, float]:
    if p is None:
        return None, ABSTAIN
    options = [(FP * (1-p), 1), (FN * p, 0), (ABSTAIN, None)]
    risk, advice = min(options, key=lambda item: (item[0], item[1] is None))
    return advice, risk


def info(case: dict, residuals: list[float], queried: bool = False) -> tuple[float | None, float]:
    source = case["pending"] if queried else case["last"]
    stamp = case["pending_date"] if queried else case["last_date"]
    if stamp is None:
        return None, ABSTAIN
    age = (date.fromisoformat(case["date"]) - date.fromisoformat(stamp)).days
    p = probability(source, age, residuals)
    return p, choose(p)[1]


def expected_record_value(case: dict, residuals: list[float]) -> float:
    """Expected Bayes risk reduction under the frozen empirical transition law."""
    if case["last"] is None or case["pending_date"] is None:
        return 0.0
    old_age = (date.fromisoformat(case["pending_date"]) - date.fromisoformat(case["last_date"])).days
    new_age = (date.fromisoformat(case["date"]) - date.fromisoformat(case["pending_date"])).days
    if old_age <= 0 or new_age <= 0:
        return 0.0
    pre_risk = info(case, residuals)[1]
    # Fixed 21 empirical quantiles make the calculation inexpensive and avoid
    # consulting the delayed observed value when deciding whether to request.
    samples = [residuals[round(i * (len(residuals)-1) / 20)] for i in range(21)]
    post_risk = sum(choose(probability(case["last"] + r*sqrt(old_age), new_age, residuals))[1]
                    for r in samples) / len(samples)
    return pre_risk - post_risk - QUERY


def decide(case: dict, residuals: list[float], method: str, token: bool) -> dict:
    if method not in METHODS:
        raise ValueError(method)
    before_p, _ = info(case, residuals)
    before_advice, _ = choose(before_p)
    can_query = token and case["pending_date"] is not None
    if method == "persistence":
        advice = int(case["last"] >= THRESHOLD) if case["last"] is not None else None
        queried = False
        p = before_p
    elif method == "cost":
        advice, queried, p = before_advice, False, before_p
    else:
        if method == "query_abstain":
            requested = before_advice is None
        elif method == "query_all":
            requested = True
        elif method == "near_threshold":
            requested = case["last"] is not None and abs(case["last"] - THRESHOLD) <= .1
        else:
            requested = expected_record_value(case, residuals) > VALUE_MARGIN
        queried = bool(can_query and requested)
        p = info(case, residuals, queried)[0]
        advice = choose(p)[0]
    return {"advice": advice, "queried": queried, "probability": p,
            "used_date": case["pending_date"] if queried else case["last_date"]}


def replay(cases: list[dict], residuals: list[float], method: str) -> list[dict]:
    output = []
    for case in cases:
        token = case["index"] % QUERY_EVERY == 0
        decision = decide(case, residuals, method, token)
        output.append({"case": case, "decision": decision})
    return output


def score(rows: list[dict]) -> dict:
    n = len(rows)
    false_alarm = missed = abstained = queries = correct = 0
    loss = 0.0
    for row in rows:
        event = row["case"]["target"] >= THRESHOLD
        advice = row["decision"]["advice"]
        queried = row["decision"]["queried"]
        queries += queried
        loss += QUERY * queried
        if advice is None:
            abstained += 1
            loss += ABSTAIN
        elif bool(advice) == event:
            correct += 1
        elif advice == 1:
            false_alarm += 1
            loss += FP
        else:
            missed += 1
            loss += FN
    return {"decisions": n, "positive_targets": sum(r["case"]["target"] >= THRESHOLD for r in rows),
            "correct": correct, "false_alarms": false_alarm, "missed_alerts": missed,
            "abstentions": abstained, "coverage": (n-abstained)/n if n else None,
            "queries": queries, "loss_per_decision": loss/n if n else None}
