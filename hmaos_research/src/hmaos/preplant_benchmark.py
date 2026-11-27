"""Preplant prediction with fold-contained preprocessing and fixed ridge penalty."""

from __future__ import annotations

from collections import defaultdict
import json
import math
from pathlib import Path
import random
from statistics import mean, median

from .features import preplant_features

NUMERIC = ("preplant_rain_mm_30d", "preplant_mean_temp_c_30d", "soil_age_days",
           "ph_h2o", "available_p_mg_kg", "exchangeable_k_cmol_kg",
           "organic_c_g_kg", "nitrate_mg_kg")
WEATHER = ("preplant_rain_mm_30d", "preplant_mean_temp_c_30d")
SOIL = tuple(key for key in NUMERIC if key not in WEATHER)


def _solve(matrix: list[list[float]], vector: list[float]) -> list[float]:
    n = len(vector)
    augmented = [matrix[i][:] + [vector[i]] for i in range(n)]
    for column in range(n):
        pivot = max(range(column, n), key=lambda row: abs(augmented[row][column]))
        if abs(augmented[pivot][column]) < 1e-10:
            raise ValueError("Singular model matrix")
        augmented[column], augmented[pivot] = augmented[pivot], augmented[column]
        factor = augmented[column][column]
        augmented[column] = [x / factor for x in augmented[column]]
        for row in range(n):
            if row == column:
                continue
            factor = augmented[row][column]
            augmented[row] = [a - factor * b for a, b in zip(augmented[row], augmented[column])]
    return [row[-1] for row in augmented]


def _fit(train: list[dict], numeric_keys: tuple[str, ...], penalty: float = 10.0):
    """Return a predictor; medians/scales/categories are learned only in train."""
    statistics = {}
    for key in numeric_keys:
        values = [row[key] for row in train if row[key] is not None]
        center = median(values) if values else 0.0
        scale = max(1e-6, (mean((value - center) ** 2 for value in values) ** .5) if values else 1.0)
        statistics[key] = (center, scale)
    categories = sorted({row["treatment"] for row in train})

    def vector(row):
        result = [1.0]
        for key in numeric_keys:
            center, scale = statistics[key]
            result.append(((row[key] if row[key] is not None else center) - center) / scale)
            result.append(float(row[key] is None))
        result.extend(float(row["treatment"] == category) for category in categories)
        return result

    x = [vector(row) for row in train]
    y = [row["fresh_yield_kg_m2"] for row in train]
    width = len(x[0])
    gram = [[sum(row[i] * row[j] for row in x) + (penalty if i == j and i else 0.0)
             for j in range(width)] for i in range(width)]
    rhs = [sum(row[i] * outcome for row, outcome in zip(x, y)) for i in range(width)]
    coefficients = _solve(gram, rhs)
    return lambda row: max(0.0, sum(a * b for a, b in zip(vector(row), coefficients)))


def _year_block_interval(rows: list[dict], candidate: str, reference: str,
                         *, seed: int = 20260929, draws: int = 2000) -> list[float]:
    years = sorted({row["year"] for row in rows})
    if len(years) < 3:
        return [float("nan"), float("nan")]
    by_year = {year: [row for row in rows if row["year"] == year] for year in years}
    rng = random.Random(seed)
    improvements = []
    for _ in range(draws):
        selected = [row for _ in years for row in by_year[rng.choice(years)]]
        improvements.append(mean(abs(row["observed_kg_m2"] - row[reference]) -
                                 abs(row["observed_kg_m2"] - row[candidate]) for row in selected))
    improvements.sort()
    return [improvements[int(.025 * (draws - 1))], improvements[int(.975 * (draws - 1))]]


def _candidate_predictors(train: list[dict]):
    crop_mean = mean(row["fresh_yield_kg_m2"] for row in train)
    treatments = defaultdict(list)
    for row in train:
        treatments[row["treatment"]].append(row["fresh_yield_kg_m2"])

    def treatment_predictor(row):
        values = treatments[row["treatment"]]
        return (sum(values) + 3 * crop_mean) / (len(values) + 3)

    return {"crop_mean_prediction": lambda row: crop_mean,
            "treatment_history_prediction": treatment_predictor,
            "weather_ridge_prediction": _fit(train, WEATHER),
            "soil_ridge_prediction": _fit(train, SOIL),
            "full_ridge_prediction": _fit(train, NUMERIC)}


def _choose_from_earlier_years(train: list[dict]) -> tuple[str, int]:
    """Inner rolling evaluation is confined to years earlier than the outer test."""
    candidates = ("treatment_history_prediction", "weather_ridge_prediction",
                  "soil_ridge_prediction", "full_ridge_prediction")
    errors = {name: [] for name in candidates}
    inner_years = 0
    for year in sorted({row["year"] for row in train}):
        inner_train = [row for row in train if row["year"] < year]
        inner_test = [row for row in train if row["year"] == year]
        if len(inner_train) < 40:
            continue
        predictors = _candidate_predictors(inner_train)
        inner_years += 1
        for row in inner_test:
            for name in candidates:
                errors[name].append(abs(row["fresh_yield_kg_m2"] - predictors[name](row)))
    if inner_years < 2:
        return "treatment_history_prediction", inner_years
    return min(candidates, key=lambda name: (mean(errors[name]), candidates.index(name))), inner_years


def benchmark_preplant(raw_directory: Path, weather_file: Path, destination: Path) -> dict:
    rows = preplant_features(raw_directory, weather_file)
    if not rows:
        raise ValueError("No preplant records with 25+ weather days")
    predictions = []
    for crop in sorted({row["crop"] for row in rows}):
        crop_rows = [row for row in rows if row["crop"] == crop]
        for year in sorted({row["year"] for row in crop_rows}):
            train = [row for row in crop_rows if row["year"] < year]
            test = [row for row in crop_rows if row["year"] == year]
            if len(train) < 40:
                continue
            predictors = _candidate_predictors(train)
            selected, inner_years = _choose_from_earlier_years(train)
            for row in test:
                candidates = {name: predictor(row) for name, predictor in predictors.items()}
                predictions.append({"crop": crop, "year": year, "plot": row["plot"],
                                    "sowing_date": row["sowing_date"],
                                    "last_soil_date": row["last_soil_date"],
                                    "observed_kg_m2": row["fresh_yield_kg_m2"],
                                    "selected_model": selected, "inner_validation_years": inner_years,
                                    "selected_prediction": candidates[selected], **candidates})
    results = {}
    for crop in sorted({row["crop"] for row in predictions}):
        subset = [row for row in predictions if row["crop"] == crop]
        candidates = ("crop_mean_prediction", "treatment_history_prediction",
                      "weather_ridge_prediction", "soil_ridge_prediction", "full_ridge_prediction",
                      "selected_prediction")
        results[crop] = {"n_plot_cycle_records": len(subset),
                         "n_holdout_years": len({row["year"] for row in subset}),
                         "mae_kg_m2": {name: mean(abs(row["observed_kg_m2"] - row[name]) for row in subset)
                                       for name in candidates},
                         "full_vs_treatment_mae_improvement_95pct_year_block_interval":
                             _year_block_interval(subset, "full_ridge_prediction", "treatment_history_prediction"),
                         "selected_vs_treatment_mae_improvement_95pct_year_block_interval":
                             _year_block_interval(subset, "selected_prediction", "treatment_history_prediction"),
                         "selected_models_by_year": {str(year): subset[next(i for i, row in enumerate(subset)
                                                                         if row["year"] == year)]["selected_model"]
                                                     for year in sorted({row["year"] for row in subset})},
                         "by_year_mae_kg_m2": {
                             str(year): {name: mean(abs(row["observed_kg_m2"] - row[name])
                                                    for row in subset if row["year"] == year)
                                         for name in candidates}
                             for year in sorted({row["year"] for row in subset})}}
    destination.mkdir(parents=True, exist_ok=True)
    with (destination / "preplant_predictions.jsonl").open("w") as stream:
        for row in predictions:
            stream.write(json.dumps(row, sort_keys=True) + "\n")
    result = {"status": "measured_preplant_prediction_not_intervention_efficacy",
              "weather_file": str(weather_file),
              "features": "30 days of observed NASA weather strictly before sowing, latest exact 0-10 cm soil sample strictly before sowing, historical treatment label",
              "split": "rolling calendar-year forecast; train uses only earlier harvest years, with imputation and standardization fitted within training fold",
              "ridge_penalty": 10.0, "results": results,
              "comparison": "All five methods evaluated on identical plot/cycle records within each crop. Weather-only, soil-only and full regressions are prespecified feature ablations; all include historical treatment labels.",
              "selection_rule": "For each outer year, select the lowest-error candidate by inner rolling evaluation using only earlier years; require two inner validation years or use treatment history. This rule was added after inspecting initial ablation results and is exploratory, not an untouched confirmatory test.",
              "limitations": ["The source trial is one site with fixed historical treatments.",
                              "Retrospective NASA data may be revised after real time; this is not a real-time prospective validation.",
                              "No HMAOS decisions were used in the field trial."]}
    (destination / "preplant_benchmark.json").write_text(json.dumps(result, indent=2) + "\n")
    return result
