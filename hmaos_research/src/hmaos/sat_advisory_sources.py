"""Reserved agricultural sensor adapters; no interpolation or outcome imputation."""

from __future__ import annotations

from collections import defaultdict
import csv
from datetime import date, datetime, timedelta
import io
from math import isfinite
from pathlib import Path
from zipfile import ZipFile


def _value(raw) -> float | None:
    try:
        value = float(raw)
    except (TypeError, ValueError):
        return None
    # Both archives describe volumetric moisture, but the Rothamsted workbook
    # omits units and Virginia's supplement does not map SM_1 to a depth.
    # Keep raw source units and use a within-series quantile as the proxy label.
    return value if isfinite(value) and 0 <= value <= 100 else None


def _calendar(values: dict[str, float | None]) -> list[dict]:
    if not values:
        return []
    current, end = date.fromisoformat(min(values)), date.fromisoformat(max(values))
    rows = []
    while current <= end:
        key = current.isoformat()
        rows.append({"date": key, "value": values.get(key)})
        current += timedelta(days=1)
    return rows


def load_rothamsted(path: Path) -> dict[str, list[dict]]:
    """Wheat/arable 15-cm channel, ≥48 distinct valid quarter-hour samples/day."""
    from openpyxl import load_workbook

    book = load_workbook(path, read_only=True, data_only=True)
    try:
        if " Arable Summary" not in book.sheetnames:
            raise ValueError("Rothamsted arable sheet absent")
        lines = book[" Arable Summary"].iter_rows(values_only=True)
        next(lines)  # descriptive header
        header = next(lines)
        if "Mean (15cm)" not in header:
            raise ValueError("Rothamsted 15-cm column absent")
        moisture_col = header.index("Mean (15cm)")
        samples: dict[str, dict[str, float]] = defaultdict(dict)
        observed_days: set[str] = set()
        for line in lines:
            stamp = line[0]
            if not isinstance(stamp, datetime):
                continue
            day, instant = stamp.date().isoformat(), stamp.isoformat()
            observed_days.add(day)
            value = _value(line[moisture_col])
            if value is None:
                continue
            previous = samples[day].get(instant)
            if previous is not None and previous != value:
                raise ValueError(f"Conflicting Rothamsted timestamp {instant}")
            samples[day][instant] = value
        values = {day: sum(samples[day].values()) / len(samples[day])
                  if len(samples[day]) >= 48 else None for day in observed_days}
        return {"Rothamsted:wheat:15cm": _calendar(values)}
    finally:
        book.close()


VIRGINIA_TREATMENTS = (
    "Corn_Full_irr", "Corn_No_irr", "Corn_Precision",
    "Cotton_Full_irr", "Cotton_No_irr", "Cotton_Precision",
)


def load_virginia(path: Path) -> dict[str, list[dict]]:
    """All six 2021 crop/treatment SM_1 channels, ≥12 hourly values/day."""
    series = {}
    with ZipFile(path) as archive:
        names = archive.namelist()
        for treatment in VIRGINIA_TREATMENTS:
            matches = [name for name in names if name.startswith("SM_Data/2021/") and name.endswith(f"_{treatment}.csv")]
            if len(matches) != 1:
                raise ValueError(f"Virginia treatment file missing or ambiguous: {treatment}")
            samples: dict[str, dict[str, float]] = defaultdict(dict)
            observed_days: set[str] = set()
            with archive.open(matches[0]) as raw:
                reader = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline=""))
                if not {"date", "SM_1"}.issubset(reader.fieldnames or []):
                    raise ValueError(f"Virginia date/SM_1 schema absent: {matches[0]}")
                for row in reader:
                    raw_stamp = row["date"]
                    if not raw_stamp:
                        continue
                    try:
                        stamp = datetime.fromisoformat(raw_stamp.strip())
                    except ValueError:
                        continue
                    day, instant = stamp.date().isoformat(), stamp.isoformat()
                    observed_days.add(day)
                    value = _value(row["SM_1"])
                    if value is None:
                        continue
                    previous = samples[day].get(instant)
                    if previous is not None and previous != value:
                        raise ValueError(f"Conflicting Virginia timestamp {instant}")
                    samples[day][instant] = value
            values = {day: sum(samples[day].values()) / len(samples[day])
                      if len(samples[day]) >= 12 else None for day in observed_days}
            series[f"Virginia:{treatment}:SM_1"] = _calendar(values)
    return series
