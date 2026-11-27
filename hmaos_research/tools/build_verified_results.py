"""Build the single numerical evidence snapshot used for manuscript checks."""

from __future__ import annotations

from collections import defaultdict
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPORTS = {
    "source_audit": "results/source_audit/source_audit.json",
    "preplant": "results/preplant_prediction/preplant_benchmark.json",
    "soil": "results/soil_prediction/soil_benchmark.json",
    "maize_one_step": "results/water_validation/water_validation.json",
    "maize_replay": "results/digital_twin_replay/report.json",
    "sunflower": "results/sunflower_transfer/report.json",
    "texas": "results/bushland_transfer/report.json",
    "pune_reliability": "results/india_reliability/report.json",
    "decision_benchmark": "results/decision_benchmark/report.json",
    "planted_scenario": "results/planted_comparison/report.json",
    "retrieval_check": "results/retrieval_effect/report.json",
    "evidence_replay": "results/evidence_replay/report.json",
    "crop_response": "results/crop_response/report.json",
    "irrigation_planner": "results/irrigation_planner/report.json",
}
TRACES = {
    "preplant": "results/preplant_prediction/preplant_predictions.jsonl",
    "maize_replay": "results/digital_twin_replay/predictions.jsonl",
    "sunflower": "results/sunflower_transfer/predictions.jsonl",
    "texas": "results/bushland_transfer/predictions.jsonl",
    "planted_scenario": "results/planted_comparison/daily_planted_trace.jsonl",
    "retrieval_check": "results/retrieval_effect/matched_days.jsonl",
    "manuscript_figure_1": "results/figures/sunflower_transfer.png",
    "evidence_replay": "results/evidence_replay/natural_decisions.jsonl",
    "evidence_faults": "results/evidence_replay/fault_decisions.jsonl",
    "evidence_sensitivities": "results/evidence_replay/sensitivity_decisions.jsonl.gz",
    "crop_response": "results/crop_response/yield_predictions_2013.jsonl",
    "crop_water_response": "results/crop_response/daily_crop_trace.jsonl",
    "irrigation_planner": "results/irrigation_planner/daily_policy_trace.jsonl",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def by_group(trace: Path, fields: tuple[str, ...], model_field: str,
             target_field: str, baseline_field: str | None = None) -> list[dict]:
    grouped = defaultdict(list)
    for line in trace.read_text().splitlines():
        row = json.loads(line)
        grouped[tuple(row[field] for field in fields)].append(row)
    output = []
    for key, rows in sorted(grouped.items(), key=lambda item: str(item[0])):
        item = {field: value for field, value in zip(fields, key)}
        item["n_observations"] = len(rows)
        item["model_mae"] = sum(abs(r[model_field] - r[target_field]) for r in rows) / len(rows)
        if baseline_field:
            item["comparator_mae"] = sum(abs(r[baseline_field] - r[target_field]) for r in rows) / len(rows)
        output.append(item)
    return output


def build() -> dict:
    reports = {}
    sources = {}
    for name, relative in REPORTS.items():
        path = ROOT / relative
        reports[name] = json.loads(path.read_text())
        sources[name] = {"path": relative, "sha256": digest(path)}
    for name, relative in TRACES.items():
        sources[name + "_trace"] = {"path": relative, "sha256": digest(ROOT / relative)}
    for name in ("evidence_coverage", "crop_response_holdout"):
        relative = f"results/figures/{name}.png"
        if (ROOT / relative).exists():
            sources[name + "_figure"] = {"path": relative, "sha256": digest(ROOT / relative)}
    for path in sorted((ROOT / "src/hmaos").glob("*.py")):
        name = path.stem
        relative = str(path.relative_to(ROOT))
        sources[name + "_code"] = {"path": relative, "sha256": digest(ROOT / relative)}
    for name, relative in {"source_schema": "docs/source_schemas.json",
                           "crop_schema": "docs/planner_evidence.json",
                           "evidence_protocol": "docs/EVIDENCE_REPLAY_PROTOCOL.md",
                           "crop_protocol": "docs/CROP_RESPONSE_PLANNER_PROTOCOL.md"}.items():
        sources[name] = {"path": relative, "sha256": digest(ROOT / relative)}
    for relative, expected in reports["evidence_replay"]["source_hashes"].items():
        if digest(ROOT / relative) != expected:
            raise ValueError(f"Source archive changed: {relative}")
        sources["raw:" + relative] = {"path": relative, "sha256": expected}
    cases = {
        "evidence_sufficiency": reports["evidence_replay"]["by_site_year"],
        "crop_response_by_treatment": reports["crop_response"]["by_treatment"],
        "senegal_by_crop_year": by_group(ROOT / TRACES["preplant"], ("crop", "year"),
                                          "full_ridge_prediction", "observed_kg_m2",
                                          "treatment_history_prediction"),
        "colorado_maize_2013_by_treatment": by_group(ROOT / TRACES["maize_replay"],
                                                       ("year", "treatment_code", "policy"),
                                                       "prediction_mm", "measured_deficit_mm",
                                                       "persistence_mm"),
        "colorado_sunflower_by_year": by_group(ROOT / TRACES["sunflower"],
                                                ("year", "policy"), "prediction_mm",
                                                "measured_deficit_mm", "persistence_mm"),
        "texas_by_year_lysimeter": by_group(ROOT / TRACES["texas"],
                                             ("year", "lysimeter", "demand", "schedule"),
                                             "prediction_mm", "measured_deficit_mm",
                                             "persistence_mm"),
    }
    weather = ROOT / "data/raw/nasa_power/pune/power_20250201_20250228.json"
    manifest = weather.with_suffix(".manifest.json")
    if digest(weather) != json.loads(manifest.read_text())["sha256"]:
        raise ValueError("Pune weather digest mismatch")
    sources["pune_february_weather"] = {"path": str(weather.relative_to(ROOT)),
                                         "sha256": digest(weather),
                                         "manifest": json.loads(manifest.read_text())}
    snapshot = {"schema": "hmaos_verified_results_v1",
                "scope": "numerical research outputs, not a claim of HMAOS farm efficacy",
                "reports": reports, "by_site_year": cases, "sources": sources,
                "experimental_unit_note": "Senegal plot-cycle records share one trial; Colorado treatments share one farm; Texas lysimeters share one site. Weather days, cells and random seeds are not independent farms.",
                "original_pdf_excluded": "Old Tables 6, 10 and 12 and dependent figures/percentages are not reproduced."}
    output = ROOT / "docs/VERIFIED_RESULTS.json"
    output.write_text(json.dumps(snapshot, indent=2, sort_keys=True) + "\n")
    write_site_year(snapshot)
    return snapshot


def write_site_year(snapshot: dict) -> None:
    rows = snapshot["by_site_year"]
    lines = ["# Site and year results from the verified evidence snapshot", "",
             "Generated from `docs/VERIFIED_RESULTS.json` by `tools/build_verified_results.py`."
             " Errors are retrospective prediction errors, not HMAOS intervention effects.", "",
             "## Senegal Sangalkam trial", "",
             "| Crop | Holdout year | Plot cycles | Treatment-history MAE | Combined-model MAE | Comparator minus model |",
             "|---|---:|---:|---:|---:|---:|"]
    for row in rows["senegal_by_crop_year"]:
        lines.append(f"| {row['crop']} | {row['year']} | {row['n_observations']} | "
                     f"{row['comparator_mae']:.3f} | {row['model_mae']:.3f} | "
                     f"{row['comparator_mae']-row['model_mae']:+.3f} |")
    lines.extend(["", "MAE and differences are kg m⁻². Negative differences are failures against treatment history.",
                  "", "## Colorado maize farm", "",
                  "| Test year | Measured intervals | Fixed one-step MAE | Persistence MAE | Fixed open-loop MAE | Initial-state persistence MAE |",
                  "|---:|---:|---:|---:|---:|---:|"])
    one = snapshot["reports"]["maize_one_step"]
    replay = snapshot["reports"]["maize_replay"]["schedules"]["never"]
    lines.append(f"| {one['test_year']} | {one['test_intervals']} | "
                 f"{one['mae_mm']['unit_coefficients']:.2f} | {one['mae_mm']['persistence']:.2f} | "
                 f"{replay['mae_mm']:.2f} | {replay['persistence_mae_mm']:.2f} |")
    lines.extend(["", "All errors are mm. The open-loop model fails against persistence.",
                  "", "## Colorado sunflower farm", "",
                  "| Year | Targets | Updated MAE | Updated persistence | Open-loop MAE | Open-loop persistence |",
                  "|---:|---:|---:|---:|---:|---:|"])
    sunflower = defaultdict(dict)
    for row in rows["colorado_sunflower_by_year"]:
        sunflower[row["year"]][row["policy"]] = row
    for year, cases in sorted(sunflower.items()):
        updated, no_update = cases["every_measurement"], cases["never"]
        lines.append(f"| {year} | {updated['n_observations']} | {updated['model_mae']:.2f} | "
                     f"{updated['comparator_mae']:.2f} | {no_update['model_mae']:.2f} | "
                     f"{no_update['comparator_mae']:.2f} |")
    lines.extend(["", "All errors are mm. These years share the same farm; they are not independent sites.",
                  "", "## Bushland Texas sunflower site", "",
                  "| Year | Lysimeter | Targets | Primary updated MAE | Equal-information persistence | Difference model minus persistence |",
                  "|---:|---|---:|---:|---:|---:|"])
    for row in rows["texas_by_year_lysimeter"]:
        if row["demand"] != "hargreaves_et_mm" or row["schedule"] != "every_measurement":
            continue
        lines.append(f"| {row['year']} | {row['lysimeter']} | {row['n_observations']} | "
                     f"{row['model_mae']:.2f} | {row['comparator_mae']:.2f} | "
                     f"{row['model_mae']-row['comparator_mae']:+.2f} |")
    lines.extend(["", "All errors are mm. Positive differences are failures against persistence."
                  " Two lysimeters at the same site do not provide two independent farms.",
                  "", "## Pune water-state scenario", "",
                  "| Scenario period | Policy | Irrigation L | Low-moisture cell-days | Final mean storage mm |",
                  "|---|---|---:|---:|---:|"])
    planted = snapshot["reports"]["planted_scenario"]
    for policy, data in planted["summary"].items():
        lines.append(f"| {planted['first_day_and_planting_date']} to {planted['last_day']} | "
                     f"{policy} | {data['total_irrigation_litres']:.0f} | "
                     f"{data['cell_days_below_30pct_capacity']} | "
                     f"{data['final_mean_moisture_mm']:.1f} |")
    lines.extend(["", "Four simulated cells receive the same historical gridded weather."
                  " Storage, ET and crop response are not measured on a farm; harvest is not modeled.",
                  "", "## Interpretation", "",
                  "The Senegal analysis has mixed crop and year directions. Colorado open-loop performance"
                  " deteriorates, and every Texas primary lysimeter-year has higher error than persistence."
                  " No row estimates an HMAOS-selected farming outcome. Random seeds, simulation cells,"
                  " treatment rows and repeated measurements are not independent farms.", ""])
    lines.extend(["## October evidence replay", "", "| Site:crop:year | Decisions | Sufficient | Coverage |", "|---|---:|---:|---:|"])
    for key, row in snapshot["reports"]["evidence_replay"]["by_site_year"].items():
        r = row["hmaos"]
        lines.append(f"| {key} | {r['cases']} | {r['sufficient_cases']} | {100*r['advice_coverage']:.1f}% |")
    lines.extend(["", "HMAOS is identical to the same rule with the same gate in every natural case.",
                  "", "## October held-out maize crop response", "",
                  "| Treatment | Measured plots | Observed mean kg/ha | Model kg/ha | Absolute error kg/ha |",
                  "|---:|---:|---:|---:|---:|"])
    for key, row in snapshot["reports"]["crop_response"]["by_treatment"].items():
        lines.append(f"| {key} | {row['n_plots']} | {row['observed_grain_mean_kg_ha']:.1f} | {row['model_grain_kg_ha']:.1f} | {row['absolute_error_kg_ha']:.1f} |")
    lines.extend(["", "These are 2013 measured grain targets at 15.5% moisture from one Colorado farm."
                  " The crop model fails against the training-mean yield baseline. The planner simulations"
                  " are unvalidated counterfactual mechanics, not farm effects.", ""])
    (ROOT / "docs/SITE_YEAR_RESULTS.md").write_text("\n".join(lines))


if __name__ == "__main__":
    result = build()
    print(f"Wrote {len(result['reports'])} reports and {sum(len(v) for v in result['by_site_year'].values())} site/year rows")
