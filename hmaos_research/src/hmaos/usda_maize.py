"""USDA-ARS controlled maize irrigation trial source and measured intervals."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
from urllib.request import urlopen

from .sources import sha256

USDA_DOI = "10.15482/USDA.ADC/1439968"
USDA_CATALOG = "https://catalog.data.gov/dataset/usda-ars-colorado-maize-water-productivity-dataset-2012-2013"
USDA_FILES = {
    "maize_workbook": ("https://ndownloader.figshare.com/files/44526245", "2012-2013_Maize_Compiled_database.xlsx"),
    "description": ("https://ndownloader.figshare.com/files/44526242", "Data_Description.xlsx"),
    "dictionary": ("https://ndownloader.figshare.com/files/44526248", "Data_Dictionary_Water_Prod_2012.csv"),
}


def download_usda(directory: Path) -> dict:
    directory.mkdir(parents=True, exist_ok=True)
    files = {}
    for role, (url, name) in USDA_FILES.items():
        path = directory / name
        if not path.exists():
            with urlopen(url, timeout=120) as response:
                path.write_bytes(response.read())
        files[role] = {"source_url": url, "path": str(path), "bytes": path.stat().st_size,
                       "sha256": sha256(path)}
    manifest = {"doi": USDA_DOI, "catalog": USDA_CATALOG,
                "license": "US federal public domain label 1.0",
                "retrieved_utc": datetime.now(timezone.utc).isoformat(), "files": files}
    (directory / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def _numeric(value):
    if value is None:
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def daily_water_rows(directory: Path) -> list[dict]:
    try:
        import openpyxl
    except ImportError as exc:
        raise RuntimeError("Install openpyxl via `pip install -e .`") from exc
    path = directory / USDA_FILES["maize_workbook"][1]
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        iterator = workbook["Water Balance ET"].values
        next(iterator)
        headers = list(next(iterator))
        output = []
        for cells in iterator:
            row = dict(zip(headers, cells))
            if not isinstance(row.get("Year"), int) or not isinstance(row.get("Date"), datetime):
                continue
            output.append({"year": int(row["Year"]), "date": row["Date"].date().isoformat(),
                           "treatment_code": int(row["Trt_code"]),
                           "measured_deficit_mm": _numeric(row["SWD_105"]),
                           "source_predicted_deficit_mm": _numeric(row["SWD_Pred_105"]),
                           "precip_gross_mm": _numeric(row["precip_gross (mm)"]),
                           "irrigation_gross_mm": _numeric(row["irr_gross (mm)"]),
                           "reference_et_mm": _numeric(row["ETr (mm)"]),
                           "canopy_coefficient": _numeric(row["Kcb_cc"]),
                           "source_doi": USDA_DOI,
                           "measurement_level": "treatment-level daily inputs; intermittent deficit from measured soil water"})
        return output
    finally:
        workbook.close()


def measured_intervals(directory: Path) -> list[dict]:
    """Pair consecutive measured deficits; inputs include days after start through end."""
    groups = {}
    for row in daily_water_rows(directory):
        groups.setdefault((row["year"], row["treatment_code"]), []).append(row)
    intervals = []
    for (year, treatment), days in sorted(groups.items()):
        days.sort(key=lambda row: row["date"])
        measured = [i for i, row in enumerate(days) if row["measured_deficit_mm"] is not None]
        for start, end in zip(measured, measured[1:]):
            span = days[start + 1:end + 1]
            if not span or any(row[name] is None for row in span for name in
                               ("precip_gross_mm", "irrigation_gross_mm", "reference_et_mm", "canopy_coefficient")):
                continue
            intervals.append({"year": year, "treatment_code": treatment,
                              "start_date": days[start]["date"], "end_date": days[end]["date"],
                              "days": len(span), "start_measured_deficit_mm": days[start]["measured_deficit_mm"],
                              "end_measured_deficit_mm": days[end]["measured_deficit_mm"],
                              "reference_crop_demand_mm": sum(row["reference_et_mm"] * row["canopy_coefficient"] for row in span),
                              "gross_water_mm": sum(row["precip_gross_mm"] + row["irrigation_gross_mm"] for row in span),
                              "source_doi": USDA_DOI})
    return intervals
