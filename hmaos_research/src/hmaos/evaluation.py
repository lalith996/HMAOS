"""Honest historical prediction benchmark on measured field-trial harvests."""

from __future__ import annotations

from collections import defaultdict
import json
import math
from pathlib import Path
import random
from statistics import mean, median

from .soere import harvest_observations
from .sources import SOERE_DOI


def _mae(actual: list[float], predicted: list[float]) -> float:
    return mean(abs(a - p) for a, p in zip(actual, predicted))


def _bootstrap_year_interval(rows: list[dict], *, seed: int = 20260929,
                             repetitions: int = 2000) -> list[float]:
    """95% interval on improvement: baseline MAE minus treatment-model MAE."""
    years = sorted(set(row["year"] for row in rows))
    if len(years) < 3:
        return [float("nan"), float("nan")]
    by_year = {year: [row for row in rows if row["year"] == year] for year in years}
    rng = random.Random(seed)
    values = []
    for _ in range(repetitions):
        selected = [row for _ in years for row in by_year[rng.choice(years)]]
        values.append(mean(row["baseline_abs_error"] - row["treatment_abs_error"] for row in selected))
    values.sort()
    return [values[int(.025 * (repetitions - 1))], values[int(.975 * (repetitions - 1))]]


def benchmark(directory: Path, destination: Path) -> dict:
    """Leave an entire calendar year out. Treatment is descriptive, not an agent action.

    The source README identifies six cropped beds of 8 m² per plot. Thus the
    sum of six lettuce/carrot bed records or five tomato plot-level harvests
    is divided by 48 m². This is fresh harvest mass, not marketable yield.
    """
    records = [row for row in harvest_observations(directory) if row["complete_record"]]
    if not records:
        raise ValueError("No complete measured harvest records")
    predictions = []
    for test_year in sorted({row["year"] for row in records}):
        train = [row for row in records if row["year"] != test_year]
        test = [row for row in records if row["year"] == test_year]
        by_crop: dict[str, list[float]] = defaultdict(list)
        by_treatment: dict[tuple[str, str], list[float]] = defaultdict(list)
        for row in train:
            by_crop[row["crop"]].append(row["fresh_yield_kg_m2"])
            by_treatment[(row["crop"], row["treatment"])].append(row["fresh_yield_kg_m2"])
        for row in test:
            crop_values = by_crop[row["crop"]]
            if not crop_values:
                continue
            baseline = mean(crop_values)
            treatment_values = by_treatment[(row["crop"], row["treatment"])]
            # Fixed shrinkage prevents tiny treatment groups from dominating.
            treatment_prediction = ((sum(treatment_values) + 3 * baseline) /
                                    (len(treatment_values) + 3))
            predictions.append({"year": test_year, "crop": row["crop"], "cycle": row["cycle"],
                                "plot": row["plot"], "treatment": row["treatment"],
                                "observed_fresh_kg_m2": row["fresh_yield_kg_m2"],
                                "crop_mean_prediction": baseline,
                                "historical_treatment_prediction": treatment_prediction,
                                "baseline_abs_error": abs(row["fresh_yield_kg_m2"] - baseline),
                                "treatment_abs_error": abs(row["fresh_yield_kg_m2"] - treatment_prediction)})
    metrics = {}
    for crop in sorted({row["crop"] for row in predictions}):
        subset = [row for row in predictions if row["crop"] == crop]
        baseline = mean(row["baseline_abs_error"] for row in subset)
        treatment = mean(row["treatment_abs_error"] for row in subset)
        metrics[crop] = {"n_plot_cycle_records": len(subset), "n_holdout_years": len({r["year"] for r in subset}),
                         "crop_mean_mae_kg_m2": baseline,
                         "historical_treatment_mae_kg_m2": treatment,
                         "mae_improvement_kg_m2": baseline - treatment,
                         "year_block_bootstrap_95pct_improvement": _bootstrap_year_interval(subset)}
    destination.mkdir(parents=True, exist_ok=True)
    with (destination / "predictions.jsonl").open("w") as stream:
        for row in predictions:
            stream.write(json.dumps(row, sort_keys=True) + "\n")
    result = {"source_doi": SOERE_DOI, "status": "measured_harvest_prediction_only",
              "split": "leave-one-calendar-year-out; train excludes all records from test year",
              "targets": "recorded fresh harvest kg/m² cropped bed area per plot/cycle, per crop",
              "models": ["training-crop mean", "training-crop-treatment mean shrunk by three crop-mean pseudo-observations"],
              "results": metrics,
              "limits": ["Treatment association is not a causal effect or agent-policy uplift.",
                         "48 m² cropped bed area is applied to each plot; plant count and commercial grading are not adjusted.",
                         "No proposed agent actions were carried out in this historical trial.",
                         "Weather and soil features are not yet used by this benchmark."]}
    (destination / "benchmark.json").write_text(json.dumps(result, indent=2) + "\n")
    return result
