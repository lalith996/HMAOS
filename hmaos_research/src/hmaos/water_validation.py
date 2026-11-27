"""2012 calibration / 2013 validation against measured USDA soil-water deficit."""

from __future__ import annotations

import json
from pathlib import Path
import random
from statistics import mean

from .usda_maize import USDA_DOI, measured_intervals
from .twin import predict_deficit_mm


def _treatment_block_interval(rows: list[dict], candidate: str, reference: str,
                              *, seed: int = 20260929, draws: int = 2000) -> list[float]:
    treatments = sorted({row["treatment_code"] for row in rows})
    by_treatment = {code: [row for row in rows if row["treatment_code"] == code]
                    for code in treatments}
    rng = random.Random(seed)
    improvements = []
    for _ in range(draws):
        selected = [row for _ in treatments for row in by_treatment[rng.choice(treatments)]]
        improvements.append(mean(abs(row["end_measured_deficit_mm"] - row[reference]) -
                                 abs(row["end_measured_deficit_mm"] - row[candidate]) for row in selected))
    improvements.sort()
    return [improvements[int(.025 * (draws - 1))], improvements[int(.975 * (draws - 1))]]


def _fit_coefficients(rows: list[dict]) -> tuple[float, float]:
    """Fit demand and gross-water coefficients, constrained to plausible ranges."""
    x1 = [row["reference_crop_demand_mm"] for row in rows]
    x2 = [-row["gross_water_mm"] for row in rows]
    y = [row["end_measured_deficit_mm"] - row["start_measured_deficit_mm"] for row in rows]
    a = sum(x * x for x in x1)
    b = sum(x * z for x, z in zip(x1, x2))
    c = sum(z * z for z in x2)
    d = sum(x * outcome for x, outcome in zip(x1, y))
    e = sum(z * outcome for z, outcome in zip(x2, y))
    determinant = a * c - b * b
    if determinant <= 1e-9:
        raise ValueError("Cannot identify water coefficients from training intervals")
    candidates = []
    unconstrained = ((d * c - b * e) / determinant, (a * e - b * d) / determinant)
    if 0 <= unconstrained[0] <= 2 and 0 <= unconstrained[1] <= 1:
        candidates.append(unconstrained)
    clip = lambda value, low, high: max(low, min(high, value))
    for water in (0.0, 1.0):
        candidates.append((clip((d - b * water) / a, 0.0, 2.0), water))
    for demand in (0.0, 2.0):
        candidates.append((demand, clip((e - b * demand) / c, 0.0, 1.0)))

    def training_loss(coefficients):
        demand, water = coefficients
        return sum((outcome - demand * demand_input + water * gross_input) ** 2
                   for outcome, demand_input, gross_input in zip(y, x1, [-z for z in x2]))

    return min(candidates, key=training_loss)


def validate_water_model(directory: Path, destination: Path) -> dict:
    intervals = measured_intervals(directory)
    train = [row for row in intervals if row["year"] == 2012]
    test = [row for row in intervals if row["year"] == 2013]
    if not train or not test:
        raise ValueError("Both 2012 training and 2013 measured validation intervals are required")
    demand_factor, water_factor = _fit_coefficients(train)
    rows = []
    for row in test:
        start = row["start_measured_deficit_mm"]
        predicted = predict_deficit_mm(start, row["reference_crop_demand_mm"], row["gross_water_mm"],
                                       demand_factor=demand_factor, water_factor=water_factor)
        naive = predict_deficit_mm(start, row["reference_crop_demand_mm"], row["gross_water_mm"])
        rows.append({**row, "persistence_prediction_mm": start,
                     "unit_coefficient_prediction_mm": naive,
                     "calibrated_prediction_mm": predicted})
    metric = lambda name: mean(abs(row["end_measured_deficit_mm"] - row[name]) for row in rows)
    by_treatment = {str(code): {"n_intervals": sum(row["treatment_code"] == code for row in rows),
                                "calibrated_mae_mm": mean(abs(row["end_measured_deficit_mm"] - row["calibrated_prediction_mm"])
                                                          for row in rows if row["treatment_code"] == code)}
                    for code in sorted({row["treatment_code"] for row in rows})}
    report = {"status": "independent_year_measured_water_state_validation",
              "source_doi": USDA_DOI, "train_year": 2012, "test_year": 2013,
              "train_intervals": len(train), "test_intervals": len(test),
              "fitted_coefficients": {"reference_crop_demand_factor": demand_factor,
                                      "gross_water_effective_fraction": water_factor},
              "mae_mm": {"persistence": metric("persistence_prediction_mm"),
                         "unit_coefficients": metric("unit_coefficient_prediction_mm"),
                         "calibrated": metric("calibrated_prediction_mm")},
              "treatment_block_bootstrap_95pct_mae_improvement_mm": {
                  "fixed_vs_persistence": _treatment_block_interval(rows, "unit_coefficient_prediction_mm",
                                                              "persistence_prediction_mm"),
                  "calibrated_vs_fixed": _treatment_block_interval(rows, "calibrated_prediction_mm",
                                                             "unit_coefficient_prediction_mm")},
              "by_treatment": by_treatment,
              "target": "intermittent treatment-level SWD_105 calculated from measured soil water to 105 cm",
              "inputs": "recorded gross irrigation, recorded gross precipitation, source reference ET and canopy coefficient",
              "limitations": ["One-step intervals start from a measured deficit; this is not a free-running season forecast.",
                              "Canopy coefficient is a source-derived retrospective covariate, not a live farm forecast.",
                              "Treatment-level inputs and deficit cannot validate plot-level HMAOS yield or agent decisions.",
                              "The source's predicted SWD column is excluded from fitting and scoring."]}
    destination.mkdir(parents=True, exist_ok=True)
    with (destination / "water_predictions_2013.jsonl").open("w") as stream:
        for row in rows:
            stream.write(json.dumps(row, sort_keys=True) + "\n")
    (destination / "water_validation.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
