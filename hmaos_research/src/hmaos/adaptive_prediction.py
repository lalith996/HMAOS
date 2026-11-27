"""Causal expert forecasts and delayed-feedback empirical interval adaptation.

Uses known online aggregation/calibration ideas; no novel-method claim or
distribution-free coverage guarantee is made for dependent field observations.
"""
from collections import defaultdict
from datetime import date, timedelta
import math
from statistics import mean, median

EXPERTS = ("persistence", "damped_trend", "bias_corrected")
PREDICTORS = EXPERTS + ("rolling_winner", "mixture")
WINDOW = 60
MIN_LABELS = 20


def quantile(errors, alpha):
    """Conservative finite-sample quantile; insufficient rank is unbounded."""
    values = sorted(errors)
    rank = math.ceil((len(values) + 1) * (1 - alpha))
    return values[rank - 1] if 0 < rank <= len(values) else None


def clip(value):
    return min(1., max(0., value))


def replay(group, delay=0):
    days = group["days"]
    observed = {r["date"]: r["target_vwc"] for r in days if r["target_vwc"] is not None}
    histories = {p: [] for p in PREDICTORS}
    alphas = {p: .10 for p in PREDICTORS}
    pending = {}
    incorporated = set()
    rows = []
    budgets = {p: 350. for p in PREDICTORS}
    for current in days:
        evaluated = current.get("evaluated", bool(current.get("crop")))
        day = date.fromisoformat(current["date"])
        cutoff = (day - timedelta(days=1 + delay)).isoformat()
        for forecast_date in sorted(pending):
            if forecast_date > cutoff or forecast_date in incorporated or forecast_date not in observed:
                continue
            past = pending[forecast_date]
            for p in PREDICTORS:
                signed = observed[forecast_date] - past["predictions"][p]
                recorded = past["intervals"][p]["adaptive"]
                if recorded is not None:
                    miss = float(abs(signed) > recorded)
                    alphas[p] = min(.5, max(.01, alphas[p] + .01 * (.10 - miss)))
                histories[p].append({"date": forecast_date, "error": abs(signed),
                                     "signed_error": signed, "age": past["age"]})
            incorporated.add(forecast_date)
        available = sorted(d for d in observed if d <= cutoff)
        last = available[-1] if available else None
        age = (day - date.fromisoformat(last)).days if last else None
        eligible = last is not None and age <= 30
        predictions, intervals, weights = {}, {}, {}
        if eligible:
            value = observed[last]
            previous = available[-3:]
            span = (date.fromisoformat(last) - date.fromisoformat(previous[0])).days
            slope = (value - observed[previous[0]]) / span if span else 0.
            slope = min(.02, max(-.02, slope))
            correction = median(r["signed_error"] for r in histories["persistence"][-20:]) if histories["persistence"] else 0.
            correction = min(.03, max(-.03, correction))
            predictions = {"persistence": value, "damped_trend": clip(value + .5 * slope * age),
                           "bias_corrected": clip(value + correction)}
            if len(histories["persistence"]) >= MIN_LABELS:
                losses = {p: mean(r["error"] for r in histories[p][-WINDOW:]) for p in EXPERTS}
                minimum = min(losses.values())
                raw = {p: math.exp(-(losses[p] - minimum) / .005) for p in EXPERTS}
                weights = {p: raw[p] / sum(raw.values()) for p in EXPERTS}
                winner = min(EXPERTS, key=lambda p: (losses[p], EXPERTS.index(p)))
                predictions["rolling_winner"] = predictions[winner]
                predictions["mixture"] = sum(weights[p] * predictions[p] for p in EXPERTS)
            else:
                weights = {p: float(p == "persistence") for p in EXPERTS}
                predictions["rolling_winner"] = predictions["mixture"] = value
            for p in PREDICTORS:
                errors = [r["error"] for r in histories[p][-WINDOW:]]
                intervals[p] = {"fixed": quantile(errors, .10) if len(errors) >= MIN_LABELS else None,
                                "adaptive": quantile(errors, alphas[p]) if len(errors) >= MIN_LABELS else None,
                                "alpha": alphas[p]}
            pending[current["date"]] = {"predictions": predictions, "intervals": intervals, "age": age}
        decisions = {}
        for p in PREDICTORS:
            radius = intervals[p]["adaptive"] if eligible else None
            issued = evaluated and radius is not None and radius <= .03
            request = max(0., (.25 - predictions[p]) * 150) if issued else 0.
            water = min(request, 8., budgets[p])
            budgets[p] -= water
            decisions[p] = {"issued": issued, "illustrative_water_mm": water, "remaining_mm": budgets[p]}
        # Context forecasts contribute later feedback but are never scored as evaluation.
        if evaluated:
            rows.append({"series_id": group["series_id"], "date": current["date"], "delay": delay,
                         "source_doi": group.get("source_doi"), "information_cutoff": cutoff,
                         "last_soil_on": last, "age_days": age, "eligible": eligible,
                         "target_vwc": current["target_vwc"], "predictions": predictions,
                         "intervals": intervals, "weights": weights, "decisions": decisions,
                         "feedback_count": len(histories["persistence"]),
                         "latest_feedback_date": histories["persistence"][-1]["date"] if histories["persistence"] else None})
    return rows


def summarize(rows):
    results = {}
    for p in PREDICTORS:
        scored = [r for r in rows if r["eligible"] and r["target_vwc"] is not None]
        errors = [r["predictions"][p] - r["target_vwc"] for r in scored]
        intervals = {}
        for calibration in ("fixed", "adaptive"):
            chosen = [r for r in scored if r["intervals"][p][calibration] is not None]
            intervals[calibration] = {"targets": len(chosen),
                "coverage": mean(abs(r["predictions"][p]-r["target_vwc"]) <= r["intervals"][p][calibration] for r in chosen) if chosen else None,
                "mean_width": mean(2*r["intervals"][p][calibration] for r in chosen) if chosen else None,
                "unbounded_or_warmup_targets": len(scored)-len(chosen)}
        issued = [r for r in rows if r["decisions"][p]["issued"]]
        measured = [r for r in issued if r["target_vwc"] is not None]
        ranking = {}
        rankable = sorted([r for r in rows if r["eligible"] and r["intervals"][p]["adaptive"] is not None],
                          key=lambda r: (r["intervals"][p]["adaptive"],r["series_id"],r["date"]))
        for fraction in (.4,.6,.8):
            retained=rankable[:int(fraction*len(rankable))]
            labeled=[r for r in retained if r["target_vwc"] is not None]
            ranking[str(fraction)]={"selected":len(retained),"scored":len(labeled),
                "risk":mean(abs(r["predictions"][p]-r["target_vwc"])>.03 for r in labeled) if labeled else None}
        results[p] = {"targets":len(scored),"mae":mean(abs(e) for e in errors) if errors else None,
            "rmse":math.sqrt(mean(e*e for e in errors)) if errors else None,"bias":mean(errors) if errors else None,
            "intervals":intervals,"issued":len(issued),"scored_issued":len(measured),
            "coverage_all_dates":len(issued)/len(rows) if rows else None,
            "risk":mean(abs(r["predictions"][p]-r["target_vwc"])>.03 for r in measured) if measured else None,
            "offline_ranking":ranking,
            "prediction_differences_from_persistence":sum(abs(r['predictions'][p]-r['predictions']['persistence'])>1e-12 for r in rows if r['eligible']),
            "illustrative_action_differences_from_persistence":sum(abs(r['decisions'][p]['illustrative_water_mm']-r['decisions']['persistence']['illustrative_water_mm'])>1e-12 for r in rows)}
    return results
