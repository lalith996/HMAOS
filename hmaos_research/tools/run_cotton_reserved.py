"""One-time local freeze and reserved-site cotton alert evaluation."""

from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from hmaos.cotton_archive import load_experiment
from hmaos.cotton_decision import (METHODS, QUERY_EVERY, THRESHOLD, choose,
                                   expected_record_value, fit_residuals, info,
                                   make_cases, replay, score)

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data/raw/sat_next_candidate/maricopa"
OUT = BASE / "output/sat_cotton_reserved"
DEV = ("2014_F013B4_CO_ISOS", "2016_F013B4_CO_ITR", "2019_F013B4_CO_PIT",
       "2021_F013B4_CO_ISSWC", "2022_F013B4_CO_IRATE")
TEST = ("2009_F033_CO_RSIS", "2002_F105_CO_FISE", "2003_F105_CO_FISE")
SOURCE = ("docs/SAT_COTTON_RESERVED_PROTOCOL.md", "src/hmaos/cotton_archive.py",
          "src/hmaos/cotton_decision.py", "tools/acquire_cotton_archive.py",
          "tools/run_cotton_reserved.py", "tests/test_cotton_decision.py")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def raw_paths(experiments: tuple[str, ...]) -> list[Path]:
    return [RAW / "geojson" / e / f"{e}_{kind}.geojson"
            for e in experiments for kind in ("Plot", "SoilWaterContent")]


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def verify_freeze() -> dict:
    manifest = json.loads((OUT / "freeze_manifest.json").read_text())
    for name, expected in manifest["sha256"].items():
        if sha(BASE / name) != expected:
            raise RuntimeError(f"Frozen input changed: {name}")
    return manifest


def load_group(experiments: tuple[str, ...]) -> tuple[dict, dict]:
    data, parsing = {}, {}
    for experiment in experiments:
        data[experiment], parsing[experiment] = load_experiment(RAW, experiment)
        if not data[experiment]:
            raise RuntimeError(f"No valid plot-dates: {experiment}")
    return data, parsing


def freeze() -> None:
    if (OUT / "freeze_manifest.json").exists():
        raise RuntimeError("Freeze exists; this protocol must not be silently replaced")
    data, parsing = load_group(DEV)
    dev, grid = {}, {}
    for experiment in DEV:
        train = [row for other, records in data.items() if other != experiment for row in records]
        residuals = fit_residuals(train)
        cases = make_cases(data[experiment])
        dev[experiment] = {method: score(replay(cases, residuals, method)) for method in METHODS}
        values = [expected_record_value(c, residuals) if c["index"] % QUERY_EVERY == 0
                  and c["pending_date"] else float("-inf") for c in cases]
        grid[experiment] = {}
        for margin in (0, .02, .05, .1, .2):
            rows = []
            for case, value in zip(cases, values):
                queried = value > margin
                p, _ = info(case, residuals, queried)
                rows.append({"case": case, "decision": {"advice": choose(p)[0], "queried": queried}})
            grid[experiment][str(margin)] = score(rows)
    write_json(OUT / "development_review.json", {"parser": parsing,
               "leave_one_experiment_out": dev, "request_margin_grid": grid,
               "selection_rule": "lowest equal-experiment mean loss among margins with at least one request in every development experiment"})
    paths = [BASE / p for p in SOURCE] + raw_paths(DEV)
    manifest = {"frozen_utc": datetime.now(timezone.utc).isoformat(),
                "study": "cotton_40_120cm_reserved_v1",
                "source_doi": "10.15482/USDA.ADC/33213621.v1",
                "development": DEV, "reserved": TEST,
                "sha256": {str(p.relative_to(BASE)): sha(p) for p in paths}}
    write_json(OUT / "freeze_manifest.json", manifest)
    print("Frozen; reserved numeric outcomes have not been used")


def evaluate() -> None:
    verify_freeze()
    if (OUT / "reserved_report.json").exists() or (OUT / "reserved_decisions.jsonl").exists():
        raise RuntimeError("Reserved score exists; refusing another unblinding run")
    dev, _ = load_group(DEV)
    train = [row for records in dev.values() for row in records]
    residuals = fit_residuals(train)
    held, parsing = load_group(TEST)
    report = {"status": "single_reserved_evaluation", "source_doi": "10.15482/USDA.ADC/33213621.v1",
              "threshold": THRESHOLD, "development_transitions": len(residuals),
              "source_sha256": {str(p.relative_to(BASE)): sha(p) for p in raw_paths(TEST)},
              "parser": parsing, "by_experiment": {}, "by_site": {}}
    decisions = []
    for experiment, records in held.items():
        cases = make_cases(records)
        report["by_experiment"][experiment] = {}
        for method in METHODS:
            rows = replay(cases, residuals, method)
            report["by_experiment"][experiment][method] = score(rows)
            for row in rows:
                c, d = row["case"], row["decision"]
                decisions.append({"experiment": experiment, "site": c["site"], "plot": c["plot"],
                                  "date": c["date"], "event_index": c["index"],
                                  "target_depletion": c["target"], "target_alert": c["target"] >= THRESHOLD,
                                  "last_routine_date": c["last_date"], "pending_date": c["pending_date"],
                                  "method": method, **d})
    sites = sorted({r["site"] for records in held.values() for r in records})
    for site in sites:
        group = [r for e, records in held.items() for r in records if r["site"] == site]
        cases = make_cases(group)
        report["by_site"][site] = {method: score(replay(cases, residuals, method)) for method in METHODS}
    comparisons = {}
    for experiment, metrics in report["by_experiment"].items():
        candidate = metrics["value_of_record"]["loss_per_decision"]
        best_name = min((m for m in METHODS if m != "value_of_record"),
                        key=lambda m: metrics[m]["loss_per_decision"])
        best = metrics[best_name]["loss_per_decision"]
        comparisons[experiment] = {"candidate_loss": candidate, "best_baseline": best_name,
                                   "best_baseline_loss": best, "advantage": best-candidate,
                                   "passes_0_02_margin": best-candidate >= .02}
    report["primary_comparison"] = comparisons
    report["prespecified_success"] = all(x["passes_0_02_margin"] for x in comparisons.values())
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "reserved_decisions.jsonl").open("x") as handle:
        for row in decisions:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    write_json(OUT / "reserved_report.json", report)
    print(json.dumps({"success": report["prespecified_success"], "comparisons": comparisons}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("freeze", "verify", "evaluate"))
    args = parser.parse_args()
    {"freeze": freeze, "verify": verify_freeze, "evaluate": evaluate}[args.stage]()
