"""Prequential gates: calibrate only from forecasts whose measured labels arrived."""
from collections import defaultdict
from datetime import date,timedelta
import gzip
import json
import math
from statistics import mean

from .agents import coordinate
from .selective_advice import finite_quantile,age_bucket
from .sources import sha256
from .twin import Action

METHODS=("no_gate","age_1","age_3","age_7","online_error","online_age","online_age_bin","hmaos_online_age")
TOLERANCE=.03


def radius(history,age,method):
    if method in {"online_age","hmaos_online_age"}:
        chosen=history[-30:]
        values=[r["error"]/math.sqrt(r["age_days"]) for r in chosen]
        factor=math.sqrt(age)
    elif method=="online_age_bin":
        chosen=[r for r in history if age_bucket(r["age_days"])==age_bucket(age)][-30:]
        values=[r["error"] for r in chosen]
        factor=1.
    else:
        chosen=history[-30:]
        values=[r["error"] for r in chosen]
        factor=1.
    return finite_quantile(values)*factor if len(values)>=20 else None


def run_series(group,delay):
    days=group["days"]
    observed={r["date"]:r["target_vwc"] for r in days if r["target_vwc"] is not None}
    forecasts={}
    incorporated=set()
    history=[]
    balances={m:350. for m in METHODS}
    rows=[]
    for current in days:
        if not current["evaluated"]:
            continue
        day=date.fromisoformat(current["date"])
        cutoff=(day-timedelta(days=1+delay)).isoformat()
        # Read only arrived past labels; no current-day targets in calibration.
        for forecast_day,forecast in sorted(forecasts.items()):
            if forecast_day<=cutoff and forecast_day in observed and forecast_day not in incorporated:
                history.append({"date":forecast_day,"age_days":forecast["age_days"],
                                "error":abs(forecast["prediction"]-observed[forecast_day])})
                incorporated.add(forecast_day)
        available=[d for d in observed if d<=cutoff]
        last=max(available) if available else None
        age=(day-date.fromisoformat(last)).days if last else None
        eligible=last is not None and age<=30
        estimate=observed[last] if eligible else None
        radii={m:radius(history,age,m) if eligible else None for m in METHODS if "online" in m}
        decisions={}
        for method in METHODS:
            issued=eligible
            if method.startswith("age_"):
                issued=eligible and age<=int(method.split("_")[1])
            elif "online" in method:
                issued=eligible and radii[method] is not None and radii[method]<=TOLERANCE
            request=max(0.,(.25-estimate)*150) if issued else 0.
            allowance=min(8.,balances[method])
            if method=="hmaos_online_age":
                approved,_=coordinate([Action((0,0),irrigation_mm=request)],irrigation_budget_mm=allowance)
                water=approved[0].irrigation_mm
            else:
                water=min(request,allowance)
            violation=water>allowance+1e-9
            balances[method]=max(0.,balances[method]-water)
            decisions[method]={"issued":bool(issued),"water_mm":water,"cap_violation":violation,
                               "remaining_mm":balances[method]}
        if eligible:
            forecasts[current["date"]]={"prediction":estimate,"age_days":age}
        rows.append({"series_id":group["series_id"],"sensor":group["sensor"],"year":group["year"],
                     "date":current["date"],"delay":delay,"source_doi":group["source_doi"],
                     "unit":"m3/m3","last_soil_on":last,"information_cutoff":cutoff,"age_days":age,
                     "soil_available_on":(date.fromisoformat(last)+timedelta(days=1+delay)).isoformat() if last else None,
                     "prediction":estimate,"target_vwc":current["target_vwc"],
                     "target_quality_reason":current["quality_reason"],"calibration_count":len(history),
                     "latest_calibration_target":history[-1]["date"] if history else None,
                     "radii":radii,"decisions":decisions})
    return rows


def metrics(rows,method,tolerance=TOLERANCE):
    issued=[r for r in rows if r["decisions"][method]["issued"]]
    scored=[r for r in issued if r["target_vwc"] is not None]
    target=[r for r in rows if r["target_vwc"] is not None]
    errors=[abs(r["prediction"]-r["target_vwc"]) for r in scored]
    widths=[r["radii"][method] for r in scored] if "online" in method else []
    return {"dates":len(rows),"target_dates":len(target),"issued":len(issued),"scored_issued":len(scored),
            "coverage_all_dates":len(issued)/len(rows) if rows else None,
            "coverage_target_dates":len(scored)/len(target) if target else None,
            "risk":mean(e>tolerance for e in errors) if errors else None,
            "mae_vwc":mean(errors) if errors else None,
            "interval_coverage":mean(e<=w for e,w in zip(errors,widths)) if widths else None,
            "mean_interval_width":mean(2*w for w in widths) if widths else None,
            "cap_violations":sum(r["decisions"][method]["cap_violation"] for r in rows),
            "illustrative_requested_water_mm":sum(r["decisions"][method]["water_mm"] for r in rows)}


def evaluate(root):
    destination=root/"results/online_reliability"
    frozen=json.loads((destination/"freeze_manifest.json").read_text())
    for relative,expected in frozen["hashes"].items():
        if sha256(root/relative)!=expected:
            raise ValueError(f"Frozen file changed: {relative}")
    rows=[]
    for quality,name in (("strict_primary","series.json"),("advisory_sensitivity","series_advisory_sensitivity.json")):
        series=json.loads((root/"data/processed/cook_farm"/name).read_text())
        for group in series:
            for delay in (0,1,3):
                rows.extend({**r,"quality_condition":quality} for r in run_series(group,delay))
    with gzip.GzipFile(filename=str(destination/"external_decisions.jsonl.gz"),mode="wb",mtime=0) as stream:
        for r in rows:
            stream.write((json.dumps(r,sort_keys=True,allow_nan=False)+"\n").encode())
    results={}
    sensitivity={}
    for delay in (0,1,3):
        chosen=[r for r in rows if r["delay"]==delay and r["quality_condition"]=="strict_primary"]
        results[f"delay_{delay}"]={m:metrics(chosen,m) for m in METHODS}
        alternate=[r for r in rows if r["delay"]==delay and r["quality_condition"]=="advisory_sensitivity"]
        sensitivity[f"delay_{delay}"]={m:metrics(alternate,m) for m in METHODS}
    grouped=defaultdict(list)
    for r in rows:
        grouped[f"{r['quality_condition']}:{r['sensor']}:{r['year']}:delay_{r['delay']}"].append(r)
    report={"status":"external_prequential_measured_sensor_evaluation","freeze":frozen,
            "source_audit":json.loads((root/"data/processed/cook_farm/audit.json").read_text()),
            "results":results,"advisory_sensitivity_results":sensitivity,
            "by_monitor_year":{k:{m:metrics(v,m) for m in METHODS} for k,v in sorted(grouped.items())},
            "tolerance_sensitivity":{str(t):{f"delay_{d}":{m:metrics([r for r in rows if r['delay']==d and
                                                r['quality_condition']=='advisory_sensitivity'],m,t) for m in METHODS}
                                            for d in (0,1,3)} for t in (.01,.02,.03,.05)},
            "flag_subgroups":{condition:{m:metrics([r for r in rows if r['delay']==0 and
                                 r['quality_condition']=='advisory_sensitivity' and
                                 (r['target_quality_reason'] is not None)==flagged],m) for m in METHODS}
                                for condition,flagged in (("flagged",True),("unflagged",False))},
            "hmaos_equals_same_gate_simple_controller":all(
                r["decisions"]["online_age"]["issued"]==r["decisions"]["hmaos_online_age"]["issued"] and
                math.isclose(r["decisions"]["online_age"]["water_mm"],r["decisions"]["hmaos_online_age"]["water_mm"],abs_tol=1e-12)
                for r in rows),
            "future_label_leakage_count":sum(r["latest_calibration_target"] is not None and
                r["latest_calibration_target"]>r["information_cutoff"] for r in rows),
            "independent_farms":1,"trace_rows":len(rows),"farm_effect_measured":False,
            "limitations":["Online adaptation uses only arrived previous targets; not a permanently fixed test-blind model.",
                            "Source calibration/QC are retrospective; original software arrival logs absent.",
                            "Natural missingness kept; added arrival delays are controlled scenarios.",
                            "Rolling empirical intervals under dependence have no coverage or farm-safety guarantee.",
                            "All sensors share one farm; dates and depths cannot be counted as independent farms.",
                            "Error risk is unknown on missing/source-flagged target dates.",
                            "Common persistence predictor and illustrative actions do not establish field irrigation benefits.",
                            "Revised algorithm was motivated by inspected Belgian failures; Cook Farm is a new external test."]}
    (destination/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    return report
