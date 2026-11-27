"""Source adapters for the reserved external point-moisture experiment."""

from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta
import csv
import io
from pathlib import Path
from zipfile import ZipFile


def _number(raw: str | None, unit: str) -> float | None:
    if raw is None or raw.strip().lower() in ("", "nan", "na", "null", "e36", "e6"):
        return None
    try:
        value = float(raw)
    except ValueError:
        return None
    if unit == "percent":
        return value / 100 if 0 <= value <= 100 else None
    if unit == "fraction":
        return value if 0 <= value <= 1 else None
    raise ValueError("Unit must be documented percent or fraction")


def calendar_rows(values: dict[str, float | None], extras: dict[str, dict] | None = None) -> list[dict]:
    """Retain missing calendar dates; never interpolate their targets."""
    if not values:
        return []
    first, last = min(values), max(values)
    current = date.fromisoformat(first)
    end = date.fromisoformat(last)
    rows = []
    while current <= end:
        key = current.isoformat()
        rows.append({"date": key, "value": values.get(key), **(extras or {}).get(key, {})})
        current += timedelta(days=1)
    return rows


def load_karnataka_daily(folder: Path) -> list[dict]:
    """Daily 15 cm fraction from at least 48 distinct valid quarter-hour values."""
    readings: dict[str, dict[str, float]] = defaultdict(dict)
    for year in range(2022, 2026):
        path = folder / f"{year}_V1.csv"
        with path.open(newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            if not {"timestamp", "SM_15cm"}.issubset(reader.fieldnames or []):
                raise ValueError(f"Missing Karnataka schema: {path}")
            for row in reader:
                stamp = datetime.fromisoformat(row["timestamp"].strip())
                if stamp.year != year:
                    raise ValueError(f"Year mismatch: {path}")
                value = _number(row["SM_15cm"], "percent")
                if value is None:
                    continue
                day, instant = stamp.date().isoformat(), stamp.isoformat()
                old = readings[day].get(instant)
                if old is not None and old != value:
                    raise ValueError(f"Conflicting duplicate {instant}")
                readings[day][instant] = value
    values = {day: sum(items.values()) / len(items) if len(items) >= 48 else None
              for day, items in readings.items()}
    if not values:
        raise ValueError("No Karnataka readings")
    return calendar_rows(values)


GERMAN_PLOTS = ("01_5", "03_3", "05_2", "08_1", "10_4")


def load_germany_daily(zip_path: Path) -> dict[str, list[dict]]:
    """Read all five plots' published daily 0–15 cm layer moisture values."""
    from openpyxl import load_workbook

    plots: dict[str, dict[str, float | None]] = {plot: {} for plot in GERMAN_PLOTS}
    with ZipFile(zip_path) as archive:
        for year in range(2020, 2025):
            member = f"SoilMoisture/dailyData/{year}SoilMoisture.xlsx"
            book = load_workbook(io.BytesIO(archive.read(member)), read_only=True, data_only=True)
            try:
                if not set(GERMAN_PLOTS).issubset(book.sheetnames):
                    raise ValueError(f"Missing documented plot sheet: {member}")
                for plot in GERMAN_PLOTS:
                    lines = book[plot].iter_rows(values_only=True)
                    header = next(lines)
                    if "DateTime" not in header or "Moisture - T1" not in header:
                        raise ValueError(f"Missing documented layer support: {member}/{plot}")
                    date_index, moisture_index = header.index("DateTime"), header.index("Moisture - T1")
                    for line in lines:
                        raw_date = line[date_index]
                        if raw_date is None:
                            continue
                        instant = raw_date if isinstance(raw_date, (date, datetime)) else datetime.fromisoformat(str(raw_date).strip())
                        day = instant.date().isoformat() if isinstance(instant, datetime) else instant.isoformat()
                        if day[:4] != str(year):
                            raise ValueError(f"Year mismatch: {member}/{plot}/{day}")
                        if day in plots[plot]:
                            raise ValueError(f"Duplicate plot/day: {plot} {day}")
                        raw_value = line[moisture_index]
                        plots[plot][day] = _number(str(raw_value) if raw_value is not None else None, "percent")
            finally:
                book.close()
    return {plot: calendar_rows(values) for plot, values in plots.items()}


def load_taiwan_daily(zip_path: Path, mapping: dict) -> dict[str, list[dict]]:
    """Read documented daily plot summaries; reject silent unit or depth guesses."""
    required = {"member", "date_column", "plot_column", "value_column", "unit", "depth_cm"}
    if not required.issubset(mapping):
        raise ValueError(f"Taiwan mapping needs {sorted(required)}")
    if mapping["unit"] not in ("percent", "fraction"):
        raise ValueError("Taiwan unit is not documented")
    if mapping["depth_cm"] is None or not 0 < float(mapping["depth_cm"]) <= 100:
        raise ValueError("Taiwan sensor depth not established")
    with ZipFile(zip_path) as archive:
        with archive.open(mapping["member"]) as raw:
            reader = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline=""))
            fields = {mapping[k] for k in ("date_column", "plot_column", "value_column")}
            if not fields.issubset(reader.fieldnames or []):
                raise ValueError("Taiwan columns do not match documented mapping")
            plots: dict[str, dict[str, float | None]] = defaultdict(dict)
            extras: dict[str, dict[str, dict]] = defaultdict(dict)
            for row in reader:
                plot = row[mapping["plot_column"]].strip()
                if not plot:
                    raise ValueError("Missing plot identifier")
                day = date.fromisoformat(row[mapping["date_column"]].strip()).isoformat()
                value = _number(row[mapping["value_column"]], mapping["unit"])
                if day in plots[plot]:
                    raise ValueError(f"Duplicate plot/day: {plot} {day}")
                plots[plot][day] = value
                if mapping.get("season_column"):
                    extras[plot][day] = {"season": row[mapping["season_column"]].strip()}
    return {plot: calendar_rows(values, extras[plot]) for plot, values in sorted(plots.items())}
