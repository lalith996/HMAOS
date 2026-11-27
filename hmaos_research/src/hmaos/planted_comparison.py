"""Matched planted water-state scenario using historical gridded weather.

This is a policy mechanics check. The twin has no crop-growth or harvest model.
"""

from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path

from .agents import coordinate, irrigation_proposals
from .sources import read_power, sha256
from .twin import Action, Cell, Weather, step


def run_planted_comparison(power_file: Path, destination: Path) -> dict:
    raw = json.loads(power_file.read_text())
    manifest_file = power_file.with_suffix(".manifest.json")
    manifest = json.loads(manifest_file.read_text()) if manifest_file.exists() else None
    if manifest is not None and manifest.get("sha256") != sha256(power_file):
        raise ValueError("Weather source digest does not match manifest")
    days = read_power(power_file)
    if not days or any(day["PRECTOTCORR"] is None or day["T2M"] is None for day in days):
        raise ValueError("Comparison requires complete daily rainfall and temperature")
    cells = tuple(Cell(row, col, 40.0, 100.0, 10.0, 20.0, 0.2, 6.5, 5.0,
                       crop="tomato") for row in range(2) for col in range(2))
    policies = ("hmaos", "simple_capped_rule", "fixed_daily_schedule",
                "fixed_weekly_schedule")
    states = {policy: cells for policy in policies}
    budget_mm_sum = 8.0  # Four 1 m² plots: numerically 8 litres total per day.
    summaries = {policy: {"total_irrigation_litres": 0.0,
                          "cell_days_below_30pct_capacity": 0,
                          "days_with_cap_violation": 0,
                          "final_mean_moisture_mm": None}
                 for policy in policies}
    traces = []
    for day_index, day in enumerate(days):
        weather = Weather(day["PRECTOTCORR"], day["T2M"], 4.0,
                          f"NASA POWER daily gridded rainfall/temperature {day['date']}; ET assumed")
        for policy in policies:
            current = states[policy]
            if policy in {"fixed_daily_schedule", "fixed_weekly_schedule"}:
                amount = 2.0 if policy == "fixed_daily_schedule" or day_index % 7 == 0 else 0.0
                proposals = [Action((c.row, c.col), amount)
                             for c in current]
            else:
                # Both policies see the same state, rain, target and cap.
                proposals = irrigation_proposals(current, weather)
            approved, audit = coordinate(proposals, irrigation_budget_mm=budget_mm_sum)
            evolved = step(current, weather, approved)
            if abs(evolved.water_residual_mm) > 1e-7:
                raise AssertionError("Water balance did not close")
            if any(c.crop != "tomato" or c.harvested_kg != 0 for c in evolved.cells):
                raise AssertionError("Crop identity or non-modelled harvest changed")
            states[policy] = evolved.cells
            used = evolved.applied_irrigation_mm
            summary = summaries[policy]
            summary["total_irrigation_litres"] += used
            summary["cell_days_below_30pct_capacity"] += sum(
                c.moisture_mm < 30.0 for c in evolved.cells)
            summary["days_with_cap_violation"] += int(used > budget_mm_sum + 1e-9)
            traces.append({"date": day["date"], "policy": policy,
                           "crop": "tomato", "rain_mm": weather.rain_mm,
                           "mean_temperature_c": weather.mean_temp_c,
                           "assumed_et_mm_per_day": weather.reference_et_mm,
                           "requests": [asdict(a) for a in proposals],
                           "approved_actions": [asdict(a) for a in approved],
                           "requested_water_mm_sum": audit["requested_water_mm"],
                           "applied_water_mm_sum": used,
                           "ending_cells": [asdict(c) for c in evolved.cells],
                           "water_balance_residual_mm_sum": evolved.water_residual_mm})
    for policy in policies:
        summaries[policy]["total_irrigation_litres"] = round(
            summaries[policy]["total_irrigation_litres"], 6)
        summaries[policy]["final_mean_moisture_mm"] = round(
            sum(c.moisture_mm for c in states[policy]) / len(cells), 6)
    report = {
        "status": "matched_planted_counterfactual_water_state_only",
        "input_file": str(power_file), "input_sha256": sha256(power_file),
        "weather_source_url": manifest.get("source_url") if manifest else None,
        "weather_retrieved_utc": manifest.get("retrieved_utc") if manifest else None,
        "weather_requested_latitude": manifest.get("latitude") if manifest else None,
        "weather_requested_longitude": manifest.get("longitude") if manifest else None,
        "weather_response_geometry": raw.get("geometry"),
        "weather_response_header": raw.get("header"),
        "weather_response_parameter_metadata": raw.get("parameters"),
        "first_day_and_planting_date": days[0]["date"], "last_day": days[-1]["date"],
        "weather_records": len(days), "weather_variables": {
            "PRECTOTCORR": "daily precipitation, mm/day",
            "T2M": "daily mean air temperature, Celsius"},
        "geometry": "2x2 cells, each 1 m2, total planted area 4 m2",
        "crop_each_cell": "tomato", "initial_cells": [asdict(c) for c in cells],
        "shared_conditions": {"weather": "same historical NASA POWER daily series",
                              "initial_soil": "same assumed values in every arm",
                              "information": "same current state and same day's recorded rain/temperature",
                              "daily_water_cap": "sum of four cell irrigation depths <= 8 mm, equivalent to 8 L over four 1 m2 cells",
                              "permitted_amendments": [], "applied_amendments_kg": 0,
                              "reference_et_mm_per_day": 4.0},
        "policies": {"hmaos": "60%-capacity request plus proportional 8 L cap",
                     "simple_capped_rule": "same transparent request and cap, without agent framing",
                     "fixed_daily_schedule": "2 mm to each cell every day, fixed before seeing weather",
                     "fixed_weekly_schedule": "2 mm to each cell every seventh day, starting planting day; no soil response"},
        "seed": None, "deterministic": True, "summary": summaries,
        "trace_file": "daily_planted_trace.jsonl", "n_trace_rows": len(traces),
        "limitations": ["Historical gridded weather is not plot weather or a forecast.",
                        "Initial soil water, capacity, nutrients and ET are assumptions.",
                        "The crop name does not affect the current water balance.",
                        "The twin has no growth, nutrient turnover or harvest model; zero harvested_kg is a placeholder, not crop failure.",
                        "No measured intervention outcome or farm benefit is estimated."]}
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "daily_planted_trace.jsonl").write_text(
        "".join(json.dumps(row, sort_keys=True) + "\n" for row in traces))
    (destination / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
