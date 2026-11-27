"""Recover the pinned public inputs before checking tracked study freezes."""
import hashlib
import json
from pathlib import Path

from hmaos.repair_sources import acquire as acquire_sensor
from hmaos.usda_maize import download_usda
from hmaos.sources import sha256
from run_crop_repair import acquire as acquire_crop

ROOT=Path(__file__).resolve().parents[1]
MD5={'dictionary':'af94e18375a04547ac0513c327e872fe','maize2011':'74eb81765fbcf64d37ad9dbd903035c6',
     'weather2011':'70a9b8674a857d4c6f75782520e5f90a'}
for name in ('tomato','calibration'):acquire_sensor(ROOT,name)
for name,expected in MD5.items():
    path=acquire_crop(name)
    if hashlib.md5(path.read_bytes()).hexdigest()!=expected:raise ValueError('Official crop source MD5 differs')
development=ROOT/'data/raw/usda_maize/2012-2013_Maize_Compiled_database.xlsx'
if not development.exists():download_usda(development.parent)
for study in ('adaptive_repair','crop_repair'):
    manifest=json.loads((ROOT/f'results/{study}/freeze_manifest.json').read_text())
    for relative,expected in manifest['hashes'].items():
        if relative.startswith('data/') and sha256(ROOT/relative)!=expected:raise ValueError('Pinned raw source differs')
print('Pinned public observed inputs verified; frozen models preserved.')
