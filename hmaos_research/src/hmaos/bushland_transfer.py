"""Fixed-rule, independent-site retrospective sunflower water-state check."""

from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
import json
import math
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

from openpyxl import load_workbook

from .digital_twin import advance_water_twin, assimilate_water_twin, initialize_water_twin
from .sources import fetch_power, read_power, sha256

SOIL_DOI = "10.15482/USDA.ADC/1526332"
BALANCE_DOI = "10.15482/USDA.ADC/1528081"
FILE_IDS = {
    "2009_soil": (44531327, "2009_East_Sunflower_Soil-water.xlsx"),
    "2011_soil": (44531330, "2011_East_Sunflower_Soil-water.xlsx"),
    "2009_balance": (44532311, "2009_E_Sunflower_water_balance.xlsx"),
    "2011_balance": (44532314, "2011_E_Sunflower_water_balance.xlsx"),
}
LATITUDE, LONGITUDE = 35.186714, -102.094189
FIELD_CAPACITY_MM = 495.0


def download_bushland(directory: Path, weather_directory: Path) -> dict:
    directory.mkdir(parents=True, exist_ok=True)
    manifest = {"soil_doi": SOIL_DOI, "balance_doi": BALANCE_DOI,
                "retrieved_utc": datetime.now(timezone.utc).isoformat(), "files": {}}
    for key, (file_id, filename) in FILE_IDS.items():
        target = directory / filename
        url = f"https://ndownloader.figshare.com/files/{file_id}"
        if not target.exists():
            with urlopen(url, timeout=120) as response:
                body = response.read()
            if not body.startswith(b"PK"):
                raise ValueError(f"Unexpected workbook response: {url}")
            target.write_bytes(body)
        manifest["files"][key] = {"url": url, "path": str(target),
                                   "sha256": sha256(target), "bytes": target.stat().st_size}
    for year in (2009, 2011):
        weather = fetch_power(f"{year}0101", f"{year}1231", weather_directory,
                              latitude=LATITUDE, longitude=LONGITUDE)
        manifest["files"][f"{year}_power"] = {"url": json.loads(weather.with_suffix(".manifest.json").read_text())["source_url"],
                                                 "path": str(weather), "sha256": sha256(weather),
                                                 "bytes": weather.stat().st_size}
    (directory / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def _number(value: object) -> float | None:
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (ValueError, TypeError):
        return None


def _soil_rows(path: Path, year: int) -> dict[str, list[dict]]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    sheet = workbook[f"{year} E Sunflo. Profile WC"]
    expected = ("Date", "DAP", "DOY", "Water (mm) stored in top 1.5 m of soil in NE Lys")
    iterator = sheet.iter_rows(values_only=True)
    header = next(iterator)
    if tuple(header[:4]) != expected or "Water (mm) stored in top 1.5 m of soil in SE Lys" not in header:
        raise ValueError(f"Unexpected Bushland soil columns in {path.name}")
    index = {"NE": 3, "SE": header.index("Water (mm) stored in top 1.5 m of soil in SE Lys")}
    output: dict[str, list[dict]] = defaultdict(list)
    for row in iterator:
        if not isinstance(row[0], datetime) or _number(row[1]) is None:
            continue
        day = row[0].date()
        if row[1] < 0 or not date(year, 6, 1) <= day < date(year, 11, 1):
            continue
        for site, col in index.items():
            storage = _number(row[col])
            if storage is not None:
                output[site].append({"date": day, "deficit_mm": max(0.0, FIELD_CAPACITY_MM - storage),
                                     "storage_mm": storage})
    workbook.close()
    return output


def _balance_rows(path: Path, year: int) -> dict[str, dict[date, dict]]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    sheet = workbook[f"{year} E Sunflowe Daily WBal"]
    iterator = sheet.iter_rows(values_only=True)
    header = next(iterator)
    needed = [f"{site} {name}" for site in ("NE", "SE")
              for name in ("ET in mm", "precip in mm", "irrig. in mm")]
    if not set(needed).issubset(header):
        raise ValueError(f"Unexpected Bushland balance columns in {path.name}")
    indexes = {name: header.index(name) for name in needed}
    result: dict[str, dict[date, dict]] = {"NE": {}, "SE": {}}
    for row in iterator:
        if row[0] != year or not isinstance(row[1], int):
            continue
        day = date(year, 1, 1) + timedelta(days=row[1] - 1)
        for site in ("NE", "SE"):
            result[site][day] = {name: _number(row[indexes[f"{site} {name}"]])
                                 for name in ("ET in mm", "precip in mm", "irrig. in mm")}
    workbook.close()
    return result


def hargreaves_et_mm(day: date, t_max: float, t_min: float) -> float:
    """FAO-56 ETo equation 52 with extraterrestrial radiation from FAO-56."""
    if not all(math.isfinite(value) for value in (t_max, t_min)) or t_max < t_min:
        raise ValueError("Invalid temperatures")
    latitude = math.radians(LATITUDE)
    j = day.timetuple().tm_yday
    inverse_distance = 1 + 0.033 * math.cos(2 * math.pi * j / 365)
    solar_declination = 0.409 * math.sin(2 * math.pi * j / 365 - 1.39)
    sunset_angle = math.acos(max(-1.0, min(1.0, -math.tan(latitude) * math.tan(solar_declination))))
    ra_mj = (24 * 60 / math.pi) * 0.0820 * inverse_distance * (
        sunset_angle * math.sin(latitude) * math.sin(solar_declination)
        + math.cos(latitude) * math.cos(solar_declination) * math.sin(sunset_angle))
    ra_mm = 0.408 * ra_mj
    return max(0.0, 0.0023 * ((t_max + t_min) / 2 + 17.8)
               * math.sqrt(t_max - t_min) * ra_mm)


def _metrics(rows: list[dict]) -> dict:
    errors = [r["prediction_mm"] - r["measured_deficit_mm"] for r in rows]
    persistent = [r["persistence_mm"] - r["measured_deficit_mm"] for r in rows]
    return {"n_targets": len(rows), "mae_mm": mean(map(abs, errors)),
            "rmse_mm": math.sqrt(mean(e * e for e in errors)), "bias_mm": mean(errors),
            "persistence_mae_mm": mean(map(abs, persistent)),
            "mae_advantage_over_persistence_mm": mean(map(abs, persistent)) - mean(map(abs, errors)),
            "by_year_lysimeter": {f"{year}_{site}": {"n_targets": sum(r["year"] == year and r["lysimeter"] == site for r in rows),
                                                         "mae_mm": mean(abs(r["prediction_mm"] - r["measured_deficit_mm"])
                                                                        for r in rows if r["year"] == year and r["lysimeter"] == site)}
                                  for year, site in sorted({(r["year"], r["lysimeter"]) for r in rows})}}


def evaluate_bushland(directory: Path, weather_directory: Path, destination: Path) -> dict:
    measurements, water, weather = {}, {}, {}
    for year in (2009, 2011):
        measurements[year] = _soil_rows(directory / FILE_IDS[f"{year}_soil"][1], year)
        water[year] = _balance_rows(directory / FILE_IDS[f"{year}_balance"][1], year)
        weather[year] = {date.fromisoformat(row["date"]): row for row in read_power(
            weather_directory / f"power_{year}0101_{year}1231.json")}
    predictions, exclusions = [], []
    for year in (2009, 2011):
        for site in ("NE", "SE"):
            observed = sorted(measurements[year].get(site, []), key=lambda r: r["date"])
            if len(observed) < 2:
                exclusions.append({"year": year, "lysimeter": site, "reason": "fewer_than_two_observations"})
                continue
            if len({row["date"] for row in observed}) != len(observed):
                exclusions.append({"year": year, "lysimeter": site, "reason": "duplicate_observation_dates"})
                continue
            daily = {}
            invalid = None
            for i in range((observed[-1]["date"] - observed[0]["date"]).days + 1):
                day = observed[0]["date"] + timedelta(days=i)
                inputs, temperatures = water[year][site].get(day), weather[year].get(day)
                if inputs is None or temperatures is None:
                    invalid = f"missing_daily_record:{day}"; break
                if any(inputs[k] is None or inputs[k] < 0 for k in
                       ("ET in mm", "precip in mm", "irrig. in mm")):
                    invalid = f"invalid_daily_water:{day}"; break
                tmax, tmin = temperatures["T2M_MAX"], temperatures["T2M_MIN"]
                if tmax is None or tmin is None or tmax < tmin:
                    invalid = f"invalid_daily_temperature:{day}"; break
                daily[day] = {"measured_et_mm": inputs["ET in mm"],
                              "hargreaves_et_mm": hargreaves_et_mm(day, tmax, tmin),
                              "water_mm": inputs["precip in mm"] + inputs["irrig. in mm"]}
            if invalid:
                exclusions.append({"year": year, "lysimeter": site, "reason": invalid})
                continue
            targets = {row["date"]: row for row in observed}
            first, last = observed[0]["date"], observed[-1]["date"]
            for demand in ("hargreaves_et_mm", "measured_et_mm"):
                for schedule in ("every_measurement", "never"):
                    state = initialize_water_twin(first, targets[first]["deficit_mm"], SOIL_DOI)
                    day = first + timedelta(days=1)
                    while day <= last:
                        state = advance_water_twin(state, day, daily[day][demand], daily[day]["water_mm"])
                        if day in targets:
                            target = targets[day]["deficit_mm"]
                            predictions.append({"year": year, "lysimeter": site,
                                                "date": day.isoformat(), "demand": demand,
                                                "schedule": schedule, "measured_deficit_mm": target,
                                                "prediction_mm": state.predicted_deficit_mm,
                                                "persistence_mm": state.last_observed_deficit_mm,
                                                "observation_age_days": (day - state.last_observed_date).days})
                            if schedule == "every_measurement":
                                state = assimilate_water_twin(state, day, target, SOIL_DOI)
                        day += timedelta(days=1)
    if not predictions:
        raise ValueError(f"No eligible Bushland series: {exclusions}")
    summary = {f"{demand}:{schedule}": _metrics([r for r in predictions if r["demand"] == demand
                                                   and r["schedule"] == schedule])
               for demand in ("hargreaves_et_mm", "measured_et_mm")
               for schedule in ("every_measurement", "never")}
    report = {"status": "fixed_rule_independent_site_retrospective_transfer",
              "protocol": "docs/BUSHLAND_TRANSFER_PROTOCOL.md", "soil_doi": SOIL_DOI,
              "balance_doi": BALANCE_DOI, "source_series": 4,
              "eligible_series": 4 - len(exclusions), "excluded_series": exclusions,
              "primary": "hargreaves_et_mm:every_measurement", "summary": summary,
              "limitations": ["One farm, two seasons, two adjacent lysimeters; site generalization cannot be estimated.",
                              "NASA POWER temperature is gridded; crop coefficient 1.0 is uncalibrated.",
                              "Recorded future rain and irrigation make this retrospective reconstruction.",
                              "Measured ET is an optimistic, nonoperational diagnostic input.",
                              "No HMAOS action, yield, water saving or income effect is estimated."]}
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    with (destination / "predictions.jsonl").open("w") as stream:
        for row in predictions:
            stream.write(json.dumps(row, sort_keys=True) + "\n")
    return report
