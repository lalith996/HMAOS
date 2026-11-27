"""Download only named GeoJSON members of the public USDA Maricopa ZIP.

Requires optional ``pip install -e '.[cotton]'``. The upstream archive remains
at its DOI; this script records checksums for each extracted member.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from remotezip import RemoteZip

URL = "https://ndownloader.figshare.com/files/67822329"
ROOT = Path(__file__).resolve().parents[1] / "data/raw/sat_next_candidate/maricopa"
DEVELOPMENT = ("2014_F013B4_CO_ISOS", "2016_F013B4_CO_ITR", "2019_F013B4_CO_PIT",
               "2021_F013B4_CO_ISSWC", "2022_F013B4_CO_IRATE")
RESERVED = ("2009_F033_CO_RSIS", "2002_F105_CO_FISE", "2003_F105_CO_FISE")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("subset", choices=("development", "reserved"))
    args = parser.parse_args()
    chosen = DEVELOPMENT if args.subset == "development" else RESERVED
    checksums = {}
    with RemoteZip(URL) as archive:
        for experiment in chosen:
            for kind in ("Plot", "SoilWaterContent"):
                name = f"geojson/{experiment}/{experiment}_{kind}.geojson"
                dest = ROOT / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                if not dest.exists():
                    dest.write_bytes(archive.read(name))
                checksums[name] = digest(dest.read_bytes())
    out = ROOT / f"{args.subset}_checksums.json"
    out.write_text(json.dumps({"doi": "10.15482/USDA.ADC/33213621.v1", "archive": URL,
                               "members_sha256": checksums}, indent=2) + "\n")
    print(f"Verified {len(checksums)} archive members; manifest: {out}")


if __name__ == "__main__":
    main()
