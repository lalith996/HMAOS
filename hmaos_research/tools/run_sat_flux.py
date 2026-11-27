"""Development selection, local freeze and once-only later-experiment test."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from hmaos.cotton_archive import load_experiment
from hmaos.cotton_flux_evaluation import (BASELINES, CANDIDATES, train, evaluate,
                                        metrics, diagnostic_curves, sensitivity)

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data/raw/sat_next_candidate/maricopa"
OUT = BASE / "output/sat_flux_20261022"
DEV = ("2002_F105_CO_FISE", "2003_F105_CO_FISE", "2009_F033_CO_RSIS",
       "2014_F013B4_CO_ISOS", "2016_F013B4_CO_ITR", "2019_F013B4_CO_PIT",
       "2021_F013B4_CO_ISSWC", "2022_F013B4_CO_IRATE")
RESERVED = ("2023_F013B4_CO_IRATE", "2023_F013B4_CO_TILL")
SOURCE = ("src/hmaos/cotton_archive.py", "src/hmaos/cotton_decision.py",
          "src/hmaos/cotton_flux_model.py", "src/hmaos/cotton_online_value.py",
          "src/hmaos/cotton_flux_evaluation.py", "tools/run_sat_flux.py",
          "tools/acquire_sat_flux.py", "tests/test_cotton_flux_model.py",
          "docs/SAT_FLUX_PROTOCOL_20261022.md")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False)+"\n")


def raw_paths(experiments):
    return [RAW / "geojson" / e / f"{e}_{k}.geojson" for e in experiments
            for k in ("Plot", "SoilWaterContent")]


def load(experiments):
    data, counts = {}, {}
    for e in experiments:
        data[e], counts[e] = load_experiment(RAW, e)
        if not data[e]:
            raise ValueError(f"No eligible profiles: {e}; do not substitute another test")
    return data, counts


def develop():
    if (OUT / "freeze.json").exists():
        raise RuntimeError("Frozen study: development cannot be replaced")
    data, counts = load(DEV)
    report = {"status": "inspected_data_development_only", "parser": counts,
              "by_experiment": {}, "coefficients": {}, "matched_coverage": {}}
    for e, records in data.items():
        model = train([r for k, v in data.items() if k != e for r in v], str(RAW))
        results = evaluate(records, str(RAW), model, include_rejected=True)
        report["by_experiment"][e] = {m: metrics(v) for m, v in results.items()}
        report["coefficients"][e] = {k: v for k, v in model["flux"].items() if k != "residuals"}
        print(f"Completed development fold {e}", flush=True)
    names = list(next(iter(report["by_experiment"].values())))
    report["equal_experiment_mean_loss"] = {m: sum(v[m]["loss_per_decision"] for v in
                                          report["by_experiment"].values())/len(data) for m in names}
    selected = min(CANDIDATES, key=lambda m: (report["equal_experiment_mean_loss"][m], m))
    report["selected_candidate"] = selected
    report["selection_rule"] = "Minimum equal-experiment mean primary loss among four flux configurations; lexicographic tie-break"
    # Earlier ad hoc experiments motivated these candidates. No claim of preregistration.
    report["development_history"] = ["All eight seasons previously inspected",
         "Request correction and empirical selector retained as rejected exploratory alternatives",
         "Previously inspected blend weights .25/.5/.75 retained",
         "Fixed .3/- .3 flux comparator informed by inspected coefficient estimates",
         "Online shrinkage/window alternatives 10/45,20/60,40/90 previously inspected"]
    report["source_sha256"] = {str(p.relative_to(BASE)): sha(p) for p in raw_paths(DEV) +
                        [RAW/"geojson/Weather/AZMET_Maricopa_station.geojson"]}
    write(OUT/"development.json", report)
    write(OUT/"fitted_model.json", train([r for v in data.values() for r in v], str(RAW)))
    print(json.dumps({"selected": selected, "mean_losses": report["equal_experiment_mean_loss"]}, indent=2))


def freeze():
    if (OUT/"freeze.json").exists():
        raise RuntimeError("Freeze already exists")
    if any(p.exists() for p in raw_paths(RESERVED)):
        raise RuntimeError("Reserved raw files already present; investigate exposure before freezing")
    report = json.loads((OUT/"development.json").read_text())
    files = [BASE/p for p in SOURCE] + raw_paths(DEV) + [
        RAW/"geojson/Weather/AZMET_Maricopa_station.geojson",
        OUT/"development.json", OUT/"fitted_model.json"]
    write(OUT/"freeze.json", {"frozen_utc": datetime.now(timezone.utc).isoformat(),
          "candidate": report["selected_candidate"], "development": DEV, "reserved": RESERVED,
          "local_freeze_not_external_preregistration": True,
          "sha256": {str(p.relative_to(BASE)): sha(p) for p in files}})
    print("Local method and input freeze saved before reserved soil outcomes were acquired")


def verify():
    doc = json.loads((OUT/"freeze.json").read_text())
    for rel, digest in doc["sha256"].items():
        if sha(BASE/rel) != digest:
            raise RuntimeError(f"Frozen input changed: {rel}")
    return doc


def reserved():
    frozen = verify()
    # Write an unblinding marker first, including failures. Never replace a test.
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT/"unblinding_started.json").open("x") as f:
        json.dump({"utc": datetime.now(timezone.utc).isoformat()}, f)
    data, counts = load(RESERVED)
    fitted = json.loads((OUT/"fitted_model.json").read_text())
    selected = frozen["candidate"]
    report = {"status": "once_scored_reserved_later_experiments", "candidate": selected,
              "parser": counts, "by_experiment": {}, "primary_comparison": {},
              "matched_coverage": {}, "cost_sensitivity": {},
              "raw_sha256": {str(p.relative_to(BASE)): sha(p) for p in raw_paths(RESERVED)}}
    with (OUT/"reserved_decisions.jsonl").open("x") as f:
        for e, records in data.items():
            all_results = evaluate(records, str(RAW), fitted)
            results = {m: all_results[m] for m in (*BASELINES, selected)}
            report["by_experiment"][e] = {m: metrics(rows) for m, rows in results.items()}
            for m, rows in results.items():
                for r in rows:
                    f.write(json.dumps({"method": m, **r}, sort_keys=True, allow_nan=False)+"\n")
            scores = report["by_experiment"][e]
            best = min(BASELINES, key=lambda m: scores[m]["loss_per_decision"])
            delta = scores[best]["loss_per_decision"]-scores[selected]["loss_per_decision"]
            report["primary_comparison"][e] = {"best_baseline": best,
                "best_baseline_loss": scores[best]["loss_per_decision"],
                "candidate_loss": scores[selected]["loss_per_decision"],
                "advantage": delta, "passes_margin": delta >= .02}
            report["matched_coverage"][e] = diagnostic_curves(results, selected)
            report["cost_sensitivity"][e] = sensitivity(results, selected)
    report["prespecified_success"] = all(v["passes_margin"] for v in report["primary_comparison"].values())
    report["decisions_sha256"] = sha(OUT/"reserved_decisions.jsonl")
    write(OUT/"reserved_report.json", report)
    print(json.dumps(report["primary_comparison"], indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=("develop", "freeze", "verify", "reserved"))
    stage = p.parse_args().stage
    {"develop": develop, "freeze": freeze, "verify": verify, "reserved": reserved}[stage]()
