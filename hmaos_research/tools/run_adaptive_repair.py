"""Freeze and evaluate repair studies without touching manuscript artifacts."""
import argparse
from collections import defaultdict
import gzip
import json
from pathlib import Path
from statistics import mean
import subprocess

from hmaos.adaptive_prediction import replay,summarize,quantile,PREDICTORS
from hmaos.joint_allocation import allocate,worst_unmet
from hmaos.repair_sources import acquire,tomato_series,calibration_rows
from hmaos.sources import sha256

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/adaptive_repair'
OUT.mkdir(parents=True,exist_ok=True)
FILES=('docs/ADAPTIVE_REPAIR_PROTOCOL.md','src/hmaos/adaptive_prediction.py',
       'src/hmaos/joint_allocation.py','src/hmaos/repair_sources.py','tools/run_adaptive_repair.py')


def fit_reference(rows):
    training=[r for r in rows if r['partition']=='development']
    calibration=[r for r in rows if r['partition']=='calibration']
    if len(training)<10 or len(calibration)<10:raise ValueError('Insufficient frozen reference fitting pairs')
    xm,ym=mean(r['x'] for r in training),mean(r['y'] for r in training)
    denominator=sum((r['x']-xm)**2 for r in training)
    slope=sum((r['x']-xm)*(r['y']-ym) for r in training)/denominator
    intercept=ym-slope*xm
    errors=[abs(intercept+slope*r['x']-r['y']) for r in calibration]
    return {'intercept':intercept,'slope':slope,'radius_q90':quantile(errors,.10),
            'training_pairs':len(training),'calibration_pairs':len(calibration),
            'training_cases':sorted({r['case'] for r in training}),
            'calibration_cases':sorted({r['case'] for r in calibration})}


def freeze():
    # Only the prescribed development/calibration partitions enter model fitting.
    rows,audit=calibration_rows(ROOT)
    model=fit_reference(rows)
    (OUT/'reference_model.json').write_text(json.dumps(model,sort_keys=True,indent=2)+'\n')
    paths=list(FILES)+['results/adaptive_repair/reference_model.json']
    for name in ('tomato','calibration'):paths.append(str(acquire(ROOT,name).relative_to(ROOT)))
    manifest={'status':'internal_freeze_before_external_scoring',
              'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
              'hashes':{p:sha256(ROOT/p) for p in paths},'reference_source_audit':audit,
              'external_source':'10.5281/zenodo.17598316','external_outcomes_inspected':False}
    (OUT/'freeze_manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
    print('Algorithms and reference map frozen; external outcomes not scored.')


def reference_report(rows,model):
    report={}
    for partition in ('chronological_test','location_test'):
        chosen=[r for r in rows if r['partition']==partition]
        errors=[abs(model['intercept']+model['slope']*r['x']-r['y']) for r in chosen]
        identity=[abs(r['x']-r['y']) for r in chosen]
        radius=model['radius_q90']
        report[partition]={'pairs':len(chosen),'cases':len({r['case'] for r in chosen}),
            'affine_mae':mean(errors) if errors else None,'identity_mae':mean(identity) if identity else None,
            'affine_interval_coverage':mean(e<=radius for e in errors) if errors and radius is not None else None,
            'by_case':{case:{'pairs':sum(r['case']==case for r in chosen),
                'affine_mae':mean(abs(model['intercept']+model['slope']*r['x']-r['y']) for r in chosen if r['case']==case)}
                       for case in sorted({r['case'] for r in chosen})}}
    return report


def allocation_report(rows):
    by_day=defaultdict(list)
    for row in rows:
        if row['delay']==0 and row['decisions']['mixture']['issued']:
            # Lower bound on engineering deficit; not validated crop demand.
            upper=min(1.,row['predictions']['mixture']+row['intervals']['mixture']['adaptive'])
            request=max(0.,(.25-upper)*200.)
            by_day[row['date']].append((row['series_id'],request))
    comparisons=[]
    for day,items in sorted(by_day.items()):
        if len(items)<2:continue
        items.sort()
        requests=[r[1] for r in items]
        caps=[8.]*len(items)
        full=sum(min(r,c) for r,c in zip(requests,caps))
        if full==0:continue
        for fraction in (.25,.5,.75):
            budget=fraction*full
            outputs={method:allocate(requests,caps,budget,method) for method in ('sequential','proportional','minimax')}
            objectives={method:worst_unmet(requests,water) for method,water in outputs.items()}
            comparisons.append({'date':day,'scenario_budget_fraction':fraction,'budget_mm_sum':budget,
                'series_ids':[r[0] for r in items],'requests_mm':requests,'allocations_mm':outputs,
                'worst_unmet_fraction':objectives,
                'cap_violation':any(sum(water)>budget+1e-9 or any(w>min(c,r)+1e-9 or w<0 for w,c,r in zip(water,caps,requests)) for water in outputs.values())})
    return {'status':'illustrative_shared_budget_permission_and_objective_diagnostic','scenarios':comparisons,
        'scenario_count':len(comparisons),'cap_violations':sum(r['cap_violation'] for r in comparisons),
        'strict_improvements_over_proportional':sum(r['worst_unmet_fraction']['minimax']<r['worst_unmet_fraction']['proportional']-1e-9 for r in comparisons),
        'action_differences_from_proportional':sum(any(abs(a-b)>1e-9 for a,b in zip(r['allocations_mm']['minimax'],r['allocations_mm']['proportional'])) for r in comparisons),
        'limitations':['Budgets and target VWC are constructed engineering scenarios.',
                       'Point 20cm measurements do not validate 200mm root-zone storage.',
                       'Known minimax water filling is not a newly established optimization method.',
                       'No soil or crop response to these counterfactual allocations was measured.']}


def evaluate():
    manifest=json.loads((OUT/'freeze_manifest.json').read_text())
    for p,expected in manifest['hashes'].items():
        if sha256(ROOT/p)!=expected:raise ValueError(f'Frozen file changed: {p}')
    series,audit=tomato_series(ROOT)
    if not series:raise ValueError('Reserved external archive is ineligible; no silent substitution')
    rows=[row for group in series for delay in (0,1,3) for row in replay(group,delay)]
    results={f'delay_{delay}':summarize([r for r in rows if r['delay']==delay]) for delay in (0,1,3)}
    grouped=defaultdict(list)
    for r in rows:grouped[f"{r['series_id']}:delay_{r['delay']}"].append(r)
    refs,refaudit=calibration_rows(ROOT)
    model=json.loads((OUT/'reference_model.json').read_text())
    reference=reference_report(refs,model)
    nominal=results['delay_0']
    proposed=nominal['mixture']['mae']
    primary_prediction=proposed is not None and all(nominal[p]['mae'] is not None and proposed<=.95*nominal[p]['mae'] for p in PREDICTORS if p!='mixture')
    adaptive=nominal['mixture']['intervals']['adaptive']
    fixed=nominal['mixture']['intervals']['fixed']
    uncertainty=adaptive['coverage'] is not None and .85<=adaptive['coverage']<=.95 and adaptive['mean_width']<fixed['mean_width']
    # Location robustness must also satisfy the assessment band, rather than pooling away failures.
    per_series={k:summarize(v) for k,v in sorted(grouped.items())}
    series_calibrated=all(v['mixture']['intervals']['adaptive']['coverage'] is not None and
                          .85<=v['mixture']['intervals']['adaptive']['coverage']<=.95
                          for k,v in per_series.items() if k.endswith('delay_0'))
    report={'status':'frozen_external_sensor_and_reference_repair_evaluation','freeze':manifest,
        'source_audit':audit,'reference_source_audit':refaudit,'trace_rows':len(rows),'results':results,
        'by_series':per_series,'reference_calibration':reference,'joint_allocation':allocation_report(rows),
        'primary_prediction_advantage_supported':primary_prediction,
        'pooled_uncertainty_improvement_supported':uncertainty,
        'every_external_series_meets_interval_band':series_calibrated,
        'future_label_leakage_count':sum(r['latest_feedback_date'] is not None and r['latest_feedback_date']>r['information_cutoff'] for r in rows),
        'farm_outcome_effect_measured':False,'technical_novelty_established':False,
        'q1_submission_ready':False,
        'limitations':['Independent domain is one Spanish farm, not multi-farm intervention validation.',
            'Online updates use arrived external labels and are prequential adaptation.',
            'Empirical intervals have no formal guarantee under serial dependence.',
            'The archive lacks independent manual moisture references and explicit calibrated coefficients.',
            'Calibration validation in Belgium is a related same-date measurement diagnostic.',
            'Ranking curves are retrospective operating-point descriptions, not deployed thresholds.',
            'Original farm-treatment benefits belong to the source study, not HMAOS.',
            'Previously failed prediction, uncertainty, crop and architecture results remain valid.']}
    (OUT/'external_report.json').write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n')
    with gzip.GzipFile(filename=str(OUT/'external_trace.jsonl.gz'),mode='wb',mtime=0) as stream:
        for row in rows:stream.write((json.dumps(row,sort_keys=True,allow_nan=False)+'\n').encode())
    print(json.dumps({'primary_prediction_advantage_supported':primary_prediction,'interval_improvement':uncertainty,
        'nominal_mae':{p:nominal[p]['mae'] for p in PREDICTORS},'nominal_mixture_intervals':nominal['mixture']['intervals'],
        'source_counts':audit['counts'],'reference':{k:{a:b for a,b in v.items() if a!='by_case'} for k,v in reference.items()},
        'allocation':{k:v for k,v in report['joint_allocation'].items() if k not in ('scenarios','limitations')}},indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=('freeze','evaluate'))
    stage=parser.parse_args().stage
    freeze() if stage=='freeze' else evaluate()
