"""Acquire input/metadata only; never fetch reserved yield or nitrate outcomes."""
from pathlib import Path
import requests,json,hashlib
B=Path(__file__).resolve().parents[1];O=B/'output/cea_twin_20261026';D=B/'data/raw/cea_twin_20261026';D.mkdir(parents=True,exist_ok=True)
commit=json.loads((O/'source_metadata/notebooks.json').read_text())['sha']
items=[('iowa/Field_Operations.xlsx','https://ndownloader.figshare.com/files/62313466','management input'),('iowa/Metadata_Yield.csv','https://ndownloader.figshare.com/files/62313808','metadata only'),('iowa/Metadata_Nitrate.csv','https://ndownloader.figshare.com/files/62015176','metadata only')]
for p in ['data/wofost81/input/crop/crops.yaml','data/wofost81/input/crop/potato.yaml','data/wofost81/input/agro/example_agro.yaml','data/wofost81/input/weather/example_weather.xlsx','data/wofost81/vangenuchten.py']:
 items.append(('pcse_example/'+p.split('wofost81/')[1],f'https://raw.githubusercontent.com/ajwdewit/pcse_notebooks/{commit}/{p}','upstream demonstration input; not field validation'))
manifest=[]
for name,url,role in items:
 p=D/name;p.parent.mkdir(parents=True,exist_ok=True)
 if not p.exists():
  response=requests.get(url,timeout=45);response.raise_for_status();p.write_bytes(response.content)
 manifest.append({'file':str(p.relative_to(B)),'url':url,'role':role,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
 print(name,p.stat().st_size,flush=True)
(O/'input_manifest.json').write_text(json.dumps({'notebook_commit':commit,'files':manifest,'outcome_files_acquired':False},indent=2))
