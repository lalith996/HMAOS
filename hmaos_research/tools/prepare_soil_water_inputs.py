"""Obtain only inputs required by the frozen soil-water experiment."""
import json
from pathlib import Path
from urllib.request import urlopen
from hmaos.sources import sha256

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT/'results/soil_water_repair/freeze_manifest.json').read_text())
files = {
    'data/raw/crop_repair/maize2011.xlsx':44334626,
    'data/raw/crop_repair/weather2011.xlsx':44334650,
    'data/raw/crop_repair/dictionary.xlsx':44334605,
    'data/raw/usda_maize/2012-2013_Maize_Compiled_database.xlsx':44526245,
    'data/raw/soil_water_repair/maize2009.xlsx':44334617,
    'data/raw/soil_water_repair/weather2009.xlsx':44334641,
    'data/raw/soil_water_repair/maize2010.xlsx':44334623,
    'data/raw/soil_water_repair/weather2010.xlsx':44334647,
}
for name, file_id in files.items():
    path = ROOT/name
    expected = manifest['hashes'][name]
    if not path.exists():
        with urlopen(f'https://ndownloader.figshare.com/files/{file_id}',timeout=50) as response:
            body = response.read()
        import hashlib
        if hashlib.sha256(body).hexdigest() != expected:
            raise ValueError(f'Pinned download mismatch: {name}')
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(body)
    if sha256(path) != expected:
        raise ValueError(f'Cached source mismatch: {name}')
print('All eight frozen public source files verified; no refitting.')
