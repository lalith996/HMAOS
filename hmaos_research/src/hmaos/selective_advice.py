"""Dated prediction and selective advice; measured labels never enter decisions."""
from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta
import gzip
import json
import math
from pathlib import Path
import random
import subprocess
from statistics import mean
import time

import numpy as np

from .agents import coordinate
from .flanders import DOI
from .sources import sha256
from .twin import Action

FEATURES = ("last_vwc", "age_days", "prior_slope", "prior_sd", "known_rain", "known_irrigation",
            "known_eto", "rain_mean_7", "irrigation_mean_7", "eto_mean_7", "rain_sd_7", "eto_sd_7",
            "season_sin", "season_cos")
METHODS = ("no_gate", "age_1", "age_3", "age_7", "age_calibrated", "uncertainty_only", "combined", "hmaos_combined")
DELAYS = (0, 1, 3)
TOLERANCE = .03
MAX_RISK = .10


def dated_case(group: dict, index: int, delay: int) -> dict:
    """Only historical records supply features, including under delayed arrival."""
    day = group["days"][index]
    decision = date.fromisoformat(day["date"])
    cutoff = decision - timedelta(days=1 + delay)
    history = [r for r in group["days"][:index] if r["target_vwc"] is not None
               and date.fromisoformat(r["date"]) <= cutoff]
    case = {k: group[k] for k in ("series_id", "sensor", "year", "location", "partition")}
    case.update(date=day["date"], delay=delay, crop=day["crop"], target_vwc=day["target_vwc"],
                target_timestamps=day["target_timestamps"], source_doi=DOI, unit="m3/m3",
                features=None, exclusion=None, information_cutoff=(decision-timedelta(days=1)).isoformat())
    if not history:
        case["exclusion"] = "no_arrived_soil_observation"
        return case
    last = history[-1]
    age = (decision - date.fromisoformat(last["date"])).days
    case.update(last_soil_on=last["date"], soil_available_on=(date.fromisoformat(last["date"])
                + timedelta(days=1+delay)).isoformat(), age_days=age)
    if age > 30:
        case["exclusion"] = "soil_age_over_30_days"
        return case
    by_date = {r["date"]: r for r in group["days"][:index]}
    window = [by_date.get((decision-timedelta(days=i)).isoformat()) for i in range(1,8)]
    cumulative = [by_date.get((decision-timedelta(days=i)).isoformat()) for i in range(1,age)]
    if any(r is None or any(r[k] is None or r[k] < 0 for k in ("rain", "eto", "irrigation"))
           for r in window+cumulative):
        case["exclusion"] = "missing_or_invalid_historical_water_input"
        return case
    previous = history[-3:]
    values = [r["target_vwc"] for r in previous]
    span = (date.fromisoformat(last["date"]) - date.fromisoformat(previous[0]["date"])).days
    slope = (values[-1]-values[0])/span if span else 0.
    seasonal = 2*math.pi*decision.timetuple().tm_yday/365.25
    x = [values[-1], float(age), slope, float(np.std(values))]
    x += [sum(r[k] for r in cumulative) for k in ("rain", "irrigation", "eto")]
    x += [mean(r[k] for r in window) for k in ("rain", "irrigation", "eto")]
    x += [float(np.std([r[k] for r in window])) for k in ("rain", "eto")]
    x += [math.sin(seasonal), math.cos(seasonal)]
    case["features"] = x
    return case


def build_cases(series):
    cases = []
    for group in series:
        for index, row in enumerate(group["days"]):
            if row["crop"]:
                for delay in DELAYS:
                    cases.append(dated_case(group, index, delay))
    return sorted(cases, key=lambda r: (r["partition"],r["series_id"],r["date"],r["delay"]))


def fit_ridge(x, y, penalty=10.):
    x = np.asarray(x, dtype=float)
    center, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale < 1e-9] = 1.
    z = np.column_stack([np.ones(len(x)), (x-center)/scale])
    reg = np.eye(z.shape[1])*penalty
    reg[0,0] = 0
    coefficient = np.linalg.solve(z.T@z+reg,z.T@np.asarray(y))
    return {"center":center.tolist(),"scale":scale.tolist(),"coefficient":coefficient.tolist(),
            "penalty":penalty,"training_rows":len(x)}


def ridge_predict(model, x):
    return float(model["coefficient"][0]+np.dot((np.asarray(x)-model["center"])/model["scale"],
                                             model["coefficient"][1:]))


def predict(model, features):
    return min(1.,max(.01,features[0]+ridge_predict(model,features)))


def error_features(x, predicted, model, combined):
    features = [abs(x[2]),x[3],x[10],x[11],abs(predicted-x[0]),x[7],x[8]]
    if combined:
        z = (np.asarray(x)-model["center"])/model["scale"]
        distance = float(np.sqrt(np.mean(np.maximum(np.abs(z)-3,0)**2)))
        features += [x[1],distance]
    return features


def error_scale(model, x):
    return min(.5,max(.001,math.exp(min(0.,max(-20.,ridge_predict(model,x))))))


def finite_quantile(values, coverage=.9):
    ordered = sorted(values)
    if not ordered:
        raise ValueError("No calibration residuals")
    rank = math.ceil((len(ordered)+1)*coverage)
    return ordered[min(rank,len(ordered))-1]


def eligible_labeled(cases):
    return [r for r in cases if r["features"] is not None and r["target_vwc"] is not None]


def age_bucket(age):
    return str(int(age)) if age<=3 else ("4_7" if age<=7 else "8_30")


def training_temporal_split(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["series_id"]].append(row)
    early, late = [], []
    boundaries = {}
    for key, items in sorted(groups.items()):
        dates = sorted({r["date"] for r in items})
        split = max(1,min(len(dates)-1,int(len(dates)*.6)))
        boundary = dates[split]
        boundaries[key] = boundary
        early.extend(r for r in items if r["date"] < boundary)
        late.extend(r for r in items if r["date"] >= boundary)
    return early,late,boundaries


def select_threshold(scored):
    """Calibration-only empirical screen; no formal deployment risk guarantee."""
    groups = sorted({r["location"] for r in scored})
    widths = [r["half_width"] for r in scored]
    grid = sorted(set(float(v) for v in np.quantile(widths,np.linspace(0,1,21))))
    candidates = []
    for threshold in grid:
        admitted = [r for r in scored if r["half_width"] <= min(threshold,TOLERANCE)]
        per_group = {}
        for location in groups:
            chosen = [r for r in admitted if r["location"] == location]
            per_group[location] = {"scored_issued":len(chosen),"risk":mean(r["error"]>TOLERANCE for r in chosen)
                                   if chosen else None}
        qualifies = all(v["scored_issued"] >= 20 and v["risk"] <= MAX_RISK for v in per_group.values())
        candidates.append({"threshold":min(threshold,TOLERANCE),"issued":len(admitted),
                           "qualifies":qualifies,"by_location":per_group})
    feasible = [r for r in candidates if r["qualifies"]]
    best = max(feasible,key=lambda r:(r["issued"],-r["threshold"])) if feasible else None
    return {"selected":best["threshold"] if best else None,"candidates":candidates,
            "meaning":"empirical calibration screen, not independently guaranteed risk control"}


def fit_bundle(cases):
    # Partition filtering happens before looking at labels or target-bearing features.
    development = eligible_labeled([r for r in cases if r["partition"] == "development"])
    calibration = eligible_labeled([r for r in cases if r["partition"] == "calibration"])
    if len(development)<50 or len(calibration)<50:
        raise ValueError("Insufficient development/calibration measured targets")
    early,late,boundaries = training_temporal_split(development)
    interim = fit_ridge([r["features"] for r in early],
                        [r["target_vwc"]-r["features"][0] for r in early])
    final = fit_ridge([r["features"] for r in development],
                      [r["target_vwc"]-r["features"][0] for r in development])
    bundle = {"protocol_commit":"876adb7","feature_names":list(FEATURES),"predictor":final,
              "temporal_development_boundaries":boundaries,"error_models":{},"gates":{},
              "training_series":sorted({r["series_id"] for r in development}),
              "calibration_series":sorted({r["series_id"] for r in calibration}),
              "training_locations":sorted({r["location"] for r in development}),
              "calibration_locations":sorted({r["location"] for r in calibration}),
              "development_rows":len(development),"calibration_rows":len(calibration),
              "tolerance":TOLERANCE,"maximum_calibration_risk":MAX_RISK}
    for name,combined in (("uncertainty_only",False),("combined",True)):
        x,y = [],[]
        for r in late:
            estimate = predict(interim,r["features"])
            x.append(error_features(r["features"],estimate,interim,combined))
            y.append(math.log(max(.0001,abs(estimate-r["target_vwc"]))))
        error_model = fit_ridge(x,y)
        scores = []
        for r in calibration:
            estimate = predict(final,r["features"])
            scale = error_scale(error_model,error_features(r["features"],estimate,final,combined))
            scores.append({"location":r["location"],"error":abs(estimate-r["target_vwc"]),"scale":scale})
        multiplier = finite_quantile([r["error"]/r["scale"] for r in scores])
        for r in scores:
            r["half_width"] = multiplier*r["scale"]
        gate = select_threshold(scores)
        gate["normalized_residual_q90"] = multiplier
        bundle["error_models"][name] = error_model
        bundle["gates"][name] = gate
    age_reference={}
    for bucket in ("1","2","3","4_7","8_30"):
        per_location={}
        for location in bundle["calibration_locations"]:
            selected=[r for r in calibration if r["location"]==location and age_bucket(r["features"][1])==bucket]
            errors=[abs(predict(final,r["features"])-r["target_vwc"]) for r in selected]
            per_location[location]={"targets":len(errors),"radius":finite_quantile(errors) if len(errors)>=20 else None}
        radii=[v["radius"] for v in per_location.values()]
        age_reference[bucket]={"radius":max(radii) if all(v is not None for v in radii) else None,
                               "by_location":per_location}
    bundle["age_calibrated"]=age_reference
    return bundle


def predictions(bundle, case):
    x = case["features"]
    if x is None:
        return None
    model = bundle["predictor"]
    estimate = predict(model,x)
    widths = {}
    for name in ("uncertainty_only","combined"):
        scale = error_scale(bundle["error_models"][name],error_features(x,estimate,model,name=="combined"))
        widths[name] = scale*bundle["gates"][name]["normalized_residual_q90"]
    widths["age_calibrated"]=bundle["age_calibrated"][age_bucket(x[1])]["radius"]
    return {"ridge":estimate,"persistence":x[0],"trend":min(1.,max(.01,x[0]+x[1]*x[2])),
            "half_widths":widths}


def accept(bundle, case, pred, method):
    if pred is None or case.get("unit") != "m3/m3" or case.get("source_doi") != DOI:
        return False
    if not case["last_soil_on"] < case["date"] or case["soil_available_on"] > case["date"]:
        return False
    if method == "no_gate":
        return True
    if method.startswith("age_"):
        if method=="age_calibrated":
            radius=pred["half_widths"][method]
            return radius is not None and radius<=TOLERANCE
        return case["age_days"] <= int(method.split("_")[1])
    name = "combined" if method=="hmaos_combined" else method
    threshold = bundle["gates"][name]["selected"]
    return threshold is not None and pred["half_widths"][name] <= min(threshold,TOLERANCE)


def action(predicted, remaining, *, hmaos=False):
    if not math.isfinite(predicted) or not .01 <= predicted <= 1:
        raise ValueError("Invalid predicted VWC")
    if not math.isfinite(remaining) or remaining < 0:
        raise ValueError("Invalid remaining budget")
    request = max(0.,(.25-predicted)*150)
    allowance = min(8.,remaining)
    if hmaos:
        approved,_ = coordinate([Action((0,0),irrigation_mm=request)],irrigation_budget_mm=allowance)
        return approved[0].irrigation_mm
    return min(request,allowance)


def summarize(rows, method, tolerance=TOLERANCE):
    issued = [r for r in rows if r["decisions"][method]["issued"]]
    measured = [r for r in issued if r["target_vwc"] is not None]
    eligible = [r for r in rows if r["prediction"] is not None]
    labeled = [r for r in rows if r["target_vwc"] is not None]
    errors = [abs(r["prediction"]["ridge"]-r["target_vwc"]) for r in measured]
    name = "combined" if method=="hmaos_combined" else method
    widths = [r["prediction"]["half_widths"][name] for r in measured] if name in ("combined","uncertainty_only","age_calibrated") else []
    return {"dates":len(rows),"eligible":len(eligible),"measured_target_dates":len(labeled),
            "issued":len(issued),"scored_issued":len(measured),
            "coverage_all_dates":len(issued)/len(rows) if rows else None,
            "coverage_labeled_dates":len(measured)/len(labeled) if labeled else None,
            "risk":mean(e>tolerance for e in errors) if errors else None,
            "mae_vwc":mean(errors) if errors else None,
            "issued_interval_coverage":mean(e<=w for e,w in zip(errors,widths)) if widths else None,
            "issued_mean_interval_width":mean(2*w for w in widths) if widths else None,
            "requested_water_mm":sum(r["decisions"][method]["water_mm"] for r in rows),
            "cap_violations":sum(r["decisions"][method]["cap_violation"] for r in rows)}


def cluster_interval(rows, method, reference=None):
    groups = defaultdict(list)
    for r in rows:
        groups[r["location"]].append(r)
    keys = sorted(groups)
    if len(keys)<2:
        return {"locations":len(keys),"coverage_95pct":None,"risk_95pct":None,
                "note":"one location: no between-location bootstrap interval"}
    # Sufficient counts avoid repeatedly copying complete decision traces.
    def counts(items,name):
        s = summarize(items,name)
        return (s["dates"],s["issued"],s["scored_issued"],
                sum(abs(r["prediction"]["ridge"]-r["target_vwc"])>TOLERANCE for r in items
                    if r["target_vwc"] is not None and r["decisions"][name]["issued"]))
    primary = {k:counts(groups[k],method) for k in keys}
    ref = {k:counts(groups[k],reference) for k in keys} if reference else None
    rng = random.Random(20261002)
    coverage,risk = [],[]
    for _ in range(1000):
        selected = rng.choices(keys,k=len(keys))
        total = [sum(primary[k][i] for k in selected) for i in range(4)]
        c = total[1]/total[0]
        q = total[3]/total[2] if total[2] else None
        if ref:
            other = [sum(ref[k][i] for k in selected) for i in range(4)]
            c -= other[1]/other[0]
            q = q-other[3]/other[2] if q is not None and other[2] else None
        coverage.append(c)
        if q is not None:
            risk.append(q)
    return {"locations":len(keys),"coverage_95pct":np.quantile(coverage,[.025,.975]).tolist(),
            "risk_95pct":np.quantile(risk,[.025,.975]).tolist() if risk else None,
            "note":"descriptive municipality resampling with very few groups; not independent farms"}


def prediction_metrics(rows):
    labeled = [r for r in rows if r["prediction"] is not None and r["target_vwc"] is not None]
    result = {"targets":len(labeled)}
    for name in ("persistence","trend","ridge"):
        errors = [r["prediction"][name]-r["target_vwc"] for r in labeled]
        result[name] = {"mae":mean(map(abs,errors)) if errors else None,
                        "rmse":math.sqrt(mean(e*e for e in errors)) if errors else None,
                        "risk":mean(abs(e)>TOLERANCE for e in errors) if errors else None}
    for name in ("uncertainty_only","combined"):
        widths = [r["prediction"]["half_widths"][name] for r in labeled]
        result[name+"_interval"] = {"coverage":mean(abs(r["prediction"]["ridge"]-r["target_vwc"])<=w
                                                    for r,w in zip(labeled,widths)) if widths else None,
                                   "mean_width":mean(2*w for w in widths) if widths else None}
    return result


def score(bundle, cases):
    rows = []
    balances = defaultdict(lambda:350.)
    for case in cases:
        if case["partition"] not in {"chronological_test","location_test"}:
            continue
        pred = predictions(bundle,case)
        decisions = {}
        for method in METHODS:
            key = (case["series_id"],case["delay"],method)
            issued = accept(bundle,case,pred,method)
            water = action(pred["ridge"],balances[key],hmaos=method=="hmaos_combined") if issued else 0.
            violated = water>8+1e-9 or water>balances[key]+1e-9
            balances[key] = max(0.,balances[key]-water)
            decisions[method] = {"issued":issued,"water_mm":water,"cap_violation":violated,
                                  "remaining_mm":balances[key]}
        rows.append({**case,"prediction":pred,"decisions":decisions})
    return rows


def evaluate(root):
    destination = root/"results/selective_advice"
    bundle = json.loads((destination/"frozen_model.json").read_text())
    frozen = json.loads((destination/"freeze_manifest.json").read_text())
    if sha256(destination/"frozen_model.json") != frozen["model_sha256"]:
        raise ValueError("Frozen model was modified")
    if sha256(root/"docs/SELECTIVE_ADVICE_PROTOCOL.md") != frozen["protocol_sha256"]:
        raise ValueError("Protocol changed after model freeze")
    for name,expected in frozen["code_hashes"].items():
        if sha256(root/"src/hmaos"/name)!=expected:
            raise ValueError(f"Decision/data code changed after freeze: {name}")
    series_path = root/"data/processed/flanders/series.json"
    if sha256(series_path)!=frozen["processed_data_sha256"]:
        raise ValueError("Data changed after model freeze")
    started = time.perf_counter()
    cases = build_cases(json.loads(series_path.read_text()))
    rows = score(bundle,cases)
    if not rows:
        raise ValueError("No held-out test opportunities")
    with gzip.GzipFile(filename=str(destination/"heldout_decisions.jsonl.gz"),mode="wb",mtime=0) as stream:
        for r in rows:
            stream.write((json.dumps(r,sort_keys=True,allow_nan=False)+"\n").encode())
    results = {}
    for partition in ("chronological_test","location_test","all_test"):
        for delay in DELAYS:
            selected = [r for r in rows if (partition=="all_test" or r["partition"]==partition) and r["delay"]==delay]
            results[f"{partition}:delay_{delay}"] = {
                "prediction":prediction_metrics(selected),
                "methods":{m:summarize(selected,m) for m in METHODS},
                "intervals":{m:cluster_interval(selected,m) for m in METHODS},
                "combined_minus_baseline":{m:cluster_interval(selected,"combined",m)
                                           for m in ("age_1","age_3","age_7","age_calibrated","uncertainty_only")}}
    by_group = defaultdict(list)
    for r in rows:
            by_group[f"{r['partition']}:{r['location']}:{r['year']}:delay_{r['delay']}"].append(r)
    by_age = defaultdict(list)
    for r in rows:
        if r["prediction"] is not None:
            age = r["age_days"]
            by_age[f"delay_{r['delay']}:age_{age if age<=7 else '8plus'}"].append(r)
    equal = all(r["decisions"]["combined"]["issued"]==r["decisions"]["hmaos_combined"]["issued"]
                and math.isclose(r["decisions"]["combined"]["water_mm"],r["decisions"]["hmaos_combined"]["water_mm"],abs_tol=1e-12)
                for r in rows)
    exclusions = defaultdict(int)
    for r in rows:
        if r["exclusion"]:
            exclusions[r["exclusion"]] += 1
    report = {"status":"heldout_measured_sensor_prediction_and_selective_advice",
              "source_doi":DOI,"freeze":frozen,"thresholds":{n:bundle["gates"][n]["selected"]
                                                             for n in ("uncertainty_only","combined")},
              "results":results,"by_location_year":{k:{"prediction":prediction_metrics(v),
                                                       "methods":{m:summarize(v,m) for m in METHODS}}
                                                    for k,v in sorted(by_group.items())},
              "by_age":{k:{"prediction":prediction_metrics(v),"methods":{m:summarize(v,m) for m in METHODS}}
                        for k,v in sorted(by_age.items())},
              "tolerance_sensitivity":{str(t):{m:summarize([r for r in rows if r['delay']==0],m,t) for m in METHODS}
                                       for t in (.02,.03,.05)},
              "hmaos_equals_same_predictor_same_gate_controller":equal,
              "exclusions_across_scenarios":dict(exclusions),"evaluated_traces":len(rows),
              "measured_farm_effect":False,"supports_q1_acceptance_claim":False,
              "runtime_seconds":time.perf_counter()-started,
              "limitations":["Sensor-derived 15cm VWC, not validated root-zone state or unbiased agronomic truth.",
                              "Calibration uses generic manufacturer conversion; source-specific pooled calibration deliberately excluded.",
                              "Natural gaps preserved; soil arrival delays constructed; original ingestion times unknown.",
                              "Daily mean sampling may be irregular. Missing target dates are not scored for risk.",
                              "Municipalities proxy spatial groups; exact fields and coordinates unavailable.",
                              "Only four municipalities; descriptive bootstrap is not farm-population inference.",
                              "Intervals calibrated under dependence; no conformal or selective-risk deployment guarantee.",
                              "Future irrigation/weather unknown; historical management remains observed, not HMAOS-selected.",
                              "Illustrative action conversion is not calibrated irrigation depth; water totals are permissions checks.",
                              "No harvest, water-saving, profit, GenAI or hierarchical advantage established."]}
    (destination/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n")
    return report


def freeze(root):
    path = root/"data/processed/flanders/series.json"
    cases = build_cases(json.loads(path.read_text()))
    bundle = fit_bundle(cases)
    destination = root/"results/selective_advice"
    destination.mkdir(parents=True,exist_ok=True)
    (destination/"frozen_model.json").write_text(json.dumps(bundle,indent=2,sort_keys=True,allow_nan=False)+"\n")
    manifest = {"protocol_commit":"876adb7","protocol_sha256":sha256(root/"docs/SELECTIVE_ADVICE_PROTOCOL.md"),
                "implementation_freeze_commit":subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip(),
                "model_sha256":sha256(destination/"frozen_model.json"),"processed_data_sha256":sha256(path),
                "source_hashes":json.loads((root/"data/processed/flanders/audit.json").read_text())["source_hashes"],
                "code_hashes":{n:sha256(root/"src/hmaos"/n) for n in ("flanders.py","selective_advice.py","agents.py","twin.py")},
                "fit_partitions":["development","calibration"],"scored_test_partitions":[],
                "meaning":"model and thresholds written before first test scoring; internally frozen"}
    (destination/"freeze_manifest.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
    return {"development_rows":bundle["development_rows"],"calibration_rows":bundle["calibration_rows"],
            "thresholds":{n:bundle["gates"][n]["selected"] for n in bundle["gates"]},"manifest":manifest}
