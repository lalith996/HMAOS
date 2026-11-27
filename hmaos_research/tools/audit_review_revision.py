"""Recompute new summaries from saved decisions and verify revision artifacts."""
from pathlib import Path
from collections import defaultdict
import json,csv,re,gzip,hashlib,math
from hmaos.advisory_benchmark import score
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/ipa_revision_20261014';D=ROOT/'results/advisory_benchmark_revision'
r=json.loads((D/'report.json').read_text());pins=json.loads((D/'analysis_manifest.json').read_text())['source_hashes']
for p,h in pins.items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
with gzip.open(D/'decisions.jsonl.gz','rt') as f:rows=[json.loads(line) for line in f]
assert len(rows)==5091
for delay in [0,1,3]:
 selected=[x for x in rows if x['delay']==delay]
 for method,v in r['results'][f'delay_{delay}'].items():
  actual=score(selected,[x['decisions'][method] for x in selected])
  assert actual==v,(delay,method)
common=[x for x in rows if x['delay']==0 and x['decisions']['persistence:no_gate']['issued']]
soil=[x for x in rows if x['delay']==0 and x['decisions']['persistence:soil_only_no_gate']['issued']]
common_ids={(x['series_id'],x['date']) for x in common};added=[x for x in soil if (x['series_id'],x['date']) not in common_ids];assert len(added)==168 and sum(x['target_vwc'] is not None for x in added)==4
num_check={};citation_rows=list(csv.DictReader((OUT/'citation_audit.csv').open()))
for name in ['Revised_Manuscript','Supplementary_Evidence']:
 m=json.loads((OUT/f'{name}_model.json').read_text());md=(OUT/f'HMAOS_{name}.md').read_text();assert '[[' not in md and '{{' not in md
 used=set(int(v) for v in re.findall(r'\[(\d+)\]',md.split('## References')[0]));assert used==set(range(1,len(m['references'])+1))
 expected=len(re.findall(r'\[(\d+)\]',md.split('## References')[0]));mapped=[v for v in citation_rows if v['artifact']==name];assert expected==len(mapped),(name,expected,len(mapped))
 table_order=re.findall(r'\[\[TABLE:([^]]+)\]\]',m['text']);assert len(table_order)==len(m['tables'])
 if name=='Revised_Manuscript':assert table_order==[str(i) for i in range(1,9)],table_order
 for k,f in m['figures'].items():assert Path(f['path']).exists()
 num_check[name]={'references':len(m['references']),'citation_occurrences':len(mapped),'tables':len(m['tables']),'figures':len(m['figures'])}
checks={'status':'passed','new_summary_metrics_recomputed_from_saved_decisions':True,'evaluation_rows':5091,'methods_per_delay':len(r['results']['delay_0']),'source_and_code_hashes_verified':True,'soil_only_added_dates':168,'soil_only_added_measured_targets':4,'citation_audit':num_check,'current_target_and_calibration_invariance':r['implementation_checks'],'independent_new_validation':False,'scope':'Exploratory policy-proxy benchmark; no field efficacy, public release or acceptance certification.'}
(OUT/'INTEGRITY_AUDIT.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks))
