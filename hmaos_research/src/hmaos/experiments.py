"""Water-policy stress scenarios driven by recorded NASA POWER rainfall."""

from __future__ import annotations

import json
from pathlib import Path

from .agents import coordinate, irrigation_proposals
from .sources import read_power
from .twin import Action, Cell, Weather, step


def compare_irrigation(power_file: Path, destination: Path, *, capacity_mm: float = 100.0,
                       initial_moisture_mm: float = 40.0, assumed_et_mm_day: float = 4.0,
                       daily_budget_mm: float = 8.0) -> dict:
    """Equal-budget policy comparison. All soil water/ET settings are assumptions."""
    days = read_power(power_file)
    if not days:
        raise ValueError("No daily weather records")
    if not 0 <= initial_moisture_mm <= capacity_mm or min(assumed_et_mm_day, daily_budget_mm) < 0:
        raise ValueError("Invalid scenario parameters")
    initial = Cell(0, 0, initial_moisture_mm, capacity_mm, 10, 20, .2, 6.5, 5)
    state = {"adaptive": (initial,), "fixed_schedule": (initial,)}
    cumulative = {name: {"irrigation_mm": 0.0, "days_below_30pct_capacity": 0}
                  for name in state}
    log = []
    for day in days:
        if day["PRECTOTCORR"] is None:
            continue
        weather = Weather(day["PRECTOTCORR"], day["T2M"] or 25.0, assumed_et_mm_day,
                          f"NASA POWER rainfall, date={day['date']}; ET scenario assumption")
        for policy in state:
            cell = state[policy][0]
            if policy == "adaptive":
                proposed = irrigation_proposals(state[policy], weather)
            else:
                # Fixed schedule spends the same daily maximum every third day.
                day_index = len(log) // 2
                proposed = [Action((0, 0), daily_budget_mm if day_index % 3 == 0 else 0.0)]
            approved, audit = coordinate(proposed, irrigation_budget_mm=daily_budget_mm)
            result = step(state[policy], weather, approved)
            if abs(result.water_residual_mm) > 1e-7:
                raise AssertionError("Water-balance residual")
            state[policy] = result.cells
            cumulative[policy]["irrigation_mm"] += result.applied_irrigation_mm
            cumulative[policy]["days_below_30pct_capacity"] += int(result.cells[0].moisture_mm < .3 * capacity_mm)
            log.append({"date": day["date"], "policy": policy, "rain_mm": weather.rain_mm,
                        "irrigation_mm": result.applied_irrigation_mm,
                        "moisture_mm": result.cells[0].moisture_mm,
                        "water_residual_mm": result.water_residual_mm})
    destination.mkdir(parents=True, exist_ok=True)
    with (destination / "daily_water_trace.jsonl").open("w") as stream:
        for row in log:
            stream.write(json.dumps(row, sort_keys=True) + "\n")
    report = {"status": "counterfactual_water_scenario_not_field_validation",
              "weather_file": str(power_file), "recorded_weather_variable": "NASA POWER PRECTOTCORR",
              "assumptions": {"capacity_mm": capacity_mm, "initial_moisture_mm": initial_moisture_mm,
                              "reference_et_mm_day": assumed_et_mm_day,
                              "daily_irrigation_budget_mm": daily_budget_mm,
                              "fixed_schedule": "daily maximum every third day"},
              "results": cumulative,
              "limitations": ["Initial moisture, field capacity and ET are assumptions.",
                              "No observed irrigation actions or measured outcomes are available for validation.",
                              "No yield, profit, soil restoration or market benefit is inferred."]}
    (destination / "water_scenario.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
