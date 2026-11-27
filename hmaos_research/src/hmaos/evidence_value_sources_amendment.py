"""Narrow GCEF annual-workbook boundary repair for the reserved evaluation.

Only rows whose DateTime year equals the workbook year enter that year's
daily series. Some annual workbooks include an adjacent-year boundary row.
No moisture values or decision rules are otherwise changed.
"""

from __future__ import annotations

from datetime import date, datetime
import io
from pathlib import Path
from zipfile import ZipFile

from .evidence_value_sources import GERMAN_PLOTS, _number, calendar_rows


def load_germany_daily(zip_path: Path) -> dict[str, list[dict]]:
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
                            continue  # Annual workbook has an adjacent-year boundary row.
                        if day in plots[plot]:
                            raise ValueError(f"Duplicate plot/day: {plot} {day}")
                        raw_value = line[moisture_index]
                        plots[plot][day] = _number(str(raw_value) if raw_value is not None else None, "percent")
            finally:
                book.close()
    return {plot: calendar_rows(values) for plot, values in plots.items()}
