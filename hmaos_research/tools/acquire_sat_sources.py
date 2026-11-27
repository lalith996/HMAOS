"""Retrieve the two CC BY 4.0 archives used in the frozen SAT replay."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/sat_reserved"
SOURCES = {
    "rothamsted_sensor_moisture.xlsx": {
        "url": "https://ndownloader.figshare.com/files/52794158",
        "doi": "10.6084/m9.figshare.28536032.v1",
        "sha256": "a9d88f35214366b16cfbf6aa29d0e0bbd3eabeb936a0cbdca36c6d8680d0ac39",
        "bytes": 2337248,
        "license": "CC BY 4.0",
    },
    "virginia_sm.zip": {
        "url": "https://ndownloader.figshare.com/files/44939737",
        "doi": "10.13031/25371214.v1",
        "sha256": "9078fbd00072b659cbd25dabb1d1bb17436879a84acb2c1ca542fee4ef1f5875",
        "bytes": 4562697,
        "license": "CC BY 4.0",
    },
}


def verify_file(path: Path, expected: dict) -> None:
    if path.stat().st_size != expected["bytes"]:
        raise ValueError(f"Unexpected file size: {path}")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != expected["sha256"]:
        raise ValueError(f"SHA-256 mismatch: {path}")


def acquire(verify_only: bool) -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name, source in SOURCES.items():
        path = RAW / name
        if not path.exists():
            if verify_only:
                raise FileNotFoundError(path)
            request = Request(source["url"], headers={"User-Agent": "HMAOS-public-data-reproduction/1.0"})
            with urlopen(request, timeout=60) as response:
                data = response.read()
            temporary = RAW / f".{name}.download"
            temporary.write_bytes(data)
            try:
                verify_file(temporary, source)
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)
        verify_file(path, source)
        print(f"Verified {name}: {source['sha256']}")
    manifest = {"source": "public Figshare file records", "files": SOURCES}
    (RAW / "source_manifest.json").write_text(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-only", action="store_true")
    acquire(parser.parse_args().verify_only)
