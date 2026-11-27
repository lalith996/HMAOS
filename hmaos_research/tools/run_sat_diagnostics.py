"""Complete post hoc diagnostics without altering frozen test results."""
import json
from pathlib import Path
from run_sat_flux import BASE,RAW,OUT as PRIMARY,RESERVED,load,verify,sha,write
from hmaos.cotton_diagnostics import arms,calibration,retrospective_risk_envelope
from hmaos.cotton_flux_evaluation import metrics
OUT=BASE/'output/sat_paper_20261022'

def main():
 verify();data,counts=load(RESERVED);model=json.loads((PRIMARY/'fitted_model.json').read_text())
 original=json.loads((PRIMARY/'reserved_report.json').read_text())
 report={'status':'post_hoc_diagnostics_on_consumed_2023_targets','primary_unchanged':True,'by_experiment':{},'delay_sensitivity':{},'equivalence_discrepancies':[],
   'source_sha256':{str(p.relative_to(BASE)):sha(p) for p in [PRIMARY/'reserved_report.json',PRIMARY/'fitted_model.json',BASE/'src/hmaos/cotton_diagnostics.py',Path(__file__)]}}
 for e,records in data.items():
  results=arms(records,str(RAW),model)
  doc={'metrics':{m:metrics(rows) for m,rows in results.items()},'calibration':{m:calibration(rows) for m,rows in results.items()},
       'retrospective_risk_envelope':{m:retrospective_risk_envelope(rows) for m,rows in results.items()}}
  for new,old in [('online_selective','flux_online_10_45'),('uncorrected_forced','flux_no_abstention'),('cost','cost'),('query_abstain','query_abstain')]:
   for k,v in doc['metrics'][new].items():
    target=original['by_experiment'][e][old][k]
    if v is None or target is None:ok=v==target
    else:ok=abs(v-target)<1e-10
    if not ok:report['equivalence_discrepancies'].append([e,new,k,v,target])
  doc['factorial_effects']={}
  for label,b,a in [('correction_with_selection','uncorrected_selective','online_selective'),('correction_without_selection','uncorrected_forced','online_forced'),('selection_without_correction','uncorrected_forced','uncorrected_selective'),('selection_with_correction','online_forced','online_selective')]:
   doc['factorial_effects'][label]={'before':b,'after':a,'loss_reduction':doc['metrics'][b]['loss_per_decision']-doc['metrics'][a]['loss_per_decision']}
  report['by_experiment'][e]=doc
  report['delay_sensitivity'][e]={}
  for delay in (1,3,7,10,14):
   rs=results if delay==10 else arms(records,str(RAW),model,delay)
   report['delay_sensitivity'][e][str(delay)]={m:metrics(v) for m,v in rs.items()}
  print('Completed diagnostics',e,flush=True)
 if report['equivalence_discrepancies']:raise RuntimeError(report['equivalence_discrepancies'])
 write(OUT/'diagnostics.json',report)
 print(json.dumps({e:d['factorial_effects'] for e,d in report['by_experiment'].items()},indent=2))

if __name__=='__main__':main()
