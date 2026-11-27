"""Replay pinned public inputs; do not interpret any measured outcome sheet."""
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/replacement_site'
pins=json.loads((OUT/'report.json').read_text())['pins']
for name,pin in pins.items():
    path=ROOT/name
    if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest()==pin['sha256']:
        continue
    if 'url' in pin:
        request=urllib.request.Request(pin['url'],headers={'User-Agent':'HMAOS-source-replay'})
        with urllib.request.urlopen(request,timeout=45) as response:body=response.read()
    else:
        body=(OUT/'source_metadata'/path.name).read_bytes()
    if hashlib.sha256(body).hexdigest()!=pin['sha256']:
        raise ValueError('Source bytes differ from acquisition pin: '+name)
    if 'md5' in pin and hashlib.md5(body).hexdigest()!=pin['md5']:
        raise ValueError('Publisher checksum mismatch: '+name)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(body)
print('Verified pinned hydraulic inputs and source metadata; outcome targets uninspected.')
