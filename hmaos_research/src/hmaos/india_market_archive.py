"""Version-pinned audit of a third-party Kaggle Agmarknet-derived archive."""

from __future__ import annotations

from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile


DATASET_REF = "arjunyadav99/indian-agricultural-mandi-prices-20232025"
VERSION = 1
METADATA_URL = f"https://www.kaggle.com/api/v1/datasets/view/{DATASET_REF}"
DOWNLOAD_URL = f"https://www.kaggle.com/api/v1/datasets/download/{DATASET_REF}?datasetVersionNumber={VERSION}"
CSV_NAME = "Agriculture_price_dataset.csv"
REQUIRED = ("STATE", "District Name", "Market Name", "Commodity", "Variety",
            "Grade", "Min_Price", "Max_Price", "Modal_Price", "Price Date")


def download_archive(directory: Path) -> dict:
    """Cache the published version and public metadata without changing any rows."""
    directory.mkdir(parents=True, exist_ok=True)
    archive = directory / f"indian-agricultural-mandi-prices-20232025-v{VERSION}.zip"
    metadata_file = directory / "kaggle_metadata.json"
    headers = {"User-Agent": "Mozilla/5.0", "Accept": "application/json, application/zip"}
    if not metadata_file.exists():
        with urlopen(Request(METADATA_URL, headers=headers), timeout=30) as response:
            metadata_file.write_bytes(response.read())
    metadata = json.loads(metadata_file.read_text())
    available_versions = {item.get("versionNumber") for item in metadata.get("versions", [])}
    if metadata.get("ref") != DATASET_REF or VERSION not in available_versions:
        raise ValueError("Kaggle dataset identity or version changed")
    if not archive.exists():
        with urlopen(Request(DOWNLOAD_URL, headers=headers), timeout=120) as response, archive.open("wb") as stream:
            for block in iter(lambda: response.read(1024 * 1024), b""):
                stream.write(block)
    with ZipFile(archive) as package:
        if CSV_NAME not in package.namelist():
            raise ValueError("Expected market CSV missing from Kaggle archive")
        csv_size = package.getinfo(CSV_NAME).file_size
    manifest = {"dataset_page": f"https://www.kaggle.com/datasets/{DATASET_REF}",
                "metadata_url": METADATA_URL, "download_url": DOWNLOAD_URL,
                "version": VERSION, "license_as_listed": metadata.get("licenseName"),
                "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                "archive_file": str(archive), "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                "csv_name": CSV_NAME, "csv_bytes": csv_size,
                "provenance_limit": "Uploader says Agmarknet-derived and modified; original row-level extraction is unverified"}
    (directory / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def audit_archive(directory: Path, destination: Path) -> dict:
    archive = directory / f"indian-agricultural-mandi-prices-20232025-v{VERSION}.zip"
    manifest = json.loads((directory / "manifest.json").read_text())
    if hashlib.sha256(archive.read_bytes()).hexdigest() != manifest["archive_sha256"]:
        raise ValueError("Kaggle archive hash mismatch")
    crops = Counter()
    state_labels = set()
    minimum_date = "9999-99-99"
    maximum_date = "0000-00-00"
    pune_tomato_dates = set()
    pune_tomato_markets = Counter()
    count = invalid_date = invalid_price = missing = pune_tomato = 0
    with ZipFile(archive) as package, package.open(CSV_NAME) as raw:
        reader = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline=""))
        if tuple(reader.fieldnames or ()) != REQUIRED:
            raise ValueError("Market archive schema changed")
        for row in reader:
            count += 1
            crops[row["Commodity"]] += 1
            state_labels.add(row["STATE"])
            if any(not row[column].strip() for column in REQUIRED):
                missing += 1
            try:
                day = datetime.strptime(row["Price Date"].strip(), "%m/%d/%Y").date().isoformat()
                minimum_date = min(minimum_date, day)
                maximum_date = max(maximum_date, day)
            except ValueError:
                invalid_date += 1
                day = None
            try:
                low, high, modal = (float(row[column]) for column in
                                    ("Min_Price", "Max_Price", "Modal_Price"))
                if not all(math.isfinite(value) for value in (low, modal, high)) or not 0 <= low <= modal <= high:
                    invalid_price += 1
            except ValueError:
                invalid_price += 1
            if (row["STATE"].strip().casefold() == "maharashtra" and
                    row["District Name"].strip().casefold() == "pune" and
                    row["Commodity"].strip().casefold() == "tomato"):
                pune_tomato += 1
                if day is not None:
                    pune_tomato_dates.add(day)
                pune_tomato_markets[row["Market Name"]] += 1
    report = {"status": "third_party_historical_market_archive_audit",
              "source_archive_sha256": manifest["archive_sha256"],
              "dataset_page": manifest["dataset_page"], "version": VERSION,
              "license_as_listed": manifest["license_as_listed"],
              "rows": count, "state_field_distinct_labels": len(state_labels),
              "commodity_rows": dict(crops), "first_price_date": minimum_date,
              "last_price_date": maximum_date, "rows_with_missing_fields": missing,
              "rows_with_invalid_date": invalid_date,
              "rows_with_invalid_price_order_or_value": invalid_price,
              "pune_tomato_rows": pune_tomato,
              "pune_tomato_distinct_dates": len(pune_tomato_dates),
              "pune_tomato_market_rows": dict(pune_tomato_markets),
              "interpretation": "Historical secondary market data; no live feed, farm sales, orders, HMAOS interventions, or verified original row-level provenance"}
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
