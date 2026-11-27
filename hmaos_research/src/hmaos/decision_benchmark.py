"""Controlled reliability comparison with observed weather and synthetic fixtures."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
import json
import math
from pathlib import Path

from .agents import coordinate, irrigation_proposals
from .engine import DecisionInputs, FieldEvidence, run_decision
from .sources import read_power, sha256
from .twin import Cell, Weather

FIXTURE_CELLS = tuple(Cell(0, i, 30.0 + 4 * i, 100.0, 5.0, 5.0, .1, 6.5, 4.0,
                           crop="tomato") for i in range(4))
BUDGETS = (0.0, 4.0, 8.0, 16.0)
FAULTS = ("valid_fixture", "missing_weather_provenance", "stale_moisture",
          "wrong_et_unit", "missing_capacity")


def _evidence(day: date, weather: Weather) -> tuple[FieldEvidence, ...]:
    records = []
    for cell in FIXTURE_CELLS:
        location = (cell.row, cell.col)
        records.append(FieldEvidence("moisture", cell.moisture_mm, "mm", day.isoformat(),
                                     "synthetic_test_fixture", location))
        records.append(FieldEvidence("capacity", cell.capacity_mm, "mm", day.isoformat(),
                                     "synthetic_test_fixture", location))
    records.append(FieldEvidence("reference_et", weather.reference_et_mm, "mm/day",
                                 day.isoformat(), "synthetic_test_fixture"))
    return tuple(records)


def _inputs(day: date, weather: Weather, budget: float, fault: str) -> DecisionInputs:
    records = _evidence(day, weather)
    if fault == "missing_weather_provenance":
        weather = replace(weather, provenance="")
    elif fault == "stale_moisture":
        records = tuple(replace(item, observed_on=(day - timedelta(days=2)).isoformat())
                        if item.variable == "moisture" else item for item in records)
    elif fault == "wrong_et_unit":
        records = tuple(replace(item, unit="mm") if item.variable == "reference_et"
                        else item for item in records)
    elif fault == "missing_capacity":
        records = tuple(item for item in records if item.variable != "capacity")
    return DecisionInputs(FIXTURE_CELLS, weather, budget, "measured_on_farm",
                          "locally_calibrated", "field_advisory", "local_reference_et",
                          day.isoformat(), records)


def run_decision_benchmark(weather_file: Path, evidence_file: Path, destination: Path) -> dict:
    manifest_file = weather_file.with_suffix(".manifest.json")
    manifest = json.loads(manifest_file.read_text())
    if manifest.get("sha256") != sha256(weather_file):
        raise ValueError("Weather digest mismatch")
    if not (8 <= float(manifest.get("latitude", -999)) <= 38 and
            68 <= float(manifest.get("longitude", -999)) <= 98):
        raise ValueError("Expected Indian weather site")
    days = [row for row in read_power(weather_file) if row["PRECTOTCORR"] is not None
            and row["T2M"] is not None]
    if not days:
        raise ValueError("No usable weather days")
    cases = []
    for day_index, row in enumerate(days):
        day = date.fromisoformat(row["date"])
        weather = Weather(row["PRECTOTCORR"], row["T2M"], 4.0,
                          f"NASA POWER gridded rainfall and temperature {day}; ET assumed")
        common = irrigation_proposals(FIXTURE_CELLS, weather)
        for budget in BUDGETS:
            for fault in FAULTS:
                inputs = _inputs(day, weather, budget, fault)
                valid = fault == "valid_fixture"
                methods = {}
                try:
                    outcome = run_decision(inputs, evidence_file)
                except ValueError:
                    methods["hmaos"] = {"abstained": True, "approved_mm": 0.0, "actions": []}
                else:
                    amounts = [item["irrigation_mm"] for item in outcome["approved_actions"]]
                    methods["hmaos"] = {"abstained": False, "approved_mm": sum(amounts),
                                        "actions": amounts}
                raw = [item.irrigation_mm for item in common]
                methods["uncapped_rule"] = {"abstained": False, "approved_mm": sum(raw),
                                            "actions": raw}
                capped, _ = coordinate(common, irrigation_budget_mm=budget)
                amounts = [item.irrigation_mm for item in capped]
                methods["simple_cap"] = {"abstained": False, "approved_mm": sum(amounts),
                                         "actions": amounts}
                fixed_request = [2.0 if day_index % 7 == 0 else 0.0 for _ in FIXTURE_CELLS]
                fixed_amounts = [value * min(1.0, budget / sum(fixed_request))
                                 for value in fixed_request] if sum(fixed_request) else fixed_request
                methods["fixed_schedule"] = {"abstained": False,
                                             "approved_mm": sum(fixed_amounts),
                                             "actions": fixed_amounts}
                for method in methods.values():
                    method["budget_violation"] = method["approved_mm"] > budget + 1e-9
                    method["decision_on_faulted_case"] = not valid and not method["abstained"]
                if valid and methods["hmaos"]["abstained"]:
                    raise AssertionError(f"Valid fixture rejected: {day}, budget {budget}")
                cases.append({"date": day.isoformat(), "budget_mm": budget,
                              "fault": fault, "valid_fixture": valid,
                              "rain_mm": row["PRECTOTCORR"], "methods": methods})
    summary = {}
    for name in ("hmaos", "uncapped_rule", "simple_cap", "fixed_schedule"):
        summary[name] = {"cases": len(cases),
                         "valid_cases": sum(c["valid_fixture"] for c in cases),
                         "fault_cases": sum(not c["valid_fixture"] for c in cases),
                         "abstentions": sum(c["methods"][name]["abstained"] for c in cases),
                         "decisions_on_faulted_cases": sum(c["methods"][name]["decision_on_faulted_case"] for c in cases),
                         "budget_violations": sum(c["methods"][name]["budget_violation"] for c in cases),
                         "mean_approved_mm_valid": sum(c["methods"][name]["approved_mm"]
                                                       for c in cases if c["valid_fixture"]) /
                                                       sum(c["valid_fixture"] for c in cases)}
    valid_cases = [c for c in cases if c["valid_fixture"]]
    equivalence = all(all(math.isclose(a, b, abs_tol=1e-10) for a, b in zip(
        c["methods"]["hmaos"]["actions"], c["methods"]["simple_cap"]["actions"]))
        for c in valid_cases)
    report = {"status": "controlled_software_reliability_benchmark_no_farm_efficacy",
              "protocol": "docs/DECISION_BENCHMARK_PROTOCOL.md", "weather_sha256": sha256(weather_file),
              "weather_source": manifest["source_url"], "days": len(days),
              "budgets_mm": BUDGETS, "faults": FAULTS,
              "soil_et_and_evidence": "synthetic test fixtures; never observed farm evidence",
              "summary": summary, "hmaos_equals_simple_cap_on_valid_cases": equivalence,
              "interpretation": "HMAOS's evidence gate abstains on deliberately invalid inputs; its numerical valid-case allocation is the same as a simple proportional cap. This is an invariant check, not policy efficacy.",
              "limitations": ["Fault labels are designed from the software input contract, so rejection is expected.",
                              "The test has no actual field measurements, actions, or outcomes.",
                              "Weather days share one gridded location; cases are repeated synthetic fixtures, not independent farms."]}
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    with (destination / "cases.jsonl").open("w") as stream:
        for case in cases:
            stream.write(json.dumps(case, sort_keys=True) + "\n")
    return report
