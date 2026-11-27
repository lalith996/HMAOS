"""USDA-ARS sunflower source ingestion; target-derived model columns are excluded."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
import json
import math
from pathlib import Path
from urllib.request import urlopen

from .sources import sha256

SUNFLOWER_DOI = "10.15482/USDA.ADC/28586066.v2"
SUNFLOWER_CATALOG = "https://catalog.data.gov/dataset/usda-ars-colorado-sunflower-water-use-and-productivity-dataset"
SUNFLOWER_FILES = {
    "daily_balance": ("Daily Waterbalance.csv", "56273993"),
    "soil_water": ("Soil Water SWC.csv", "56273975"),
    "field_capacity": ("Soil Water FC.csv", "56273981"),
    "dictionary": ("Data Dictionary.csv", "56273996"),
    "weather": ("LIRF Weather 2008-2016 Daily.csv", "56274002"),
    "methodology": ("LIRF Sunflower Methodology.txt", "56273966"),
}


def download_sunflower(directory: Path) -> dict:
    directory.mkdir(parents=True, exist_ok=True)
    files = {}
    for role, (name, file_id) in SUNFLOWER_FILES.items():
        path = directory / name
        url = f"https://ndownloader.figshare.com/files/{file_id}"
        if not path.exists():
            with urlopen(url, timeout=120) as response:
                path.write_bytes(response.read())
        files[role] = {"source_url": url, "path": str(path), "bytes": path.stat().st_size,
                       "sha256": sha256(path)}
    manifest = {"doi": SUNFLOWER_DOI, "catalog": SUNFLOWER_CATALOG,
                "license": "US federal public domain label 1.0",
                "retrieved_utc": datetime.now(timezone.utc).isoformat(), "files": files}
    (directory / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def _number(value: str) -> float | None:
    try:
        parsed = float(value)
        return parsed if math.isfinite(parsed) else None
    except (ValueError, TypeError):
        return None


def sunflower_daily_rows(directory: Path) -> list[dict]:
    """Keep measured SWD, recorded water, ETr and cover; omit modeled SWD/Kcb/ETa."""
    path = directory / SUNFLOWER_FILES["daily_balance"][0]
    output = []
    with path.open(encoding="utf-8-sig", errors="replace", newline="") as stream:
        reader = csv.reader(stream)
        for _ in range(3):
            next(reader)
        headers = next(reader)
        required = {"Year", "Date", "Trmnt-code", "Modeled Canopy Cover", "Precip",
                    "Irrigation", "Measured SWD to 1350 mm depth", "Alfalfa Reference ETr"}
        if not required.issubset(headers):
            raise ValueError("Sunflower daily source columns changed")
        for cells in reader:
            values = dict(zip(headers, cells))
            if not values.get("Year", "").strip().isdigit():
                continue
            day = datetime.strptime(values["Date"], "%m/%d/%Y").date()
            cover = _number(values["Modeled Canopy Cover"])
            output.append({"year": int(values["Year"]), "date": day.isoformat(),
                           "treatment_code": int(values["Trmnt-code"]),
                           "measured_deficit_mm": _number(values["Measured SWD to 1350 mm depth"]),
                           "precip_gross_mm": _number(values["Precip"]),
                           "irrigation_gross_mm": _number(values["Irrigation"]),
                           "reference_et_mm": _number(values["Alfalfa Reference ETr"]),
                           "canopy_coefficient": None if cover is None else cover / 100.0,
                           "source_doi": SUNFLOWER_DOI})
    return output
