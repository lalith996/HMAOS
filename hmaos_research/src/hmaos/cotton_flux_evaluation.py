"""Shared development and reserved evaluation; no reserved tuning logic."""
from math import sqrt

from hmaos.cotton_decision import (METHODS, THRESHOLD, fit_residuals, make_cases,
                                   replay, score, choose)
from hmaos.cotton_flux_model import fit, transitions, replay_flux, replay_flux_online
from hmaos.cotton_online_value import replay_online, replay_empirical_selector

CANDIDATES = {"flux": None, "flux_online_10_45": (10, 45),
              "flux_online_20_60": (20, 60), "flux_online_40_90": (40, 90)}
BASELINES = (*METHODS, "fixed_flux", "flux_no_abstention", "training_climatology", "always_abstain")


def train(records, root):
    model = fit(root, records)
    # This coefficient pair was identified during inspected development work.
    # It is a deliberately strong development-informed comparator, not a prior.
    fixed = {"eto_coefficient": .3, "water_coefficient": -.3}
    fixed["residuals"] = sorted((dy-.3*x[0]+.3*x[1])/sqrt(days)
                                for x, dy, days in transitions(root, records))
    return {"flux": model, "fixed": fixed, "residuals": fit_residuals(records),
            "climatology": sum(r["depletion"] >= THRESHOLD for r in records)/len(records)}


def evaluate(records, root, fitted, include_rejected=False):
    cases = make_cases(records)
    results = {m: replay(cases, fitted["residuals"], m) for m in METHODS}
    results["flux"] = replay_flux(records, root, fitted["flux"])
    results["fixed_flux"] = replay_flux(records, root, fitted["fixed"])
    for name, setting in CANDIDATES.items():
        if setting:
            results[name] = replay_flux_online(records, root, fitted["flux"], *setting)
    results["flux_no_abstention"] = [{"case": r["case"], "decision": {
        **r["decision"], "advice": None if r["decision"]["probability"] is None
        else int(2*(1-r["decision"]["probability"]) <= 4*r["decision"]["probability"])}}
        for r in results["flux"]]
    for name, p in (("training_climatology", fitted["climatology"]), ("always_abstain", None)):
        results[name] = [{"case": c, "decision": {"advice": choose(p)[0],
                         "queried": False, "probability": p, "used_date": None}} for c in cases]
    if include_rejected:
        results["request_online"] = replay_online(cases, fitted["residuals"])
        results["request_empirical"] = replay_empirical_selector(cases, fitted["residuals"])
        # Retain the previously inspected fixed probability blend grid.
        for weight in (.25, .5, .75):
            rows = []
            for plain, flux in zip(results["cost"], results["flux"]):
                a, b = plain["decision"]["probability"], flux["decision"]["probability"]
                p = None if a is None or b is None else (1-weight)*a+weight*b
                rows.append({"case": plain["case"], "decision": {
                    "probability": p, "advice": choose(p)[0], "queried": False,
                    "used_date": plain["case"]["last_date"]}})
            results[f"blend_{weight}"] = rows
    return results


def metrics(rows):
    out = score(rows)
    usable = [r for r in rows if r["decision"]["probability"] is not None]
    out["probability_count"] = len(usable)
    out["brier_on_available"] = sum((r["decision"]["probability"] -
                  (r["case"]["target"] >= THRESHOLD))**2 for r in usable)/len(usable) if usable else None
    out["error_rate_on_issued"] = ((out["false_alarms"]+out["missed_alerts"])/
                                   (out["decisions"]-out["abstentions"])) if out["coverage"] else None
    out["abstained_positive_targets"] = sum(r["decision"]["advice"] is None and
                                r["case"]["target"] >= THRESHOLD for r in rows)
    out["forecast_unavailable"] = sum(r["decision"]["probability"] is None for r in rows)
    return out


def diagnostic_curves(results, selected):
    """Descriptive rank curves on the common probability-available subset.

    Ranking uses forecast probability, never targets. The number retained uses
    the whole evaluation batch: these are retrospective diagnostics, not online
    policies or a tuning source for the frozen decision rule.
    """
    names = list(dict.fromkeys(("cost", "query_all", "fixed_flux", selected)))
    common = [i for i in range(len(results[names[0]])) if
              all(results[n][i]["decision"]["probability"] is not None for n in names)]
    curves = {}
    for name in names:
        rows = [results[name][i] for i in common]
        rows.sort(key=lambda r: min(2*(1-r["decision"]["probability"]), 4*r["decision"]["probability"]))
        curves[name] = []
        for fraction in (.2, .4, .6, .8, 1.):
            n = max(1, int(len(rows)*fraction)) if rows else 0
            chosen = rows[:n]
            errors = loss = 0
            for r in chosen:
                p = r["decision"]["probability"]
                a = int(2*(1-p) <= 4*p)
                event = r["case"]["target"] >= THRESHOLD
                errors += a != event
                loss += (2 if a else 4) * (a != event)
            curves[name].append({"coverage_fraction_of_common": n/len(rows) if rows else None,
                                 "issued": n, "errors": errors,
                                 "error_rate": errors/n if n else None,
                                 "classification_loss_per_issued": loss/n if n else None})
    return {"common_cases": len(common), "query_fee_excluded_from_classification_curve": True,
            "curves": curves}


def sensitivity(results, selected):
    """Refit no parameters; reissue no-query advice using alternative stated costs."""
    output = {}
    for fn in (2., 4., 8.):
        for abstain in (.3, .6, 1.):
            key = f"false_alarm=2,miss={fn},abstain={abstain}"
            output[key] = {}
            for name in dict.fromkeys(("cost", "fixed_flux", selected)):
                total = issued = 0
                for row in results[name]:
                    p = row["decision"]["probability"]
                    if p is None:
                        a = None
                    else:
                        a = min(((2*(1-p), 1), (fn*p, 0), (abstain, None)),
                                key=lambda v: (v[0], v[1] is None))[1]
                    event = row["case"]["target"] >= THRESHOLD
                    issued += a is not None
                    total += abstain if a is None else (2 if a else fn)*(a != event)
                output[key][name] = {"loss": total/len(results[name]),
                                     "coverage": issued/len(results[name])}
    return output
