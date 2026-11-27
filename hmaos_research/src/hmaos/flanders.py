"""Versioned observed Belgian inputs, with no interpolation of missing moisture."""
from __future__ import annotations

from collections import Counter, defaultdict
import csv
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
from statistics import mean, pstdev
from urllib.request import urlopen

from openpyxl import load_workbook
from openpyxl.utils.datetime import from_excel
from .sources import sha256

DOI = "10.48804/FQAAAM"
BASE = "https://rdr.kuleuven.be"
FILES = {267168: "ETo_212223.csv", 267174: "README.txt", 267175: "Summary_sensors.xlsx",
         267170: "irrigation_212223.csv", 267173: "precipitation_212223.csv",
         267171: "sensordata2021_2022_2023.xlsx", 267172: "soilsampmeas_212223.csv"}


def number(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def source_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    numeric = number(value)
    if numeric is not None:
        return from_excel(numeric).date()
    return date.fromisoformat(str(value))


def download(directory: Path):
    directory.mkdir(parents=True, exist_ok=True)
    metadata_path = directory / "dataset_metadata.json"
    if not metadata_path.exists():
        url = f"{BASE}/api/datasets/:persistentId/?persistentId=doi:{DOI}"
        with urlopen(url, timeout=45) as response:
            metadata_path.write_bytes(response.read())
    data = json.loads(metadata_path.read_text())["data"]["latestVersion"]
    if (data["versionNumber"], data["versionMinorNumber"]) != (1, 0):
        raise ValueError("Protocol fixes dataset version 1.0")
    descriptors = {f["dataFile"]["id"]: f["dataFile"] for f in data["files"]}
    manifest = {"doi": DOI, "version": "1.0", "license": "CC-BY-4.0",
                "retrieved_utc": datetime.now(timezone.utc).isoformat(), "files": {}}
    for ident, name in FILES.items():
        d = descriptors[ident]
        if d["filename"] != name:
            raise ValueError("Unexpected source file identity")
        path = directory / name
        url = f"{BASE}/api/access/datafile/{ident}"
        if not path.exists():
            with urlopen(url, timeout=45) as response:
                path.write_bytes(response.read())
        if hashlib.md5(path.read_bytes()).hexdigest() != d["checksum"]["value"]:
            raise ValueError(f"Source checksum mismatch: {name}")
        manifest["files"][name] = {"url": url, "sha256": sha256(path),
                                    "source_md5": d["checksum"]["value"], "bytes": path.stat().st_size}
    (directory / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def metadata(directory):
    workbook = load_workbook(directory / "Summary_sensors.xlsx", read_only=True, data_only=True)
    try:
        rows = workbook.active.values
        header = next(rows)
        result = []
        for cells in rows:
            row = dict(zip(header, cells))
            result.append({"year": int(row["year"]), "sensor": str(row["sensor"]),
                           "crop": row["crop"], "location": row["location"],
                           "planting": source_date(row["planting_date"]).isoformat(),
                           "soil_type": row["soil_type"], "irrigation_method": row["irr_method"]})
        return result
    finally:
        workbook.close()


def weather(directory):
    result = defaultdict(dict)
    for filename, variable in (("ETo_212223.csv", "eto"), ("precipitation_212223.csv", "rain"),
                               ("irrigation_212223.csv", "irrigation")):
        with (directory / filename).open() as stream:
            for row in csv.DictReader(stream):
                day = source_date(row["Date"]).isoformat()
                for sensor, value in row.items():
                    if sensor in {"year", "Date"}:
                        continue
                    key = (sensor, day)
                    if variable in result[key]:
                        raise ValueError("Duplicate weather date")
                    result[key][variable] = number(value)
    return result


def daily_sensors(directory):
    """Reject conflicting timestamps and sparse daily readings; retain QA counts."""
    workbook = load_workbook(directory / "sensordata2021_2022_2023.xlsx", read_only=True, data_only=True)
    timestamps, conflicted, audit = {}, set(), Counter()
    try:
        for sheet in workbook:
            iterator = sheet.values
            header = next(iterator)
            if tuple(header[:2]) != ("Datetime", "Sensor"):
                raise ValueError("Unexpected sensor schema")
            indexes = [header.index(f"vwc{i} (m3/m3)") for i in range(3)]
            for row in iterator:
                audit["raw_rows"] += 1
                if not isinstance(row[0], datetime):
                    audit["invalid_timestamp"] += 1
                    continue
                key = (str(row[1]), row[0])
                probes = tuple(number(row[i]) for i in indexes)
                values = [x for x in probes if x is not None and .01 <= x <= 1]
                audit["invalid_probe_values"] += 3 - len(values)
                if len(values) < 2:
                    audit["insufficient_probes"] += 1
                    continue
                value = mean(values)
                if key in timestamps:
                    if not math.isclose(timestamps[key], value, abs_tol=1e-12):
                        conflicted.add(key)
                    else:
                        audit["identical_duplicate_timestamp"] += 1
                timestamps[key] = value
    finally:
        workbook.close()
    audit["conflicting_duplicate_timestamps"] = len(conflicted)
    days = defaultdict(list)
    for (sensor, timestamp), value in timestamps.items():
        if (sensor, timestamp) not in conflicted:
            days[(sensor, timestamp.date().isoformat())].append(value)
    output = {}
    for key, values in days.items():
        audit["daily_groups"] += 1
        if len(values) >= 12:
            output[key] = {"vwc": mean(values), "timestamps": len(values), "within_day_sd": pstdev(values)}
        else:
            audit["sparse_day_groups"] += 1
    audit["valid_daily_groups"] = len(output)
    return output, dict(audit)


def partition(year, location):
    if location == "Herent":
        return "location_test"
    return {2021: "development", 2022: "calibration", 2023: "chronological_test"}[year]


def prepare(root: Path):
    raw = root / "data/raw/flanders"
    manifest = download(raw)
    info = metadata(raw)
    daily, audit = daily_sensors(raw)
    meteo = weather(raw)
    grouped = defaultdict(list)
    for row in info:
        grouped[(row["year"], row["sensor"])].append(row)
    series = []
    for (year, sensor), crops in sorted(grouped.items()):
        crops.sort(key=lambda x: x["planting"])
        dates = {}
        for i, crop in enumerate(crops):
            first = date.fromisoformat(crop["planting"])
            last = min(first + timedelta(days=179), date(year, 12, 31))
            if i + 1 < len(crops):
                last = min(last, date.fromisoformat(crops[i + 1]["planting"]) - timedelta(days=1))
            for offset in range((last - first).days + 1):
                day = (first + timedelta(days=offset)).isoformat()
                obs = daily.get((sensor, day), {})
                dates[day] = {"date": day, "crop": crop["crop"], "target_vwc": obs.get("vwc"),
                              "target_timestamps": obs.get("timestamps", 0),
                              **{name: meteo.get((sensor, day), {}).get(name) for name in ("eto", "rain", "irrigation")}}
        # Seven preceding days are context, never scored evaluation targets.
        earliest = min(dates)
        for offset in range(1, 8):
            day = (date.fromisoformat(earliest) - timedelta(days=offset)).isoformat()
            dates[day] = {"date": day, "crop": None, "target_vwc": daily.get((sensor, day), {}).get("vwc"),
                          "target_timestamps": daily.get((sensor, day), {}).get("timestamps", 0),
                          **{name: meteo.get((sensor, day), {}).get(name) for name in ("eto", "rain", "irrigation")}}
        series.append({"series_id": f"{sensor}:{year}", "sensor": sensor, "year": year,
                       "location": crops[0]["location"], "partition": partition(year, crops[0]["location"]),
                       "source_doi": DOI, "days": [dates[d] for d in sorted(dates)]})
    counts = Counter()
    for group in series:
        for day in group["days"]:
            if day["crop"]:
                counts[(group["partition"], "dates")] += 1
                counts[(group["partition"], "measured_targets")] += day["target_vwc"] is not None
    out = root / "data/processed/flanders"
    out.mkdir(parents=True, exist_ok=True)
    (out / "series.json").write_text(json.dumps(series, sort_keys=True) + "\n")
    report = {"source_doi": DOI, "source_hashes": {k: v["sha256"] for k, v in manifest["files"].items()},
              "sensor_qa": audit, "metadata_crop_rows": len(info), "module_year_series": len(series),
              "municipalities": sorted({s["location"] for s in series}),
              "partitions": {p: {"series": sum(s["partition"] == p for s in series),
                                  "dates": counts[p, "dates"], "measured_targets": counts[p, "measured_targets"]}
                             for p in ("development", "calibration", "chronological_test", "location_test")},
              "target": "published generic-calibration 15cm sensor-derived daily mean VWC; no interpolation",
              "limitations": ["Daily mean requires >=12 distinct timestamps and >=2 valid probes per timestamp.",
                              "Archive sampling times can be irregular; daily mean is not an unbiased time integral.",
                              "Ingestion times assumed next morning; coordinates and true field identities absent.",
                              "Publisher precipitation includes radar filling; date-specific fill flags unavailable.",
                              "No HMAOS intervention or root-zone/yield outcomes measured.",
                              "Manual 0-30cm measurements are not substituted for 15cm sensor targets."]}
    (out / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
