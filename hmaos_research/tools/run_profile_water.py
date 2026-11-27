"""Profile redevelopment on consumed data followed by one frozen reserved test."""
import argparse
from collections import defaultdict
from datetime import datetime
import gzip
import hashlib
from itertools import product
import json
from pathlib import Path
from statistics import mean
import subprocess
from urllib.request import urlopen

import numpy as np
from openpyxl import load_workbook
from hmaos.bushland_maize_sources import station_weather, water_inputs
from hmaos.profile_water import mapped_properties, profiles, replay, profile_calendar
from hmaos.soil_water_repair import paired_interval
from hmaos.sources import sha256

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/profile_water'
GRID=[{'demand':d,'drainage_per_day':r,'roots':k} for d,r,k in product((.6,.8,1.,1.2),(0.,.1,.5,2.),('uniform','trapezoidal'))]
RESERVOIRS=[{'demand':d,'drainage_per_day':r} for d,r in product((.6,.8,1.,1.2),(0.,.1,.5,2.))]
DEFAULT={'demand':1.,'drainage_per_day':.5,'roots':'uniform'}


def write(name,value):
    (OUT/name).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')


def compressed(name,rows):
    with (OUT/name).open('wb') as file:
        with gzip.GzipFile(filename='',mode='wb',fileobj=file,mtime=0) as z:
            z.write(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows).encode())


def prepare(include_targets=False, consumed_only=False):
    pins=json.loads((OUT/'source_pins.json').read_text())
    for name,pin in pins.items():
        if consumed_only and '2013' in name: continue
        if pin.get('target_file') and not include_targets: continue
        path=ROOT/name
        if not path.exists():
            with urlopen(pin['download_url'],timeout=60) as response: body=response.read()
            if pin.get('supplied_md5') and hashlib.md5(body).hexdigest()!=pin['supplied_md5']: raise ValueError('Pinned MD5 changed')
            if pin.get('sha256') and hashlib.sha256(body).hexdigest()!=pin['sha256']: raise ValueError('Pinned SHA changed')
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(body)
        if pin.get('supplied_md5') and hashlib.md5(path.read_bytes()).hexdigest()!=pin['supplied_md5']: raise ValueError('Cached MD5 changed')
        digest=sha256(path)
        if pin.get('sha256') and digest!=pin['sha256']: raise ValueError('Cached SHA changed')
        pin['sha256']=digest
    write('source_pins.json',pins)
    print('Pinned files verified; reserved soil targets '+('downloaded opaquely, not parsed.' if include_targets else 'excluded from download.'))


def paths(year):
    directory=ROOT/('data/raw/profile_water' if year==2013 else 'data/raw/bushland_maize')
    weather=directory/f'{year}_15-min_weather_SWMRU_CPRL_1.xlsx'
    balance=directory/f'{year}_Maize_water_balance.xlsx'
    calendars={side:directory/(f'{year}_{side}_Maize-Calendar.xlsx' if (year,side)==(2013,'East') else
        f'{year}_{side}_Maize_Calendar.xlsx' if year==2013 or (year,side)==(2018,'West') else f'{year}_{side}_Maize_Calendar_0.xlsx') for side in ('East','West')}
    return directory,weather,balance,calendars


def load_year(year,read_targets=True):
    directory,weather_path,balance_path,calendars=paths(year)
    weather,wa=station_weather(weather_path,year)
    # Check source order explicitly: night cloud carry must only use past records.
    w=load_workbook(weather_path,read_only=True,data_only=True)
    stamps=[r[0] for r in w[f'{year} 15-min weather'].iter_rows(min_row=2,values_only=True) if isinstance(r[0],datetime)]
    w.close()
    if any(b<=a for a,b in zip(stamps,stamps[1:])): raise ValueError('Weather not chronological')
    water,ba=water_inputs(balance_path,year)
    series=[];audit={'year':year,'weather':wa,'water':ba,'sides':{}}
    for side,path in calendars.items():
        planting,notes=profile_calendar(path,year)
        info={'planting':planting.isoformat(),'calendar_notes':notes}
        if read_targets:
            obs,sa=profiles(directory/f'{year}_{side}_Maize_Soil-water.xlsx',year,planting)
            info['soil']=sa
            for (lys,tube),targets in sorted(obs.items()):
                forcing={stamp:{**v,'eto_mm':weather.get(stamp)} for stamp,v in water[lys].items()}
                series.append({'year':year,'lys':lys,'tube':tube,'planting':planting,
                    'observations':targets,'forcing':forcing,'inlet':1 if side=='East' else 0})
        audit['sides'][side]=info
    return series,audit


def scores(rows,candidates):
    group=defaultdict(list)
    for r in rows: group[(r['year'],r['lysimeter'])].append(r)
    output=[]
    for i,c in enumerate(candidates):
        errors={f'{y}_{lys}':mean(abs(r['predictions_mm'][i]-r['observed_storage_mm']) for r in v) for (y,lys),v in sorted(group.items())}
        output.append({'candidate':c,'balanced_year_lysimeter_mae_mm':mean(errors.values()),'by_year_lysimeter_mae_mm':errors})
    return output


def develop():
    if (OUT/'freeze_manifest.json').exists(): raise ValueError('Cannot redevelop after freeze')
    prepare(consumed_only=True)
    soil=mapped_properties(json.loads((ROOT/'configs/profile_soil.json').read_text()))
    layered=[];reservoir=[];audits=[];failures=[]
    for year in (2016,2018):
        series,audit=load_year(year);audits.append(audit)
        for s in series:
            print(f"Development {year} {s['lys']} tube {s['tube']}",flush=True)
            arguments=(s['observations'],s['forcing'],s['planting'])
            rows,excluded=replay(*arguments,GRID,soil,irrigation_layer=s['inlet'])
            simple,simple_excluded=replay(*arguments,RESERVOIRS,soil,family='reservoir')
            if [(r['timestamp'],r['anchor_timestamp']) for r in rows]!=[(r['timestamp'],r['anchor_timestamp']) for r in simple]: raise ValueError('Unmatched development baselines')
            for collection in (rows,simple):
                for r in collection:r.update(year=year,lysimeter=s['lys'],tube=s['tube'])
            layered.extend(rows);reservoir.extend(simple)
            failures.extend({**r,'year':year,'lysimeter':s['lys'],'tube':s['tube']} for r in excluded)
    layer_scores=scores(layered,GRID); reservoir_scores=scores(reservoir,RESERVOIRS)
    best=min(range(len(GRID)),key=lambda i:layer_scores[i]['balanced_year_lysimeter_mae_mm'])
    simple_best=min(range(len(RESERVOIRS)),key=lambda i:reservoir_scores[i]['balanced_year_lysimeter_mae_mm'])
    # Equal year-by-lysimeter weights, bounded least squares in only two variables.
    counts=defaultdict(int)
    for r in layered: counts[(r['year'],r['lysimeter'])]+=1
    x=np.array([[r['supply_mm'],-r['potential_kc_eto_mm']] for r in layered])
    y=np.array([r['observed_storage_mm']-r['persistence_mm'] for r in layered])
    weights=np.array([1/counts[(r['year'],r['lysimeter'])] for r in layered])
    def loss(v):return float(np.sum(weights*(x@np.array(v)-y)**2))
    solution=np.linalg.lstsq(x*np.sqrt(weights)[:,None],y*np.sqrt(weights),rcond=None)[0]
    choices=[]
    if 0<=solution[0]<=1 and 0<=solution[1]<=2:choices.append(solution.tolist())
    for water in (0.,1.):
        demand=float(np.clip(np.sum(weights*x[:,1]*(y-water*x[:,0]))/np.sum(weights*x[:,1]**2),0,2))
        choices.append([water,demand])
    for demand in (0.,2.):
        water=float(np.clip(np.sum(weights*x[:,0]*(y-demand*x[:,1]))/np.sum(weights*x[:,0]**2),0,1))
        choices.append([water,demand])
    linear=min(choices,key=loss)
    model={'selected_layered':GRID[best],'selected_reservoir':RESERVOIRS[simple_best],
           'linear':{'water_factor':linear[0],'demand_factor':linear[1]},'default_layered':DEFAULT,
           'development_years':[2016,2018],'reserved_year':2013,
           'selection':'equal mean of year-by-lysimeter absolute storage MAEs; fixed soil properties',
           'direct_independent_tube_hydraulics':False}
    write('selected_model.json',model)
    write('development.json',{'status':'consumed_data_redevelopment','layered_candidates':layer_scores,
        'reservoir_candidates':reservoir_scores,'selected':model,'input_audits':audits,'exclusions':failures})
    compressed('development_traces.jsonl.gz',[{'family':'layered',**r} for r in layered]+[{'family':'reservoir',**r} for r in reservoir])
    print(json.dumps(model,indent=2),flush=True)


def freeze():
    if (OUT/'freeze_manifest.json').exists():raise ValueError('Freeze already exists')
    if not (OUT/'selected_model.json').exists():raise ValueError('Development must precede freeze')
    prepare(True)
    _,audit=load_year(2013,read_targets=False);write('reserved_forcing_preflight.json',audit)
    # Header/dictionary inspection is permitted; never iterate target rows here.
    for side in ('East','West'):
        w=load_workbook(ROOT/f'data/raw/profile_water/2013_{side}_Maize_Soil-water.xlsx',read_only=True,data_only=True)
        s=next(s for s in w if s.title.endswith('Soil VWC') and not s.title.startswith('Dic.'))
        if tuple(next(s.values)[:8])!=('Year','DOY','Date','Time','Depth in cm','Tube no.','VWC','Location'):raise ValueError('Reserved schema incompatible')
        w.close()
    names=['docs/PROFILE_WATER_RESERVATION.md','docs/PROFILE_WATER_PROTOCOL.md','configs/profile_soil.json',
           'src/hmaos/profile_water.py','src/hmaos/bushland_maize_sources.py','src/hmaos/reference_et.py',
           'src/hmaos/timed_water.py','src/hmaos/soil_water_repair.py','src/hmaos/crop_response.py',
           'src/hmaos/usda_maize.py','src/hmaos/sources.py','tools/run_profile_water.py','tests/test_profile_water.py',
           'results/profile_water/selected_model.json','results/profile_water/development.json',
           'results/profile_water/source_pins.json','results/profile_water/reserved_forcing_preflight.json']
    names+=list(json.loads((OUT/'source_pins.json').read_text()))
    write('freeze_manifest.json',{'status':'frozen_before_reserved_2013_numerical_targets_parsed',
        'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'hashes':{name:sha256(ROOT/name) for name in names}})
    print('All executable files, coefficients and sources frozen before reserved outcome parsing.')


def materialize(rows,method,index=None,model=None):
    output=[]
    for r in rows:
        if method=='persistence':prediction=r['persistence_mm'];layers=r['persistence_layers_mm']
        elif method=='linear_fitted':
            prediction=r['persistence_mm']+model['water_factor']*r['supply_mm']-model['demand_factor']*r['potential_kc_eto_mm'];layers=None
        else:
            prediction=r['predictions_mm'][index];layers=r['predicted_layers_mm'][index] if r['predicted_layers_mm'] is not None else None
        output.append({k:v for k,v in r.items() if k not in ('predictions_mm','predicted_layers_mm','et_mm','drainage_mm','max_residual_mm')} |
            {'method':method,'prediction_mm':prediction,'predicted_layers_mm':layers,
             'treatment':f"{r['lysimeter']}_{r['tube']}_{r['timestamp']}",
             'et_mm':r['et_mm'][index] if index is not None else None,
             'boundary_outflow_mm':r['drainage_mm'][index] if index is not None else None,
             'max_residual_mm':r['max_residual_mm'][index] if index is not None else None})
    return output


def metric(rows):
    if not rows:return {'targets':0,'mae_mm':None}
    error=[r['prediction_mm']-r['observed_storage_mm'] for r in rows]
    value={'targets':len(rows),'mae_mm':mean(map(abs,error)),'rmse_mm':float(np.sqrt(np.mean(np.square(error)))),
           'bias_mm':mean(error),'max_balance_residual_mm':max((r['max_residual_mm'] for r in rows if r['max_residual_mm'] is not None),default=None),
           'observed_anchor_above_saturation_cases':sum(r['anchor_above_literature_saturation'] for r in rows)}
    layered=[r for r in rows if r['predicted_layers_mm'] is not None]
    if layered:
        values=np.abs(np.array([r['predicted_layers_mm'] for r in layered])-np.array([r['observed_layers_mm'] for r in layered]))/200
        value['mean_layer_vwc_mae']=float(values.mean());value['depth_vwc_mae']={str(d):float(v) for d,v in zip(range(10,160,20),values.mean(axis=0))}
    return value


def evaluate():
    manifest=json.loads((OUT/'freeze_manifest.json').read_text())
    for name,digest in manifest['hashes'].items():
        if sha256(ROOT/name)!=digest:raise ValueError(f'Frozen file changed: {name}')
    model=json.loads((OUT/'selected_model.json').read_text());config=json.loads((ROOT/'configs/profile_soil.json').read_text())
    series,audit=load_year(2013); traces=[];failures=[]
    schedules=[('nominal',0,False,0,0.),('delay3',3,False,0,0.),('delay10',10,False,0,0.),
               ('open_loop',0,True,0,0.),('clock_minus_1h',0,False,-1,0.),
               ('fc_minus_0_02',0,False,0,-.02),('fc_plus_0_02',0,False,0,.02)]
    for s in series:
        for schedule,delay,open_loop,shift,fc_shift in schedules:
            print(f"Reserved 2013 {s['lys']} tube {s['tube']} {schedule}",flush=True)
            soil=mapped_properties(config,fc_shift)
            args=(s['observations'],s['forcing'],s['planting'])
            conditions={'delay':delay,'open_loop':open_loop,'clock_shift':shift}
            rows,excluded=replay(*args,[model['selected_layered'],DEFAULT],soil,irrigation_layer=s['inlet'],**conditions)
            simple,_=replay(*args,[model['selected_reservoir']],soil,family='reservoir',**conditions)
            if [(r['timestamp'],r['anchor_timestamp']) for r in rows]!=[(r['timestamp'],r['anchor_timestamp']) for r in simple]:raise ValueError('Unmatched test baselines')
            for collection in (rows,simple):
                for r in collection:r.update(year=2013,lysimeter=s['lys'],tube=s['tube'],schedule=schedule)
            for method,i in [('layered_selected',0),('layered_default',1),('persistence',None),('linear_fitted',None)]:
                traces+=materialize(rows,method,i,model['linear'])
            traces+=materialize(simple,'reservoir_fitted',0)
            failures.extend({**r,'year':2013,'lysimeter':s['lys'],'tube':s['tube'],'schedule':schedule} for r in excluded)
    results={}
    for schedule,*_ in schedules:
        groups={method:[r for r in traces if r['schedule']==schedule and r['method']==method]
                for method in ('layered_selected','layered_default','persistence','linear_fitted','reservoir_fitted')}
        primary=groups['layered_selected'];entry={'methods':{},'comparisons':{},'criterion_met':bool(primary)}
        for method,rows in groups.items():
            if {(r['tube'],r['lysimeter'],r['timestamp']) for r in rows}!={(r['tube'],r['lysimeter'],r['timestamp']) for r in primary}:raise ValueError('Unmatched metric targets')
            value=metric(rows)
            value['by_lysimeter']={lys:metric([r for r in rows if r['lysimeter']==lys]) for lys in ('NE','SE','NW','SW')}
            value['by_tube']={f'{lys}_{tube}':metric([r for r in rows if r['lysimeter']==lys and r['tube']==tube]) for lys,tube in sorted({(r['lysimeter'],r['tube']) for r in rows})}
            entry['methods'][method]=value
            if method!='layered_selected' and rows:
                improvement=1-metric(primary)['mae_mm']/value['mae_mm'] if value['mae_mm'] else 0.
                # Reuse the bootstrap function's legacy field name only in memory.
                # Saved targets and all scores remain explicitly absolute storage.
                interval=paired_interval([{**r,'observed_deficit_mm':r['observed_storage_mm']} for r in primary],
                                         [{**r,'observed_deficit_mm':r['observed_storage_mm']} for r in rows])
                passed=improvement>=.10 and interval[0]>0
                entry['comparisons'][method]={'relative_mae_improvement':improvement,'baseline_minus_selected_interval_mm':interval,'criterion_met':passed}
                entry['criterion_met'] &= passed
        results[schedule]=entry
    write('report.json',{'status':'reserved_same_farm_earlier_year_profile_storage_test','test_year':2013,
        'development_years':[2016,2018],'external_farms':0,'total_farms':1,'selected_model':model,
        'profile_depth_cm':160,'primary_target':'absolute_neutron_profile_storage_mm',
        'results':results,'input_audit':audit,'excluded_predictions':failures,
        'primary_criterion_met':results['nominal']['criterion_met'],
        'direct_independent_tube_hydraulics':False,'historical_arrival_known':False,
        'crop_response_validated':False,'hmaos_intervention_effect_measured':False,'q1_readiness_established':False})
    compressed('predictions.jsonl.gz',traces)
    print(json.dumps({'nominal':results['nominal']['methods'],'trace_count':len(traces),'criterion':results['nominal']['criterion_met']},indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('prepare','develop','freeze','evaluate'))
    stage=parser.parse_args().stage
    {'prepare':prepare,'develop':develop,'freeze':freeze,'evaluate':evaluate}[stage]()
