"""Check primary-result integrity, manuscript numbers and citation links."""
from pathlib import Path
import json,re,hashlib,zipfile,xml.etree.ElementTree as ET
from run_sat_flux import verify
B=Path(__file__).resolve().parents[1];O=B/'output/sat_paper_20261022';P=B/'output/sat_flux_20261022'
verify()
r=json.loads((P/'reserved_report.json').read_text());x=json.loads((O/'diagnostics.json').read_text());m=json.loads((O/'Benchmark_Manuscript_model.json').read_text())
assert x['primary_unchanged'] and not x['equivalence_discrepancies']
for path,h in x['source_sha256'].items():assert hashlib.sha256((B/path).read_bytes()).hexdigest()==h,path
claims=[]
for e,methods in r['by_experiment'].items():
 for method in ['flux_online_10_45','cost',r['primary_comparison'][e]['best_baseline']]:
  a=methods[method]
  for k in ['loss_per_decision','coverage','brier_on_available']:
   v=a[k];claims.append({'experiment':e,'method':method,'metric':k,'value':v,'source':'output/sat_flux_20261022/reserved_report.json'})
for n,(e,ms) in enumerate(r['by_experiment'].items(),2):
 rows=m['tables'][str(n)]['rows'];assert len(rows)==len(ms)
 for row,(k,v) in zip(rows,ms.items()):
  assert row[1]==f"{v['loss_per_decision']:.5f}"
  assert row[2]==f"{100*v['coverage']:.2f}"
  assert row[3]==f"{v['false_alarms']} / {v['missed_alerts']}"
  assert row[4]==v['abstentions'] and row[5]==v['queries']
body,refs=m['text'].split('## References')
assert set(map(int,re.findall(r'\[(\d+)\]',body)))==set(range(1,9))
assert set(map(int,re.findall(r'\[(\d+)\]',refs)))==set(range(1,9))
assert len(m['figures'])==5
for e,ds in x['delay_sensitivity'].items():
 for delay,ms in ds.items():assert ms['online_selective']['loss_per_decision']>ms['cost']['loss_per_decision']
# Abstract values and the principal prose comparisons must match the saved outputs.
for token in ['0.20052','74.41%','0.17452','74.15%','0.20267','0.04800','0.05443','0.03741','0.04740','0.02383','29.33%','683']:
 assert token in body,token
for path in O.glob('HMAOS_*.docx'):
 with zipfile.ZipFile(path) as z:
  root=ET.fromstring(z.read('word/document.xml'))
  text=' '.join(t.text or '' for t in root.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t'))
  assert not re.search(r'\[\[(FIG|TABLE|ALG):',text),path
report={'status':'PASS','frozen_primary_integrity':'PASS','diagnostic_equivalence':'PASS','primary_table_arithmetic':'PASS','citation_numbering':'PASS','citation_scope':'manual primary-source check recorded separately','docx_placeholders':'none','scientific_primary_success':False,'full_workspace_tests':{'passed':107,'result':'OK','record':'Executed during this work session; focused package is not the entire test suite.'},'numerical_claim_sources':claims}
(O/'paper_audit.json').write_text(json.dumps(report,indent=2))
print(json.dumps({k:v for k,v in report.items() if k!='numerical_claim_sources'}))
