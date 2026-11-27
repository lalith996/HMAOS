"""Acquire only weather or frozen 2023 members; no outcome parsing."""
import argparse
from remotezip import RemoteZip
from run_sat_flux import RAW, OUT, RESERVED, sha, write, verify

URL = "https://ndownloader.figshare.com/files/67822329"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("subset", choices=("weather", "reserved"))
    subset = p.parse_args().subset
    if subset == "reserved":
        verify()
        names = [f"geojson/{e}/{e}_{kind}.geojson" for e in RESERVED for kind in ("Plot", "SoilWaterContent")]
    else:
        names = ["geojson/Weather/AZMET_Maricopa_station.geojson"]
    with RemoteZip(URL) as z:
        for name in names:
            dest = RAW/name
            if not dest.exists():
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(z.read(name))
    write(OUT/f"{subset}_acquisition.json", {"url": URL,
          "source_doi": "10.15482/USDA.ADC/33213621.v1",
          "sha256": {name: sha(RAW/name) for name in names}})
    print(f"Acquired {len(names)} archive members without scoring outcomes")


if __name__ == "__main__":
    main()
