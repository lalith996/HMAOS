"""Explicitly conditional same-farm crop-response repair, with a frozen test."""
import argparse
from collections import defaultdict
from dataclasses import asdict
from datetime import date,datetime,timedelta
from itertools import product
import json
import math
from pathlib import Path
from statistics import mean
import subprocess
from urllib.request import urlopen

from openpyxl import load_workbook
from hmaos.crop_response import CropParameters,crop_water_step,maize_sources,replay_crop,fit_response,predicted_grain
from hmaos.sources import sha256

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/crop_repair'
OUT.mkdir(parents=True,exist_ok=True)
PINS={'maize2011':44334626,'weather2011':44334650,'dictionary':44334605}
PLANTING=date(2011,5,3)
HARVEST=date(2011,10,25)


def acquire(role):
    p=ROOT/'data/raw/crop_repair'/f'{role}.xlsx'
    p.parent.mkdir(parents=True,exist_ok=True)
    if not p.exists():
        with urlopen(f'https://ndownloader.figshare.com/files/{PINS[role]}',timeout=45) as response:p.write_bytes(response.read())
    if not p.read_bytes().startswith(b'PK'):raise ValueError('Expected observed-source workbook')
    return p


def fit_development(sources):
    candidates=[]
    for taw,efficiency,scale in product((150.,200.,250.),(.6,.8,1.),(.8,1.,1.2)):
        params=CropParameters(taw,efficiency,scale)
        errors=defaultdict(list)
        for (year,_),days in sources['daily'].items():
            for r in replay_crop(days,params):
                if r['observed_deficit_mm'] is not None and r['observed_deficit_mm']>=0:
                    errors[year].append(abs(r['depletion_mm']-r['observed_deficit_mm']))
        candidates.append({'parameters':asdict(params),'water_mae_by_year':{str(y):mean(e) for y,e in errors.items()},
                           'objective':mean(mean(e) for e in errors.values())})
    chosen=min(candidates,key=lambda r:(r['objective'],json.dumps(r['parameters'],sort_keys=True)))
    params=CropParameters(**chosen['parameters'])
    cumulative={key:sum(r['actual_et_mm'] for r in replay_crop(days,params)) for key,days in sources['daily'].items()}
    groups=defaultdict(list)
    for r in sources['harvests']:groups[(r['year'],r['treatment'])].append(r['observed_grain_kg_ha'])
    pairs=[(cumulative[key],mean(values)) for key,values in sorted(groups.items())]
    response=fit_response(pairs)
    return {'parameters':chosen['parameters'],'response':response,'maximum_grain_kg_ha':max(y for _,y in pairs),
            'mean_grain_kg_ha':mean(v for values in groups.values() for v in values),
            'development_years':[2012,2013],'parameter_candidates':candidates,'treatment_means':len(groups),
            'development_source_sha256':sources['source_sha256']}


def freeze():
    model=fit_development(maize_sources(ROOT))
    (OUT/'frozen_model.json').write_text(json.dumps(model,sort_keys=True,indent=2)+'\n')
    paths=['docs/CROP_REPAIR_PROTOCOL.md','tools/run_crop_repair.py','src/hmaos/crop_response.py',
           'src/hmaos/usda_maize.py','results/crop_repair/frozen_model.json']
    paths.extend(str(acquire(role).relative_to(ROOT)) for role in PINS)
    # Protect the original development workbook too; cached sources are not implicitly trusted.
    paths.append('data/raw/usda/2012-2013_Maize_Compiled_database.xlsx')
    if not (ROOT/paths[-1]).exists():
        matches=list((ROOT/'data/raw').rglob('2012-2013_Maize_Compiled_database.xlsx'))
        if len(matches)!=1:raise ValueError('Ambiguous crop development source')
        paths[-1]=str(matches[0].relative_to(ROOT))
    manifest={'status':'frozen_before_2011_scoring','commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
              'hashes':{p:sha256(ROOT/p) for p in paths},'heldout_source_doi':'10.15482/USDA.ADC/1254006'}
    (OUT/'freeze_manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
    print('Revised crop response frozen using consumed 2012/2013 development only.')


def numeric(value):
    try:
        v=float(value)
        return v if math.isfinite(v) else None
    except (TypeError,ValueError):return None


def heldout_inputs():
    weather={}
    w=load_workbook(acquire('weather2011'),read_only=True,data_only=True)
    for cells in w['Daily'].values:
        if isinstance(cells[0],datetime):weather[cells[0].date()]=numeric(cells[17])
    w.close()
    w=load_workbook(acquire('maize2011'),read_only=True,data_only=True)
    daily={}
    exclusions=[]
    blank_counts={}
    for treatment in range(1,7):
        days=[]
        blanks={'precipitation':0,'irrigation':0}
        for cells in w[f'Tmnt{treatment}'].values:
            if not isinstance(cells[0],(int,float)):continue
            day=date(2011,1,1)+timedelta(days=int(cells[0])-1)
            if not PLANTING<=day<=HARVEST:continue
            rain,irrigation=numeric(cells[1]),numeric(cells[2])
            blanks['precipitation']+=rain is None
            blanks['irrigation']+=irrigation is None
            days.append({'date':day.isoformat(),'rain_mm':rain if rain is not None else 0.,
                         'irrigation_mm':irrigation if irrigation is not None else 0.,'eto_mm':weather.get(day),
                         'observed_deficit_mm':numeric(cells[29]),'blank_management':rain is None or irrigation is None})
        blank_counts[str(treatment)]=blanks
        expected=[(PLANTING+timedelta(days=i)).isoformat() for i in range((HARVEST-PLANTING).days+1)]
        if [r['date'] for r in days]!=expected or any(r['eto_mm'] is None or r['eto_mm']<0 or r['rain_mm']<0 or r['irrigation_mm']<0 for r in days):
            exclusions.append({'treatment':treatment,'reason':'incomplete_calendar_or_invalid_input'})
        else:daily[treatment]=days
    harvests=[]
    for cells in list(w['Seasonal'].values)[25:]:
        if not isinstance(cells[2],str) or not cells[2].startswith('C'):continue
        treatment=numeric(cells[0]);grain=numeric(cells[7])
        if treatment is not None and grain is not None:
            harvests.append({'plot':cells[2],'block':cells[1],'treatment':int(treatment),'observed_grain_kg_ha':grain})
    w.close()
    return daily,harvests,blank_counts,exclusions


def evaluate():
    manifest=json.loads((OUT/'freeze_manifest.json').read_text())
    for p,expected in manifest['hashes'].items():
        if sha256(ROOT/p)!=expected:raise ValueError(f'Frozen crop file changed: {p}')
    model=json.loads((OUT/'frozen_model.json').read_text())
    params=CropParameters(**model['parameters'])
    daily,harvests,blanks,exclusions=heldout_inputs()
    traces=[]
    accumulated={}
    for treatment,days in daily.items():
        depletion=45.
        total=0.
        for source in days:
            result=crop_water_step(depletion,source['rain_mm'],source['irrigation_mm'],source['eto_mm'],
                                  (date.fromisoformat(source['date'])-PLANTING).days,params)
            depletion=result['depletion_mm'];total+=result['actual_et_mm']
            traces.append({**source,**result,'treatment':treatment})
        accumulated[treatment]=total
    predictions=[{**r,'model_grain_kg_ha':min(model['maximum_grain_kg_ha'],predicted_grain(accumulated[r['treatment']],model['response'])),
                  'baseline_grain_kg_ha':model['mean_grain_kg_ha']} for r in harvests if r['treatment'] in accumulated]
    if not predictions:raise ValueError('No eligible held-out crop records; no success claim')
    crop_mae=mean(abs(r['model_grain_kg_ha']-r['observed_grain_kg_ha']) for r in predictions)
    baseline_mae=mean(abs(r['baseline_grain_kg_ha']-r['observed_grain_kg_ha']) for r in predictions)
    water=[r for r in traces if r['observed_deficit_mm'] is not None and r['observed_deficit_mm']>=0]
    water_mae=mean(abs(r['depletion_mm']-r['observed_deficit_mm']) for r in water) if water else None
    persistence_mae=mean(abs(45-r['observed_deficit_mm']) for r in water) if water else None
    report={'status':'conditional_same_farm_unseen_experiment_crop_model_test','freeze':manifest,'source_doi':'10.15482/USDA.ADC/1254006',
        'development_years':[2012,2013],'test_year':2011,'test_is_prospective_temporal_validation':False,
        'independent_farms':1,'test_plots':len(predictions),'treatments':len(daily),'grain_unit':'kg/ha at15.5%moisture',
        'model_plot_mae_kg_ha':crop_mae,'baseline_plot_mae_kg_ha':baseline_mae,
        'model_bias_kg_ha':mean(r['model_grain_kg_ha']-r['observed_grain_kg_ha'] for r in predictions),
        'water_targets':len(water),'model_water_mae_mm':water_mae,'initial_state_persistence_mae_mm':persistence_mae,
        'declared_yield_improvement_criterion_met':crop_mae<=.9*baseline_mae,
        'water_improvement_criterion_met':water_mae is not None and water_mae<persistence_mae,
        'management_blank_counts':blanks,'treatments_with_fully_numeric_management':sum(sum(v.values())==0 for v in blanks.values()),
        'blank_event_cell_interpretation':'no logged rain/irrigation event assumed; not source-confirmed zero',
        'max_abs_water_balance_residual_mm':max(abs(r['water_residual_mm']) for r in traces),
        'validated_for_intervention_planning':False,'hmaos_farm_effect_measured':False,'exclusions':exclusions,
        'by_treatment':{str(t):{'plots':sum(r['treatment']==t for r in predictions),
            'model_mae_kg_ha':mean(abs(r['model_grain_kg_ha']-r['observed_grain_kg_ha']) for r in predictions if r['treatment']==t)}
            for t in sorted({r['treatment'] for r in predictions})},
        'limitations':['Same research farm and earlier-year experiment, not independent-site/prospective validation.',
            'Conditional blank-event interpretation and assumed initial depletion affect model predictions.',
            'Simplified single-layer/calendar model, not AquaCrop.',
            'Weather is historically filled station data; actual daily inputs are retrospective model validation inputs.',
            'Measured deficit is treatment mean of four plots at assumed end-of-day timing.',
            'Observed harvests followed original experimental management, not HMAOS actions.',
            'Earlier crop-response/transfer failures remain retained.']}
    (OUT/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    (OUT/'yield_predictions.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in predictions))
    (OUT/'daily_trace.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in traces))
    print(json.dumps({k:v for k,v in report.items() if k not in ('freeze','by_treatment','limitations')},indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('freeze','evaluate'))
    freeze() if parser.parse_args().stage=='freeze' else evaluate()
