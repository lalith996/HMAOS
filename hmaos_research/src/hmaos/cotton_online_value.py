"""Development-only delayed-feedback correction for cotton record value.

This is a revision after the first reserved test failed. The former reserved
F033/F105 seasons are therefore *development* data for this method.
"""

from __future__ import annotations

from collections import deque
from datetime import date, timedelta

from hmaos.cotton_decision import (DELAY_DAYS, QUERY, QUERY_EVERY, THRESHOLD,
                                   expected_record_value, info, choose)


def realized_loss(case: dict, residuals: list[float], queried: bool) -> float:
    p, _ = info(case, residuals, queried)
    advice, _ = choose(p)
    event = case["target"] >= THRESHOLD
    if advice is None:
        loss = .6
    elif bool(advice) == event:
        loss = 0.0
    elif advice == 1:
        loss = 2.0
    else:
        loss = 4.0
    return loss + (QUERY if queried else 0.0)


def eligible(case: dict) -> bool:
    return case["index"] % QUERY_EVERY == 0 and case["pending_date"] is not None


def feedback_record(case: dict, residuals: list[float]) -> dict:
    if not eligible(case):
        raise ValueError("Feedback requires an eligible historical request case")
    model = expected_record_value(case, residuals)
    actual = realized_loss(case, residuals, False) - realized_loss(case, residuals, True)
    return {"date": case["date"], "model": model, "realized": actual,
            "bias": actual-model}


def replay_online(cases: list[dict], residuals: list[float],
                  pseudo_count: int = 10, window_days: int = 60,
                  margin: float = .05) -> list[dict]:
    """Correct modeled request value using only matured earlier targets.

    At a decision on day t, feedback from day s is used only when s+10<=t.
    Every decision uses the same predecision evidence as the frozen policies.
    """
    ordered = sorted(cases, key=lambda c: (c["date"], c["experiment"], c["plot"]))
    pending_feedback: deque[dict] = deque()
    matured: deque[dict] = deque()
    result = []
    for case in ordered:
        now = date.fromisoformat(case["date"])
        while pending_feedback and date.fromisoformat(pending_feedback[0]["date"]) + timedelta(days=DELAY_DAYS) <= now:
            matured.append(pending_feedback.popleft())
        while matured and date.fromisoformat(matured[0]["date"]) < now-timedelta(days=window_days):
            matured.popleft()
        if eligible(case):
            base_value = expected_record_value(case, residuals)
            n = len(matured)
            correction = (sum(x["bias"] for x in matured) / (n+pseudo_count)) if n else 0.0
            value = base_value + correction
            queried = value > margin
        else:
            base_value = value = None
            correction = 0.0
            n = len(matured)
            queried = False
        p, _ = info(case, residuals, queried)
        advice, _ = choose(p)
        result.append({"case": case, "decision": {"advice": advice, "queried": queried,
            "probability": p, "used_date": case["pending_date"] if queried else case["last_date"],
            "model_value": base_value, "corrected_value": value,
            "matured_feedback": n, "bias_correction": correction}})
        if eligible(case):
            pending_feedback.append(feedback_record(case, residuals))
    return sorted(result, key=lambda r: (r["case"]["experiment"], r["case"]["plot"], r["case"]["date"]))


def replay_empirical_selector(cases: list[dict], residuals: list[float],
                              min_feedback: int = 8, window_days: int = 60,
                              margin: float = 0.0) -> list[dict]:
    """Select request-all versus no-request from matured counterfactual loss.

    The eventual measurement reveals the loss of both actions, so this is
    full-information online selection; it does not use a current target.
    """
    ordered = sorted(cases, key=lambda c: (c["date"], c["experiment"], c["plot"]))
    pending: deque[dict] = deque()
    matured: deque[dict] = deque()
    result = []
    for case in ordered:
        now = date.fromisoformat(case["date"])
        while pending and date.fromisoformat(pending[0]["date"]) + timedelta(days=DELAY_DAYS) <= now:
            matured.append(pending.popleft())
        while matured and date.fromisoformat(matured[0]["date"]) < now-timedelta(days=window_days):
            matured.popleft()
        mean_gain = sum(x["realized"] for x in matured)/len(matured) if matured else 0.0
        queried = eligible(case) and len(matured) >= min_feedback and mean_gain > margin
        p, _ = info(case, residuals, bool(queried))
        advice, _ = choose(p)
        result.append({"case": case, "decision": {"advice": advice, "queried": bool(queried),
            "probability": p, "used_date": case["pending_date"] if queried else case["last_date"],
            "matured_feedback": len(matured), "mean_realized_gain": mean_gain}})
        if eligible(case):
            pending.append(feedback_record(case, residuals))
    return sorted(result, key=lambda r: (r["case"]["experiment"], r["case"]["plot"], r["case"]["date"]))
