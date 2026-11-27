"""Causal retrospective replay of the USDA maize water-state series."""

from __future__ import annotations

from collections import defaultdict
from datetime import date
import json
import math
from pathlib import Path
import random
from statistics import mean

from .digital_twin import advance_water_twin, assimilate_water_twin, initialize_water_twin
from .usda_maize import USDA_DOI, daily_water_rows, measured_intervals
from .water_validation import _fit_coefficients


def _metrics(rows: list[dict]) -> dict:
    error = [row["prediction_mm"] - row["measured_deficit_mm"] for row in rows]
    baseline = [row["persistence_mm"] - row["measured_deficit_mm"] for row in rows]
    return {"n_targets": len(rows), "mae_mm": mean(map(abs, error)),
            "rmse_mm": math.sqrt(mean(value * value for value in error)),
            "bias_mm": mean(error), "persistence_mae_mm": mean(map(abs, baseline)),
            "updates": sum(row["assimilated_after_scoring"] for row in rows),
            "max_observation_age_days": max(row["observation_age_days"] for row in rows)}


def _block_interval(rows: list[dict], *, seed: int = 20260930, draws: int = 2000) -> list[float]:
    groups = defaultdict(list)
    for row in rows:
        groups[row["treatment_code"]].append(row)
    codes = sorted(groups)
    rng = random.Random(seed)
    values = []
    for _ in range(draws):
        sample = [row for _ in codes for row in groups[rng.choice(codes)]]
        values.append(mean(abs(row["persistence_mm"] - row["measured_deficit_mm"])
                           - abs(row["prediction_mm"] - row["measured_deficit_mm"])
                           for row in sample))
    values.sort()
    return [values[int(.025 * (draws - 1))], values[int(.975 * (draws - 1))]]


def _replay(days: list[dict], cadence_days: int | None, demand_factor: float,
            water_factor: float, policy: str) -> list[dict]:
    measured = [i for i, row in enumerate(days) if row["measured_deficit_mm"] is not None]
    if len(measured) < 2:
        return []
    first = days[measured[0]]
    source = first["source_doi"]
    state = initialize_water_twin(date.fromisoformat(first["date"]), first["measured_deficit_mm"], source)
    output = []
    for row in days[measured[0] + 1:measured[-1] + 1]:
        required = ("reference_et_mm", "canopy_coefficient", "precip_gross_mm", "irrigation_gross_mm")
        if any(row[key] is None for key in required):
            raise ValueError(f"Missing daily replay input on {row['date']}")
        state = advance_water_twin(state, date.fromisoformat(row["date"]),
                                   row["reference_et_mm"] * row["canopy_coefficient"],
                                   row["precip_gross_mm"] + row["irrigation_gross_mm"],
                                   demand_factor=demand_factor, water_factor=water_factor)
        observed = row["measured_deficit_mm"]
        if observed is None:
            continue
        age = (state.date - state.last_observed_date).days
        update = cadence_days is not None and age >= cadence_days
        output.append({"policy": policy, "year": row["year"],
                       "treatment_code": row["treatment_code"], "date": row["date"],
                       "measured_deficit_mm": observed, "prediction_mm": state.predicted_deficit_mm,
                       "persistence_mm": state.last_observed_deficit_mm,
                       "observation_age_days": age, "assimilated_after_scoring": update})
        if update:
            state = assimilate_water_twin(state, state.date, observed, row["source_doi"])
    return output


def replay_water_twin(directory: Path, destination: Path) -> dict:
    training = [row for row in measured_intervals(directory) if row["year"] == 2012]
    if not training:
        raise ValueError("2012 training intervals are required")
    fitted = _fit_coefficients(training)
    groups = defaultdict(list)
    for row in daily_water_rows(directory):
        if row["year"] == 2013:
            groups[row["treatment_code"]].append(row)
    if not groups:
        raise ValueError("2013 test data are required")
    schedules = {"every_measurement": 0, "7_days": 7, "14_days": 14,
                 "30_days": 30, "never": None}
    predictions = []
    summary = {}
    for name, cadence in schedules.items():
        rows = [prediction for code in sorted(groups)
                for prediction in _replay(sorted(groups[code], key=lambda day: day["date"]),
                                          cadence, 1.0, 1.0, name)]
        if not rows:
            raise ValueError("No measured 2013 replay targets")
        summary[name] = {**_metrics(rows),
                         "treatment_block_bootstrap_95pct_mae_improvement_mm": _block_interval(rows)}
        predictions.extend(rows)
    fitted_rows = [prediction for code in sorted(groups)
                   for prediction in _replay(sorted(groups[code], key=lambda day: day["date"]),
                                             None, *fitted, "never_2012_fitted")]
    summary["never_2012_fitted"] = {**_metrics(fitted_rows),
                                    "treatment_block_bootstrap_95pct_mae_improvement_mm": _block_interval(fitted_rows)}
    predictions.extend(fitted_rows)
    report = {"status": "retrospective_measured_state_replay", "source_doi": USDA_DOI,
              "training_year": 2012, "test_year": 2013, "training_intervals": len(training),
              "treatment_count": len(groups), "fitted_demand_factor": fitted[0],
              "fitted_water_factor": fitted[1], "schedules": summary,
              "evaluation_unit": "treatment by later measured date; twelve treatments share one site",
              "cadence_rule": "At a measured date, update after scoring if at least the scheduled number of days has elapsed since the last update; never has no later updates.",
              "method": "Initialize each treatment from its first measured SWD_105. Advance daily with recorded weather and irrigation through later measured dates. Score before any same-day measured-state update. Persistence receives identical updates.",
              "interpretation": "Full-season open-loop drift is a failure mode; periodic measurement updates are necessary for this water-state component. Schedule comparisons are exploratory, not a selected optimum.",
              "limitations": ["Retrospective reconstruction conditions on recorded 2013 irrigation and weather, not prospective forecasts.",
                              "Source canopy coefficient uses interpolated measured canopy cover and may not be available operationally.",
                              "Cadence policies were explored after inspecting 2013 data; their relative ranking is not an independent test.",
                              "Twelve treatments share one Colorado site and weather; treatment-block bootstrap does not capture site uncertainty.",
                              "Measured deficit is treatment-level; there is no India transfer or HMAOS policy, yield, economic, nutrient or farm-outcome validation.",
                              "The source-predicted SWD column is not used."]}
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    with (destination / "predictions.jsonl").open("w") as stream:
        for row in predictions:
            stream.write(json.dumps(row, sort_keys=True) + "\n")
    return report
