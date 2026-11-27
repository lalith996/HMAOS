"""Calibrated one-layer water model and seasonal maize grain response.

This is not AquaCrop and is not validated for intervention advice. All choices
are frozen in CROP_RESPONSE_PLANNER_PROTOCOL.md before held-out scoring.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta
from itertools import product
import json
import math
from pathlib import Path
import random
from statistics import mean

from openpyxl import load_workbook

from .sources import sha256
from .usda_maize import daily_water_rows

PLANTING = {2012: date(2012, 4, 30), 2013: date(2013, 5, 15)}
HARVEST = {2012: date(2012, 10, 18), 2013: date(2013, 11, 4)}


@dataclass(frozen=True)
class CropParameters:
    total_available_water_mm: float
    irrigation_efficiency: float
    demand_scale: float
    readily_available_fraction: float = 0.55


def crop_coefficient(days_after_planting: int) -> float:
    if days_after_planting < 0:
        raise ValueError("Planting must precede crop simulation")
    if days_after_planting < 30:
        return 0.3
    if days_after_planting < 70:
        return 0.3 + 0.9 * (days_after_planting - 30) / 40
    if days_after_planting < 120:
        return 1.2
    return max(0.35, 1.2 - 0.85 * (days_after_planting - 120) / 50)


def crop_water_step(depletion_mm: float, rain_mm: float, irrigation_mm: float,
                    eto_mm: float, crop_day: int, parameters: CropParameters) -> dict:
    values = (depletion_mm, rain_mm, irrigation_mm, eto_mm, parameters.total_available_water_mm,
              parameters.irrigation_efficiency, parameters.demand_scale)
    if not all(math.isfinite(x) and x >= 0 for x in values):
        raise ValueError("Finite nonnegative water/model inputs required")
    taw = parameters.total_available_water_mm
    if taw <= 0 or depletion_mm > taw or not 0 < parameters.irrigation_efficiency <= 1:
        raise ValueError("Invalid reservoir or irrigation efficiency")
    if not 0 < parameters.readily_available_fraction < 1:
        raise ValueError("Invalid readily available fraction")
    supply = rain_mm + parameters.irrigation_efficiency * irrigation_mm
    drainage = max(0.0, supply - depletion_mm)
    wet_depletion = max(0.0, depletion_mm - supply)
    threshold = parameters.readily_available_fraction * taw
    stress = min(1.0, max(0.0, (taw - wet_depletion) / (taw - threshold)))
    potential = eto_mm * crop_coefficient(crop_day) * parameters.demand_scale
    actual = min(taw - wet_depletion, potential * stress)
    final = wet_depletion + actual
    residual = (taw - final) - ((taw - depletion_mm) + supply - actual - drainage)
    return {"depletion_mm": final, "actual_et_mm": actual, "potential_et_mm": potential,
            "stress_factor": stress, "drainage_mm": drainage, "water_residual_mm": residual}


def maize_sources(root: Path) -> dict:
    path = root / "data/raw/usda_maize/2012-2013_Maize_Compiled_database.xlsx"
    workbook = load_workbook(path, data_only=True, read_only=True)
    harvests = []
    iterator = iter(workbook["Annual data by plot"].values)
    next(iterator)
    headers = list(next(iterator))
    excluded = []
    for values in iterator:
        row = dict(zip(headers, values))
        if row.get("Year") not in (2012, 2013):
            continue
        item = {"year": int(row["Year"]), "plot": row["Plot"], "treatment": int(row["Trt_code"])}
        grain, et = row["Grain Yield_15.5%mc_Kg ha-1"], row["Annual_ETc mm"]
        if not isinstance(grain, (int, float)) or not math.isfinite(grain) or grain < 0:
            excluded.append({**item, "reason": "missing_or_invalid_grain_yield"})
            continue
        item.update(observed_grain_kg_ha=float(grain), source_annual_et_mm=float(et)
                    if isinstance(et, (int, float)) and math.isfinite(et) and et >= 0 else None)
        harvests.append(item)
    hourly = defaultdict(list)
    iterator = iter(workbook["Weather data"].values)
    headers = list(next(iterator))
    for values in iterator:
        row = dict(zip(headers, values))
        if not isinstance(row.get("TIMESTAMP"), datetime):
            continue
        # Timestamps mark the end of the hour; midnight belongs to the prior day.
        day = (row["TIMESTAMP"] - timedelta(hours=1)).date()
        value = row.get("ETo")
        hourly[day].append(float(value) if isinstance(value, (int, float)) and math.isfinite(value) else None)
    workbook.close()
    eto = {day: max(0.0, sum(values)) for day, values in hourly.items()
           if len(values) == 24 and all(value is not None for value in values)}
    daily = defaultdict(list)
    for row in daily_water_rows(root / "data/raw/usda_maize"):
        day = date.fromisoformat(row["date"])
        if PLANTING[row["year"]] <= day <= HARVEST[row["year"]]:
            daily[(row["year"], row["treatment_code"])].append({**row, "eto_mm": eto.get(day)})
    failures = []
    for key, days in daily.items():
        days.sort(key=lambda r: r["date"])
        expected = (HARVEST[key[0]] - PLANTING[key[0]]).days + 1
        dates_match = [r["date"] for r in days] == [
            (PLANTING[key[0]] + timedelta(days=i)).isoformat() for i in range(expected)]
        if not dates_match or any(r["eto_mm"] is None or r["precip_gross_mm"] is None or
                                       r["irrigation_gross_mm"] is None for r in days):
            failures.append({"year": key[0], "treatment": key[1], "reason": "incomplete_daily_climate_or_management"})
    failed = {(r["year"], r["treatment"]) for r in failures}
    return {"daily": {key: value for key, value in daily.items() if key not in failed},
            "harvests": [r for r in harvests if (r["year"], r["treatment"]) not in failed],
            "exclusions": excluded + failures, "source_sha256": sha256(path)}


def replay_crop(days: list[dict], parameters: CropParameters) -> list[dict]:
    depletion = 45.0
    rows = []
    planting = PLANTING[days[0]["year"]]
    for source in days:
        crop_day = (date.fromisoformat(source["date"]) - planting).days
        result = crop_water_step(depletion, source["precip_gross_mm"], source["irrigation_gross_mm"],
                                 source["eto_mm"], crop_day, parameters)
        depletion = result["depletion_mm"]
        rows.append({"date": source["date"], "year": source["year"],
                     "treatment": source["treatment_code"], **result,
                     "observed_deficit_mm": source["measured_deficit_mm"],
                     "gross_irrigation_mm": source["irrigation_gross_mm"],
                     "source_eto_mm": source["eto_mm"]})
    return rows


def fit_response(pairs: list[tuple[float, float]]) -> dict:
    if len(pairs) < 3:
        raise ValueError("At least three treatment means required")
    x_mean, y_mean = mean(p[0] for p in pairs), mean(p[1] for p in pairs)
    variance = sum((x - x_mean) ** 2 for x, _ in pairs)
    slope = max(0.0, sum((x - x_mean) * (y - y_mean) for x, y in pairs) / variance) if variance else 0.0
    return {"intercept_kg_ha": y_mean - slope * x_mean, "slope_kg_ha_per_mm": slope}


def predicted_grain(et_mm: float, response: dict) -> float:
    return max(0.0, response["intercept_kg_ha"] + response["slope_kg_ha_per_mm"] * et_mm)


def evaluate_crop_response(root: Path) -> dict:
    sources = maize_sources(root)
    candidates = []
    for taw, efficiency, scale in product((150.0, 200.0, 250.0), (0.6, 0.8, 1.0), (0.8, 1.0, 1.2)):
        parameters = CropParameters(taw, efficiency, scale)
        errors = []
        for (year, _), days in sources["daily"].items():
            if year == 2012:
                errors.extend(abs(r["depletion_mm"] - r["observed_deficit_mm"]) for r in replay_crop(days, parameters)
                              if r["observed_deficit_mm"] is not None and r["observed_deficit_mm"] >= 0)
        candidates.append({"parameters": asdict(parameters), "training_water_mae_mm": mean(errors),
                           "n_measured_water_targets": len(errors)})
    selected = min(candidates, key=lambda r: (r["training_water_mae_mm"], json.dumps(r["parameters"], sort_keys=True)))
    parameters = CropParameters(**selected["parameters"])
    traces = [r for days in sources["daily"].values() for r in replay_crop(days, parameters)]
    cumulative = defaultdict(float)
    for r in traces:
        cumulative[(r["year"], r["treatment"])] += r["actual_et_mm"]
    training = defaultdict(list)
    for row in sources["harvests"]:
        if row["year"] == 2012:
            training[row["treatment"]].append(row)
    response = fit_response([(cumulative[(2012, t)], mean(r["observed_grain_kg_ha"] for r in rows))
                             for t, rows in training.items()])
    diagnostic = fit_response([(mean(r["source_annual_et_mm"] for r in rows if r["source_annual_et_mm"] is not None),
                               mean(r["observed_grain_kg_ha"] for r in rows)) for rows in training.values()])
    baseline = mean(r["observed_grain_kg_ha"] for rows in training.values() for r in rows)
    predictions = []
    for row in sources["harvests"]:
        if row["year"] == 2013:
            predictions.append({**row, "model_grain_kg_ha": predicted_grain(cumulative[(2013, row["treatment"])], response),
                                "source_et_diagnostic_grain_kg_ha": predicted_grain(row["source_annual_et_mm"], diagnostic)
                                if row["source_annual_et_mm"] is not None else None,
                                "training_mean_grain_kg_ha": baseline})
    if not predictions:
        raise ValueError("No held-out yield records")
    errors = {name: mean(abs(r[name] - r["observed_grain_kg_ha"]) for r in predictions if r[name] is not None)
              for name in ("model_grain_kg_ha", "source_et_diagnostic_grain_kg_ha", "training_mean_grain_kg_ha")}
    grouped = defaultdict(list)
    for r in predictions:
        grouped[r["treatment"]].append(r)
    blocks = list(grouped.values())
    rng = random.Random(20261001)
    differences = []
    for _ in range(1000):
        sample = [r for block in rng.choices(blocks, k=len(blocks)) for r in block]
        differences.append(mean(abs(r["training_mean_grain_kg_ha"] - r["observed_grain_kg_ha"])
                                - abs(r["model_grain_kg_ha"] - r["observed_grain_kg_ha"]) for r in sample))
    differences.sort()
    water = [r for r in traces if r["year"] == 2013 and r["observed_deficit_mm"] is not None and r["observed_deficit_mm"] >= 0]
    treatment_results = {}
    for t, rows in sorted(grouped.items()):
        observed = mean(r["observed_grain_kg_ha"] for r in rows)
        model = rows[0]["model_grain_kg_ha"]
        treatment_results[str(t)] = {"n_plots": len(rows), "observed_grain_mean_kg_ha": observed,
                                     "model_grain_kg_ha": model, "absolute_error_kg_ha": abs(model - observed),
                                     "baseline_absolute_error_kg_ha": abs(baseline - observed)}
    report = {"status": "heldout_one_site_crop_water_response_experiment",
              "protocol": "docs/CROP_RESPONSE_PLANNER_PROTOCOL.md", "source_sha256": sources["source_sha256"],
              "protocol_sha256": sha256(root / "docs/CROP_RESPONSE_PLANNER_PROTOCOL.md"),
              "calibration_year": 2012, "test_year": 2013, "site": "colorado_lirf",
              "model": "one-layer FAO-56-inspired stress balance plus fitted seasonal ET-to-grain response; not AquaCrop",
              "parameters": asdict(parameters), "response": response, "source_et_diagnostic_response": diagnostic,
              "training_mean_grain_kg_ha": baseline, "parameter_candidates": candidates,
              "n_training_plots": sum(len(rows) for rows in training.values()), "n_test_plots": len(predictions),
              "plot_mae_kg_ha": errors, "model_minus_baseline_plot_mae_kg_ha": errors["model_grain_kg_ha"] - errors["training_mean_grain_kg_ha"],
              "baseline_minus_model_95pct_treatment_block_interval_kg_ha": [differences[24], differences[974]],
              "treatment_mean_mae_kg_ha": mean(r["absolute_error_kg_ha"] for r in treatment_results.values()),
              "by_treatment": treatment_results, "exclusions": sources["exclusions"],
              "heldout_water_targets": len(water),
              "heldout_water_mae_mm": mean(abs(r["depletion_mm"] - r["observed_deficit_mm"]) for r in water),
              "initial_depletion_persistence_mae_mm": mean(abs(45.0 - r["observed_deficit_mm"]) for r in water),
              "max_abs_water_residual_mm": max(abs(r["water_residual_mm"]) for r in traces),
              "validated_for_intervention_planning": False,
              "limitations": ["One site, one held-out year; no independent-site measured crop-response test.",
                              "Crop dates and coefficient stages are simplified; initialization is assumed.",
                              "One-layer stress-scaled total ET approximates both soil evaporation and transpiration.",
                              "Source measured SWD is scored at an assumed end-of-day timing.",
                              "Diagnostic test annual ET is retrospective; it is not an operational forecast.",
                              "No crop rotation, nutrient cycling, measured profit or HMAOS intervention is modeled.",
                              "The earlier Texas transfer failure remains valid and unchanged."]}
    destination = root / "results/crop_response"
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    for name, rows in (("daily_crop_trace.jsonl", traces), ("yield_predictions_2013.jsonl", predictions)):
        (destination / name).write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    return report
