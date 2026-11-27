"""Retain source eligibility without selecting by outcome errors."""
import hashlib
import json
from pathlib import Path
from hmaos.site_eligibility import corncap_hydraulic_metadata
from hmaos.sources import sha256

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw/replacement_site'
OUT=ROOT/'results/replacement_site';OUT.mkdir(parents=True,exist_ok=True)
metadata=json.loads((RAW/'corncap_metadata.json').read_text())
pins={}
for entry in metadata['files']:
    path=RAW/entry['name']
    if hashlib.md5(path.read_bytes()).hexdigest()!=entry['supplied_md5']:
        raise ValueError('Public archive checksum mismatch')
    pins[str(path.relative_to(ROOT))]={'url':entry['download_url'],'md5':entry['supplied_md5'],'sha256':sha256(path)}
audit=corncap_hydraulic_metadata(RAW/'Sustainable_Corn_Research_Data_2011-2015_0.xlsx')
parameters=audit.pop('parameter_records')
audit['candidates']=[{'dataset':'Bulindi Uganda maize','doi':'10.17632/p5dwgpcx3c.2',
    'status':'file_access_unavailable_here','observed_http_status':403,
    'primary_eligibility':'unverified, not scientifically rejected','numeric_targets_read':False},
    {'dataset':'Sustainable Corn CAP','doi':'10.15482/USDA.ADC/1411953',
    'status':'public_metadata_and_hydraulic_inputs_acquired',
    'sensor_timing':'source documents local timestamps, daylight saving time aware',
    'sensor_depths_cm':[10,20,40,60,100],
    'sensor_calibration':'source warns probes lacked soil-specific calibration',
    'primary_eligibility':'no measured-parameter profile supports unchanged 160cm primary target',
    'numeric_targets_read':False}]
audit['further_requirements']=['declare any alternative depth/crop/observation operator before outcomes',
    'confirm irrigation regime and independent event/meteorology forcing for exact plots',
    'do not infer zero irrigation from missing operation rows',
    'account for tile drainage and capillary/lateral exchange',
    'site/property/plot identity and contemporaneous parameter availability must match']
audit['pins']=pins
for path in (RAW/'corncap_metadata.json',RAW/'corncap_decagon.html'):
    audit['pins'][str(path.relative_to(ROOT))]={'sha256':sha256(path)}
audit['code_hashes']={name:sha256(ROOT/name) for name in
    ('src/hmaos/site_eligibility.py','tools/audit_replacement_sites.py','docs/REPLACEMENT_SITE_RESERVATION.md')}
(OUT/'report.json').write_text(json.dumps(audit,indent=2,sort_keys=True)+'\n')
(OUT/'independent_hydraulic_inputs.json').write_text(json.dumps(parameters,indent=2,sort_keys=True)+'\n')
print(json.dumps({'sites_with_parameter_records':len(audit['sites']),
    'sites_with_160cm_support':sum(v['primary_depth_eligible'] for v in audit['sites'].values()),
    'sites_with_60cm_supported_plot_years':sum(bool(v['plot_years_supported_to_60cm']) for v in audit['sites'].values()),
    'numeric_sensor_vwc_targets_read':False},indent=2))
