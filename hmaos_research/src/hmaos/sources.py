"""Source manifests and an auditable NASA POWER daily connector."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import urlopen

SOERE_DOI = "doi:10.18167/DVN1/CHZ81W"
SOERE_LICENSE = "CC BY-NC-SA 4.0"
SOERE_FILE_IDS = {
    "soil": (29456, "1_DATA_SOIL_SOERE-PRO_SENEGAL.xlsx"),
    "fertilization": (29460, "2_DATA_FERTILIZATION_SOERE-PRO_SENEGAL.xlsx"),
    "management": (29458, "3_DATA_MANAGEMENT_SOERE-PRO_SENEGAL.xlsx"),
    "carrot": (29461, "4_DATA_CROP_CARROT_SOERE-PRO_SENEGAL.xlsx"),
    "lettuce": (29462, "5_DATA_CROP_LETTUCE_SOERE-PRO_SENEGAL.xlsx"),
    "tomato": (29495, "6_DATA_CROP_TOMATO_SOERE-PRO_SENEGAL.xlsx"),
}
SITE_LATITUDE = 14.792778
SITE_LONGITUDE = -17.225
POWER_BASE = "https://power.larc.nasa.gov/api/temporal/daily/point"
POWER_PARAMETERS = ("T2M", "T2M_MAX", "T2M_MIN", "PRECTOTCORR")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def download_soere(directory: Path, overwrite: bool = False) -> dict:
    directory.mkdir(parents=True, exist_ok=True)
    files = []
    for label, (file_id, filename) in SOERE_FILE_IDS.items():
        destination = directory / filename
        url = f"https://dataverse.cirad.fr/api/access/datafile/{file_id}"
        if overwrite or not destination.exists():
            with urlopen(url, timeout=120) as response:
                payload = response.read()
            if not payload.startswith(b"PK"):
                raise ValueError(f"Unexpected workbook response for {url}")
            destination.write_bytes(payload)
        files.append({"role": label, "file": str(destination), "source_url": url,
                      "sha256": sha256(destination), "bytes": destination.stat().st_size})
    manifest = {"source_doi": SOERE_DOI, "license": SOERE_LICENSE,
                "retrieved_utc": datetime.now(timezone.utc).isoformat(), "files": files}
    (directory / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def power_url(start: str, end: str, latitude: float = SITE_LATITUDE,
              longitude: float = SITE_LONGITUDE) -> str:
    if len(start) != 8 or len(end) != 8 or not start.isdigit() or not end.isdigit() or start > end:
        raise ValueError("Dates must be ordered YYYYMMDD strings")
    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        raise ValueError("Invalid latitude or longitude")
    query = urlencode({"parameters": ",".join(POWER_PARAMETERS), "community": "AG",
                       "longitude": longitude, "latitude": latitude, "start": start,
                       "end": end, "format": "JSON", "time-standard": "LST"})
    return f"{POWER_BASE}?{query}"


def fetch_power(start: str, end: str, directory: Path, *, overwrite: bool = False,
                latitude: float = SITE_LATITUDE, longitude: float = SITE_LONGITUDE) -> Path:
    """Cache the unmodified response, with URL and digest in a sibling manifest."""
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f"power_{start}_{end}.json"
    expected_url = power_url(start, end, latitude, longitude)
    if target.exists() and not overwrite:
        manifest_file = target.with_suffix(".manifest.json")
        if not manifest_file.exists():
            raise ValueError("Cached POWER response is missing its manifest")
        manifest = json.loads(manifest_file.read_text())
        try:
            cached = parse_qs(urlsplit(manifest["source_url"]).query)
            requested = parse_qs(urlsplit(expected_url).query)
            matching_request = all(cached.get(name) == requested.get(name) for name in
                                   ("parameters", "community", "longitude", "latitude",
                                    "start", "end", "format"))
        except (KeyError, ValueError):
            matching_request = False
        if not matching_request or manifest.get("sha256") != sha256(target):
            raise ValueError("Cached POWER response does not match requested site or source digest")
    if overwrite or not target.exists():
        url = expected_url
        with urlopen(url, timeout=120) as response:
            body = response.read()
        data = json.loads(body)
        if "properties" not in data or "parameter" not in data["properties"]:
            raise ValueError(f"POWER did not return daily parameters: {str(data)[:300]}")
        target.write_bytes(body)
        manifest = {"source_url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                    "latitude": latitude, "longitude": longitude,
                    "sha256": sha256(target), "file": str(target),
                    "interpretation": "NASA POWER daily gridded estimates, not an on-farm sensor"}
        target.with_suffix(".manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return target


def read_power(path: Path) -> list[dict]:
    data = json.loads(path.read_text())
    parameters = data["properties"]["parameter"]
    days = sorted(set().union(*(value.keys() for value in parameters.values())))
    rows = []
    for day in days:
        row = {"date": f"{day[:4]}-{day[4:6]}-{day[6:]}"}
        for name in POWER_PARAMETERS:
            raw = parameters.get(name, {}).get(day)
            row[name] = None if raw is None or raw <= -900 else float(raw)
        rows.append(row)
    return rows
