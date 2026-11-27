"""Yield features available strictly before sowing, with source cutoffs."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
from statistics import mean

from .soere import harvest_observations, management_observations, soil_observations
from .sources import read_power


def preplant_features(raw_directory: Path, weather_file: Path) -> list[dict]:
    management = {(row["year"], row["cycle"], row["crop"]): row
                  for row in management_observations(raw_directory)}
    soil = [row for row in soil_observations(raw_directory) if row["depth_cm"] == [0, 10]
            and row["date"] is not None]
    by_plot = {}
    for row in soil:
        by_plot.setdefault(row["plot"], []).append(row)
    for rows in by_plot.values():
        rows.sort(key=lambda row: row["date"])
    weather = {row["date"]: row for row in read_power(weather_file)}
    output = []
    for harvest in harvest_observations(raw_directory):
        if not harvest["complete_record"]:
            continue
        schedule = management.get((harvest["year"], harvest["cycle"], harvest["crop"]))
        if schedule is None or schedule["sowing_date"] is None:
            continue
        cutoff = date.fromisoformat(schedule["sowing_date"])
        previous_days = [weather.get((cutoff - timedelta(days=offset)).isoformat())
                         for offset in range(1, 31)]
        available_days = [row for row in previous_days if row is not None
                          and row["T2M"] is not None and row["PRECTOTCORR"] is not None]
        if len(available_days) < 25:
            continue
        prior_soil = [row for row in by_plot.get(harvest["plot"], []) if row["date"] < cutoff.isoformat()]
        latest = prior_soil[-1] if prior_soil else None
        soil_age_days = (cutoff - date.fromisoformat(latest["date"])).days if latest else None
        output.append({"year": harvest["year"], "cycle": harvest["cycle"],
                       "crop": harvest["crop"], "plot": harvest["plot"],
                       "treatment": harvest["treatment"], "sowing_date": cutoff.isoformat(),
                       "last_soil_date": latest["date"] if latest else None,
                       "soil_age_days": soil_age_days,
                       "preplant_weather_days": len(available_days),
                       "preplant_rain_mm_30d": sum(row["PRECTOTCORR"] for row in available_days),
                       "preplant_mean_temp_c_30d": mean(row["T2M"] for row in available_days),
                       "ph_h2o": latest["ph_h2o"] if latest else None,
                       "available_p_mg_kg": latest["available_p_mg_kg"] if latest else None,
                       "exchangeable_k_cmol_kg": latest["exchangeable_k_cmol_kg"] if latest else None,
                       "organic_c_g_kg": latest["organic_c_g_kg"] if latest else None,
                       "nitrate_mg_kg": latest["nitrate_mg_kg"] if latest else None,
                       "fresh_yield_kg_m2": harvest["fresh_yield_kg_m2"]})
    return output
