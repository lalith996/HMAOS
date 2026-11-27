"""Download reserved archives opaquely and record repository checksums.

This stage never opens numerical outcome CSVs. It prints ZIP member names and
the data dictionary location so that schema support can be checked before the
external scoring freeze.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import urllib.request
import time


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/evidence_value_external"
ZENODO = "https://zenodo.org/api/records/22115379"
GERMANY = "https://zenodo.org/api/records/19134016"
USER_AGENT = "HMAOS-research/1.0 (academic reproducibility)"
KARNATAKA_PINS = {
    "2022_V1.csv": (2417847, "5a46359610c0a6fc1d9e7b4648fb5387"),
    "2023_V1.csv": (2483393, "77fe0a065ac9ccaa1396b2c3161d2c11"),
    "2024_V1.csv": (2579928, "17255bc61ddbb39c8fe6e71f9797957c"),
    "2025_V1.csv": (1286261, "fa64a4dd45afd63efdcb35dc520f5d05"),
    "README.md": (11555, "f1aa31363428ce4d329ff245a08cd847"),
}
GERMANY_PINS = {"SoilMoisture.zip": (526704, "9735e85454c4dc403537b9e67dffd77d")}


def get_json(url: str) -> dict:
    for attempt in range(5):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
            with urllib.request.urlopen(request, timeout=45) as reply:
                return json.load(reply)
        except Exception:
            if attempt == 4:
                raise
            time.sleep(1 + attempt)
    raise RuntimeError("Unreachable")


def download(url: str, target: Path, checksum: str, algorithm: str, expected_size: int) -> dict:
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_suffix(target.suffix + ".part")
    if target.exists() and target.stat().st_size != expected_size:
        target.replace(temp)
    for _ in range(8):
        if target.exists() and target.stat().st_size == expected_size:
            break
        offset = temp.stat().st_size if temp.exists() else 0
        if offset > expected_size:
            temp.unlink()
            offset = 0
        headers = {"User-Agent": USER_AGENT}
        if offset:
            headers["Range"] = f"bytes={offset}-"
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=90) as reply:
                if offset and reply.status != 206:
                    raise ValueError("Source ignored resume range")
                with temp.open("ab" if offset else "wb") as file:
                    while chunk := reply.read(1024 * 1024):
                        file.write(chunk)
        except Exception:
            time.sleep(2)
            continue
        if temp.stat().st_size == expected_size:
            temp.replace(target)
            break
    if not target.exists() or target.stat().st_size != expected_size:
        raise ValueError(f"Incomplete repository download: {target}")
    actual = hashlib.new(algorithm, target.read_bytes()).hexdigest()
    if actual != checksum:
        raise ValueError(f"Repository checksum mismatch: {target}")
    return {"name": target.name, "bytes": target.stat().st_size, algorithm: actual,
            "sha256": hashlib.sha256(target.read_bytes()).hexdigest(), "url": url}


def main() -> None:
    zfiles = []
    for name, (size, checksum) in KARNATAKA_PINS.items():
        zfiles.append(download(f"{ZENODO}/files/{name}/content", RAW / "karnataka" / name, checksum, "md5", size))
    gfiles = []
    for name, (size, checksum) in GERMANY_PINS.items():
        gfiles.append(download(f"{GERMANY}/files/{name}/content", RAW / "germany" / name, checksum, "md5", size))
    metadata = {
        "stage": "opaque acquisition and metadata only; numeric outcomes uninspected",
        "zenodo_record": ZENODO, "zenodo_doi": "10.5281/zenodo.22115379", "zenodo_files": zfiles,
        "germany_record": GERMANY, "germany_doi": "10.5281/zenodo.19134016",
        "germany_files": gfiles,
        "superseded_candidate": {
            "doi": "10.5061/dryad.0k6djhbgw",
            "reason": "Dryad API and direct file downloads returned 401/403 before numeric outcomes were read",
            "outcomes_inspected": False,
        },
        "superseded_large_germany_candidate": {
            "doi": "10.5281/zenodo.17054266",
            "reason": "Large high-frequency transfer repeatedly incomplete; no numeric outcomes read",
            "outcomes_inspected": False,
        },
    }
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / "source_metadata.json").write_text(json.dumps(metadata, indent=2))
    print(json.dumps({"karnataka_files": [v["name"] for v in zfiles],
                      "germany_files": [v["name"] for v in gfiles]}, indent=2))


if __name__ == "__main__":
    main()
