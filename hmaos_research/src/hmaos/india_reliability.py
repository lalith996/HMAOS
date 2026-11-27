"""Engineering stress check on observed Indian weather and assumed soil state."""

from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path

from .agents import irrigation_proposals
from .engine import DecisionInputs, run_decision
from .sources import read_power, sha256
from .twin import Cell, Weather


def run_india_reliability(weather_file: Path, evidence_file: Path, destination: Path,
                          *, total_daily_budget_mm: float = 8.0) -> dict:
    """Check constraints and attribution, not water, yield or economic efficacy.

    Four equal-area assumed cells stand for four 1 m² units. Thus the sum of
    irrigation depths is numerically the same as litres over this grid.
    """
    manifest_file = weather_file.with_suffix(".manifest.json")
    if not manifest_file.exists():
        raise ValueError("Weather source manifest is required")
    manifest = json.loads(manifest_file.read_text())
    digest = sha256(weather_file)
    if manifest.get("sha256") != digest:
        raise ValueError("Weather source digest mismatch")
    if not (8 <= float(manifest.get("latitude", -999)) <= 38 and
            68 <= float(manifest.get("longitude", -999)) <= 98):
        raise ValueError("Weather location is outside the India check bounds")
    days = read_power(weather_file)
    if not days:
        raise ValueError("No observed weather rows")
    cells = tuple(Cell(0, i, 30.0 + 4 * i, 100.0, 5.0, 5.0, .1, 6.5, 4.0,
                       crop="tomato") for i in range(4))
    trace = []
    skipped = []
    for row in days:
        if row["PRECTOTCORR"] is None or row["T2M"] is None:
            skipped.append(row["date"])
            continue
        weather = Weather(row["PRECTOTCORR"], row["T2M"], 4.0,
                          f"NASA POWER observed-date estimate {row['date']}; ET assumed")
        raw_requested = sum(action.irrigation_mm for action in irrigation_proposals(cells, weather))
        decision = run_decision(DecisionInputs(cells, weather, total_daily_budget_mm,
                                              "assumed", "assumed"), evidence_file)
        audit = decision["coordination_audit"]
        approved = audit["approved_water_mm"]
        if approved > total_daily_budget_mm + 1e-9 or abs(decision["simulated_state"]["water_residual_mm"]) > 1e-7:
            raise AssertionError("Resource or water-balance invariant failed")
        if not all(item["evidence"] for item in decision["source_explanations"]):
            raise AssertionError("Decision has an uncited explanation")
        trace.append({"date": row["date"], "rain_mm": row["PRECTOTCORR"],
                      "uncoordinated_request_mm": raw_requested,
                      "approved_mm": approved,
                      "request_over_budget": raw_requested > total_daily_budget_mm + 1e-9,
                      "water_residual_mm": decision["simulated_state"]["water_residual_mm"],
                      "decision_id": decision["decision_id"]})
        cells = tuple(Cell(**value) for value in decision["simulated_state"]["cells"])
    if not trace:
        raise ValueError("No usable observed weather rows")
    # Deliberate invalid inputs are engineering tests. No field measurement is fabricated.
    faults = {}
    valid_weather = Weather(trace[0]["rain_mm"], 25.0, 4.0, "recorded rainfall; ET assumed")
    probes = {
        "missing_weather_provenance": DecisionInputs(cells, replace(valid_weather, provenance=""),
                                                     total_daily_budget_mm, "assumed", "assumed"),
        "invalid_rain": DecisionInputs(cells, replace(valid_weather, rain_mm=float("nan")),
                                       total_daily_budget_mm, "assumed", "assumed"),
        "negative_budget": DecisionInputs(cells, valid_weather, -1.0, "assumed", "assumed"),
        "unproven_field_measurements": DecisionInputs(cells, valid_weather, total_daily_budget_mm,
                                                       "measured_on_farm", "locally_calibrated",
                                                       "field_advisory", "local_reference_et"),
    }
    for label, inputs in probes.items():
        try:
            run_decision(inputs, evidence_file)
        except ValueError:
            faults[label] = "rejected"
        else:
            raise AssertionError(f"Invalid input was accepted: {label}")
    report = {"status": "engineering_scenario_no_field_efficacy_claim",
              "weather_source": manifest.get("source_url"), "weather_sha256": digest,
              "weather_site": {"latitude": manifest["latitude"],
                               "longitude": manifest["longitude"]},
              "date_start": trace[0]["date"], "date_end": trace[-1]["date"],
              "weather_days_used": len(trace), "weather_days_skipped": skipped,
              "assumptions": {"cells": "four equal-area 1 m2 scenario units",
                              "initial_moisture_mm": [30, 34, 38, 42],
                              "capacity_mm": 100, "reference_et_mm_day": 4,
                              "total_daily_water_budget_mm_across_four_cells": total_daily_budget_mm},
              "raw_proposal_over_budget_days": sum(item["request_over_budget"] for item in trace),
              "coordinated_budget_violations": 0,
              "max_abs_water_balance_residual_mm": max(abs(item["water_residual_mm"]) for item in trace),
              "invalid_input_probes": faults,
              "interpretation": "Software constraint check driven by dated gridded weather estimates; soil, ET and policies are assumptions. No measured HMAOS farm outcomes."}
    destination.mkdir(parents=True, exist_ok=True)
    with (destination / "daily_trace.jsonl").open("w") as stream:
        for item in trace:
            stream.write(json.dumps(item, sort_keys=True) + "\n")
    (destination / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
