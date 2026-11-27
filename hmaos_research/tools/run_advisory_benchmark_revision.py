"""Exploratory review-driven reanalysis; never modifies original frozen artifacts."""
from pathlib import Path
import json,hashlib,gzip,math
from collections import defaultdict
from datetime import date,timedelta
from hmaos.selective_advice import build_cases,dated_case,predictions
from hmaos.advisory_benchmark import PREDICTORS,GATES,calibrate,recommend,recovery_workflow,estimate,radius,score
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/advisory_benchmark_revision';OUT.mkdir(parents=True,exist_ok=True)
rels=['docs/ADVISORY_BENCHMARK_REVISION_PROTOCOL.md','src/hmaos/advisory_benchmark.py','src/hmaos/selective_advice.py','tools/run_advisory_benchmark_revision.py','data/processed/flanders/series.json','results/selective_advice/frozen_model.json','results/selective_advice/report.json','results/online_reliability/report.json']
pins={r:hashlib.sha256((ROOT/r).read_bytes()).hexdigest() for r in rels}
(OUT/'analysis_manifest.json').write_text(json.dumps({'date':'2026-10-14','status':'exploratory_reanalysis_of_consumed_targets','source_hashes':pins,'independent_new_validation':False,'farm_intervention':False},indent=2))
series=json.loads((ROOT/'data/processed/flanders/series.json').read_text());bundle=json.loads((ROOT/'results/selective_advice/frozen_model.json').read_text());model=bundle['predictor']
cases=build_cases(series);cal=calibrate(cases,model);(OUT/'calibration.json').write_text(json.dumps(cal,indent=2))
recover={}
soil_only={}
soil_recover={}
soil_cases=[]
for g in series:
 for i,day in enumerate(g["days"]):
  if not day["crop"]:continue
  for delay in [0,1,3]:
   base=dated_case(g,i,delay);cutoff=date.fromisoformat(day["date"])-timedelta(days=1+delay)
   past=[v for v in g["days"][:i] if v["target_vwc"] is not None and date.fromisoformat(v["date"])<=cutoff]
   packet=dict(base,features=None,exclusion="no_arrived_soil_observation",eligibility="soil_only")
   if past:
    last=past[-1];age=(date.fromisoformat(day["date"])-date.fromisoformat(last["date"])).days
    if age<=30:packet.update(features=[last["target_vwc"],age],last_soil_on=last["date"],age_days=age,exclusion=None)
   soil_cases.append(packet);soil_only[(g["series_id"],day["date"],delay)]=packet
   if delay==0:soil_recover[(g["series_id"],day["date"])]=packet
soil_cal=calibrate(soil_cases,model,predictors=("persistence",))
(OUT/"soil_only_calibration.json").write_text(json.dumps(soil_cal,indent=2))
for g in series:
 if g['partition'] not in ['chronological_test','location_test']:continue
 for i,day in enumerate(g['days']):
  if day['crop']:recover[(g['series_id'],day['date'])]=dated_case(g,i,0)
rows=[r for r in cases if r['partition'] in ['chronological_test','location_test']]
methods=[f'{p}:{gate}' for p in PREDICTORS for gate in GATES]
workflow_settings={'persistence:recovery':dict(predictor='persistence'),
 'persistence:age1_recovery':dict(predictor='persistence',gate='age_1'),
 'ridge:recovery_no_fallback':dict(predictor='ridge'),
 'ridge:recovery_with_fallback':dict(predictor='ridge',fallback=True),
 'ridge:fallback_no_recovery':dict(predictor='ridge',fallback=True,recovery=False)}
records=[];central_equal=True
for c in rows:
 decisions={}
 for p in PREDICTORS:
  for gate in GATES:decisions[f'{p}:{gate}']=recommend(c,p,gate,model,cal)
 for label,settings in workflow_settings.items():decisions[label]=recovery_workflow(c,recover[(c['series_id'],c['date'])],model,cal,**settings)
 soil=soil_only[(c['series_id'],c['date'],c['delay'])]
 for gate in ['no_gate','age_1','decision_stable']:decisions['persistence:soil_only_'+gate]=recommend(soil,'persistence',gate,model,soil_cal)
 decisions['persistence:soil_only_recovery']=recovery_workflow(soil,soil_recover[(c['series_id'],c['date'])],model,soil_cal)
 records.append({'series_id':c['series_id'],'location':c['location'],'partition':c['partition'],'date':c['date'],'delay':c['delay'],'age':c.get('age_days'),'target_vwc':c['target_vwc'],'decisions':decisions})
methods+=list(workflow_settings)+['persistence:soil_only_'+g for g in ['no_gate','age_1','decision_stable','recovery']]
report={'status':'exploratory_review_driven_reanalysis','independent_new_validation':False,'labels_previously_inspected':True,'measured_farm_effect':False,'policy_threshold':.25,'threshold_unit':'point-depth m3/m3','risk_tolerance':.03,'grouping':'four municipality proxies; not independent farms','recovery_semantics':'ideal immediate access to one previously observed delayed past record; controlled assumption','calibration':cal,'soil_only_calibration':soil_cal,'results':{},'by_location':{},'interval_diagnostics':{},'by_quarter':{},'matched_coverage':{},'threshold_sensitivity':{},'implementation_checks':{}}
for delay in [0,1,3]:
 pairs=[(r,x) for r,x in zip(rows,records) if r['delay']==delay];rr=[r for r,x in pairs];xx=[x for r,x in pairs]
 report['results'][f'delay_{delay}']={m:score(rr,[x['decisions'][m] for x in xx]) for m in methods}
 labeled=[r for r in rr if r['features'] is not None and r['target_vwc'] is not None]
 report['matched_coverage'][f'delay_{delay}']={}
 for p in PREDICTORS:
  for ranking in ['age','radius']:
   ordered=sorted(labeled,key=lambda r:((r['age_days'] if ranking=='age' else radius(r,p,cal) if radius(r,p,cal) is not None else float('inf')),r['series_id'],r['date']))
   curve=[]
   for fraction in [.25,.5,.75,1.]:
    n=max(1,math.ceil(len(ordered)*fraction));selected=ordered[:n];ds=[recommend(c,p,'no_gate',model,cal) for c in selected];v=score(selected,ds)
    curve.append({'coverage_of_common_measured_eligible':n/len(ordered),'n':n,'prediction_risk':v['prediction_risk'],'policy_disagreement':v['policy_disagreement'],'mae_vwc':v['mae_vwc']})
   # A post-test diagnostic frontier only. It never controls issuance.
   risk=[abs(estimate(c,p,model)-c['target_vwc'])>.03 for c in ordered];cum=0;best=0
   for i,e in enumerate(risk,1):
    cum+=e
    if cum/i<=.1:best=i
   report['matched_coverage'][f'delay_{delay}'][f'{p}:{ranking}']={'points':curve,'post_test_frontier_coverage_risk_le_10pct':best/len(ordered),'deployable_threshold':False}
 for loc in sorted({r['location'] for r in rr}):
  ix=[i for i,r in enumerate(rr) if r['location']==loc];report['by_location'][f'{loc}:delay_{delay}']={m:score([rr[i] for i in ix],[xx[i]['decisions'][m] for i in ix]) for m in methods}
  sub=[r for r in labeled if r['location']==loc];diag={}
  for p in PREDICTORS:
   errors=[abs(estimate(c,p,model)-c['target_vwc']) for c in sub];radii=[radius(c,p,cal) for c in sub];pooled=cal[f'{p}:delay_{delay}']['pooled_radius'];diag[p]={'targets':len(sub),'mae':sum(errors)/len(errors) if errors else None,'pooled_q90_coverage':sum(e<=pooled for e in errors)/len(errors) if errors else None,'age_normalized_coverage':sum(e<=w for e,w in zip(errors,radii) if w is not None)/len(errors) if errors and all(w is not None for w in radii) else None}
  original=[(r,predictions(bundle,r)) for r in sub];diag['original_ridge_combined']={'targets':len(sub),'coverage':sum(abs(r['target_vwc']-p['ridge'])<=p['half_widths']['combined'] for r,p in original)/len(sub) if sub else None}
  report['interval_diagnostics'][f'{loc}:delay_{delay}']=diag
 for quarter in [1,2,3,4]:
  ix=[i for i,r in enumerate(rr) if (int(r['date'][5:7])-1)//3+1==quarter]
  if ix:report['by_quarter'][f'Q{quarter}:delay_{delay}']={m:score([rr[i] for i in ix],[xx[i]['decisions'][m] for i in ix]) for m in ['persistence:decision_stable','ridge:decision_stable','persistence:recovery']}
for threshold in [.20,.30]:
 report['threshold_sensitivity'][str(threshold)]={}
 for delay in [0,1,3]:
  rr=[r for r in rows if r['delay']==delay];v={}
  for p in PREDICTORS:v[p]=score(rr,[recommend(c,p,'decision_stable',model,cal,threshold) for c in rr],threshold)
  report['threshold_sensitivity'][str(threshold)][f'delay_{delay}']=v
# Current-target changes cannot change predictions, gates or recovery; calibration ignores test rows.
assert calibrate([dict(c,target_vwc=0.99) if c['partition'] in ['chronological_test','location_test'] else c for c in cases],model)==cal
for c in rows:
 altered=dict(c,target_vwc=.99 if c['target_vwc']!=.99 else .01)
 for p in PREDICTORS:
  for gate in GATES:assert recommend(c,p,gate,model,cal)==recommend(altered,p,gate,model,cal)
 for settings in workflow_settings.values():
  original=recovery_workflow(c,recover[(c['series_id'],c['date'])],model,cal,**settings)
  edited=recovery_workflow(altered,dict(recover[(c['series_id'],c['date'])],target_vwc=.01),model,cal,**settings)
  assert original==edited
  assert original['source_date'] is None or original['source_date']<c['date']
assert calibrate([dict(c,target_vwc=.99) if c['partition'] in ['chronological_test','location_test'] else c for c in soil_cases],model,predictors=('persistence',))==soil_cal
for packet in soil_cases:
 if packet['partition'] not in ['chronological_test','location_test']:continue
 for gate in ['no_gate','age_1','decision_stable']:
  assert recommend(packet,'persistence',gate,model,soil_cal)==recommend(dict(packet,target_vwc=.99),'persistence',gate,model,soil_cal)
report['implementation_checks']={'calibration_only_fitting':True,'current_target_invariance':True,'past_only_used_records':True,'original_input_hashes_unchanged':all(hashlib.sha256((ROOT/r).read_bytes()).hexdigest()==h for r,h in pins.items()),'new_architecture_advantage_tested':False}
with gzip.open(OUT/'decisions.jsonl.gz','wt') as f:
 for r in records:f.write(json.dumps(r)+'\n')
(OUT/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps({'cases':len(rows),'methods':len(methods),'nominal':{m:report['results']['delay_0'][m] for m in ['persistence:no_gate','persistence:decision_stable','ridge:decision_stable','persistence:recovery','ridge:recovery_with_fallback']}}))
