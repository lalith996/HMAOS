"""Forward holdout of measured soil chemistry, matched by plot and depth."""

from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path
from statistics import mean

from .soere import soil_observations
from .sources import SOERE_DOI

VARIABLES = ("ph_h2o", "nitrate_mg_kg", "available_p_mg_kg",
             "exchangeable_k_cmol_kg", "organic_c_g_kg")


def soil_forward_benchmark(directory: Path, destination: Path, test_year: int = 2023) -> dict:
    samples = soil_observations(directory)
    groups = defaultdict(list)
    for sample in samples:
        groups[(sample["plot"], tuple(sample["depth_cm"]))].append(sample)
    pairs = []
    for (plot, depth), observations in groups.items():
        observations.sort(key=lambda row: (row["date"] or "", row["cycle"]))
        for previous, current in zip(observations, observations[1:]):
            if previous["date"] and current["date"] and previous["date"] < current["date"]:
                pairs.append({"plot": plot, "depth_cm": depth, "previous": previous, "current": current})
    train = [pair for pair in pairs if pair["current"]["year"] < test_year]
    test = [pair for pair in pairs if pair["current"]["year"] == test_year and pair["previous"]["year"] < test_year]
    if not train or not test:
        raise ValueError("No matched prior observations for forward holdout")
    output = {}
    prediction_rows = []
    for variable in VARIABLES:
        by_depth: dict[tuple[int, int], list[float]] = defaultdict(list)
        by_treatment_depth: dict[tuple[str, tuple[int, int]], list[float]] = defaultdict(list)
        for pair in train:
            old, new = pair["previous"][variable], pair["current"][variable]
            if old is None or new is None:
                continue
            delta = new - old
            by_depth[pair["depth_cm"]].append(delta)
            by_treatment_depth[(pair["current"]["treatment"], pair["depth_cm"])].append(delta)
        errors_persistence = []
        errors_historical = []
        for pair in test:
            old, new = pair["previous"][variable], pair["current"][variable]
            if old is None or new is None:
                continue
            fallback = mean(by_depth[pair["depth_cm"]]) if by_depth[pair["depth_cm"]] else 0.0
            values = by_treatment_depth[(pair["current"]["treatment"], pair["depth_cm"])]
            delta_hat = (sum(values) + 3 * fallback) / (len(values) + 3)
            estimate = old + delta_hat
            errors_persistence.append(abs(new - old))
            errors_historical.append(abs(new - estimate))
            prediction_rows.append({"variable": variable, "plot": pair["plot"], "depth_cm": pair["depth_cm"],
                                    "previous_year": pair["previous"]["year"], "test_year": test_year,
                                    "observed": new, "persistence_prediction": old,
                                    "historical_change_prediction": estimate})
        if errors_persistence:
            output[variable] = {"n_matched_samples": len(errors_persistence),
                                "persistence_mae": mean(errors_persistence),
                                "historical_change_mae": mean(errors_historical),
                                "unit": {"ph_h2o": "pH", "nitrate_mg_kg": "mg/kg",
                                         "available_p_mg_kg": "mg/kg", "exchangeable_k_cmol_kg": "cmol(+)/kg",
                                         "organic_c_g_kg": "g/kg"}[variable]}
        else:
            output[variable] = {"n_matched_samples": 0, "status": "not_evaluable_due_to_missing_values"}
    destination.mkdir(parents=True, exist_ok=True)
    with (destination / "soil_predictions.jsonl").open("w") as stream:
        for row in prediction_rows:
            stream.write(json.dumps(row, sort_keys=True) + "\n")
    result = {"status": "measured_soil_forward_prediction_only", "source_doi": SOERE_DOI,
              "test_year": test_year, "split": "train earlier measurement pairs only; test later same-plot same-depth pairs",
              "results": output,
              "limits": ["Depths are matched exactly; no interpolation or bulk-density conversion.",
                         "Soil treatment associations do not identify HMAOS intervention effects.",
                         "This is one site and one held-out final year."]}
    (destination / "soil_benchmark.json").write_text(json.dumps(result, indent=2) + "\n")
    return result
