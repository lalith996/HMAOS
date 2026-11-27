"""Verify saved scientific claims and provenance without calling an LLM."""
from pathlib import Path
import json,hashlib,math,zipfile
from xml.etree import ElementTree as ET
B=Path(__file__).resolve().parents[1];O=B/'output/cea_twin_20261026'
r=json.loads((O/'verified_results.json').read_text());checks=[]
def check(name,condition):
 checks.append({'check':name,'passed':bool(condition)})
for path,digest in r['sources'].items():
 check('Artifact hash '+path,hashlib.sha256((B/path).read_bytes()).hexdigest()==digest)
for source in r['source_resolution']:
 check('Run source '+source['run']+' '+source['source'],hashlib.sha256((B/source['resolved_as']).read_bytes()).hexdigest()==source['sha256'])
manifest=json.loads((O/'input_manifest.json').read_text())
for item in manifest['files']:
 check('Input hash '+item['file'],hashlib.sha256((B/item['file']).read_bytes()).hexdigest()==item['sha256'])
check('No raw Iowa targets acquired',not any(p.name.startswith(('Yield_','NitrateLoad_')) for p in (B/'data/raw/cea_twin_20261026/iowa').iterdir()))
check('Tests passed',r['tests']['passed'] and r['tests']['count']==115)
check('Water ledgers reconcile',all(x['ledger_reconciles'] for x in r['closed_loop']))
check('No budget exceedance',all(x['irrigation_mm']<=240 for x in r['closed_loop']))
check('Failure retained',next(x for x in r['closed_loop'] if x['arm']=='local_genai')['above_threshold_irrigations']==12)
check('Repair limit retained',next(x for x in r['closed_loop'] if x['arm']=='local_genai_guarded')['threshold_contract_disagreements']==6)
check('Seven figures',len(list((O/'figures').glob('*.png')))==7)
path=O/'HMAOS_Farm_and_Crop_Simulation_Report.docx'
with zipfile.ZipFile(path) as z:
 tree=ET.fromstring(z.read('word/document.xml'))
 ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
 text=' '.join(t.text or '' for t in tree.findall('.//w:t',ns))
 check('All closed-loop harvests in report',all(f"{x['storage_dry_matter_kg_ha']:.1f}" in text for x in r['closed_loop']))
 check('All engine harvests in report',all(f"{x['storage_dry_matter_kg_ha']:.1f}" in text for x in r['engine']))
 check('Four implemented algorithms',all(f'Algorithm {i}' in text for i in range(1,5)))
 check('All references present',all(f'[{i}]' in text for i in range(1,10)))
 check('No service citation tokens','turn267' not in text and '' not in text)
 check('Seven images embedded',len([n for n in z.namelist() if n.startswith('word/media/')])==7)
result={'status':'PASS' if all(x['passed'] for x in checks) else 'FAIL','checks':checks,'scope':'artifact consistency, not independent agronomic validation'}
(O/'stage_audit.json').write_text(json.dumps(result,indent=2));print(result['status'],len(checks),'checks')
if result['status']!='PASS':raise SystemExit(1)
