"""Reproducible dataset and temporal-method audit before experiments."""

from __future__ import annotations

from collections import Counter, defaultdict
import json
from pathlib import Path

from .features import preplant_features
from .soere import (fertilizer_observations, harvest_observations,
                    management_observations, soil_observations)
from .sources import SOERE_FILE_IDS, read_power, sha256


def audit_sources(raw: Path, historical_weather: Path, destination: Path) -> dict:
    manifest_file = raw / "manifest.json"
    if not manifest_file.exists():
        raise FileNotFoundError("Download SOERE first to create a source manifest")
    manifest = json.loads(manifest_file.read_text())
    declared = {Path(row["file"]).name: row["sha256"] for row in manifest["files"]}
    hashes = {}
    for _, filename in SOERE_FILE_IDS.values():
        path = raw / filename
        hashes[filename] = {"declared": declared.get(filename), "actual": sha256(path),
                            "matches": declared.get(filename) == sha256(path)}
    soil = soil_observations(raw)
    applications = fertilizer_observations(raw)
    management = management_observations(raw)
    harvest = harvest_observations(raw)
    depths = Counter(f"{row['depth_cm'][0]}-{row['depth_cm'][1]}" for row in soil)
    soil_missing = defaultdict(lambda: defaultdict(lambda: {"measured": 0, "missing": 0}))
    for row in soil:
        for variable in ("ph_h2o", "nitrate_mg_kg", "ammonium_mg_kg",
                         "available_p_mg_kg", "exchangeable_k_cmol_kg", "organic_c_g_kg"):
            soil_missing[str(row["year"])][variable]["measured" if row[variable] is not None else "missing"] += 1
    weather_rows = read_power(historical_weather)
    features = preplant_features(raw, historical_weather)
    complete = [row for row in harvest if row["complete_record"]]
    harvest_keys = [(row["crop"], row["cycle"], row["plot"]) for row in harvest]
    feature_keys = [(row["crop"], row["cycle"], row["plot"]) for row in features]
    checks = {
        "source_hashes_match": all(row["matches"] for row in hashes.values()),
        "unique_harvest_plot_cycle": len(harvest_keys) == len(set(harvest_keys)),
        "no_negative_complete_harvest": all(row["mass_kg"] >= 0 for row in complete),
        "exact_cropped_area_for_complete_harvest": all(row["cropped_area_m2"] == 48 for row in complete),
        "no_future_soil_in_preplant_features": all(row["last_soil_date"] is None or
                                                     row["last_soil_date"] < row["sowing_date"] for row in features),
        "unique_preplant_plot_cycle": len(feature_keys) == len(set(feature_keys)),
    }
    report = {
        "status": "pass_with_disclosed_source_issues" if all(checks.values()) else "failed_checks",
        "checks": checks, "source_hashes": hashes,
        "counts": {"soil_rows": len(soil), "application_rows": len(applications),
                   "management_rows": len(management), "harvest_plot_cycle_rows": len(harvest),
                   "complete_harvest_rows": len(complete),
                   "incomplete_harvest_rows": len(harvest) - len(complete),
                   "harvest_year_discrepancies": sum(row["year_discrepancy"] for row in harvest),
                   "weather_daily_rows": len(weather_rows), "preplant_feature_rows": len(features)},
        "soil_depth_counts": dict(sorted(depths.items())),
        "soil_missing_by_year": {year: dict(variables) for year, variables in sorted(soil_missing.items())},
        "historical_synthetic_fertilizer_rows": sum("synthetic" in row["type"].lower() for row in applications),
        "crop_years": {crop: sorted({row["year"] for row in harvest if row["crop"] == crop})
                       for crop in sorted({row["crop"] for row in harvest})},
        "disclosures": [
            "The 21 lettuce C10 harvest source-year labels conflict with management year; both are retained.",
            "Soil depth bands change across years and are never silently pooled.",
            "Historical synthetic fertilizer is an observed comparator, not a HMAOS-permitted action.",
            "NASA POWER is gridded, near-real-time contextual weather, not an on-farm sensor.",
            "No recorded HMAOS interventions occur in the public trial.",
        ],
    }
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "source_audit.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
