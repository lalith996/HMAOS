"""Unchanged model transfer, metadata eligibility, and optional reserved scoring."""
import argparse
from collections import defaultdict
from datetime import datetime, date, timedelta
import gzip
import hashlib
import json
from pathlib import Path
from statistics import mean
import subprocess
from urllib.request import urlopen

import numpy as np
from openpyxl import load_workbook
from hmaos.bushland_maize_sources import water_inputs
from hmaos.profile_weather import station_weather
from hmaos.profile_metadata import soil_clock_preflight
from hmaos.profile_water import mapped_properties, profiles, replay
from hmaos.soil_water_repair import paired_interval
from hmaos.sources import sha256

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/profile_water_1994'


def write(name,value):
    (OUT/name).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')


def compressed(name,rows):
    with (OUT/name).open('wb') as file:
        with gzip.GzipFile(filename='',mode='wb',fileobj=file,mtime=0) as z:
            z.write(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows).encode())


def prepare(include_targets=False, consumed_only=False):
    pins=json.loads((OUT/'source_pins.json').read_text())
    for name,pin in pins.items():
        if consumed_only and '1994' in name: continue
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
    pins=json.loads((OUT/'source_pins.json').read_text())
    def path(fragment):
        matches=[ROOT/n for n in pins if str(year) in n and fragment in n]
        if len(matches)!=1:raise ValueError('Ambiguous source file')
        return matches[0]
    directory=path('East_Maize_Soil-water').parent
    return directory,path('15-min_weather'),path('Maize_water_balance'),{side:path(side+'_Maize_Calendar') for side in ('East','West')}


def load_year(year,read_targets=True):
    directory,weather_path,balance_path,calendars=paths(year)
    weather,wa=station_weather(weather_path,year)
    # Check source order explicitly: night cloud carry must only use past records.
    w=load_workbook(weather_path,read_only=True,data_only=True)
    weather_sheet=next(s for s in w if s.title in (f'{year} 15-min weather',f'{year} 15-minute weather'))
    stamps=[r[0] for r in weather_sheet.iter_rows(min_row=2,values_only=True) if isinstance(r[0],datetime)]
    w.close()
    if any(b<=a for a,b in zip(stamps,stamps[1:])): raise ValueError('Weather not chronological')
    water,ba=water_inputs(balance_path,year)
    series=[];audit={'year':year,'weather':wa,'water':ba,'sides':{}}
    for side,path in calendars.items():
        planting_by_lys,notes=calendar_1994(path,side)
        info={'planting_by_lysimeter':{k:v.isoformat() for k,v in planting_by_lys.items()},'calendar_notes':notes}
        if read_targets and side=='East':
            # Metadata establishes no Time column; do not read VWC or invent times.
            info['soil']={'accepted_profiles':0,'candidate_profiles':None,
                'exclusions':{'whole_side_excluded_missing_clock_column':True},
                'numerical_water_targets_read':False}
        elif read_targets:
            obs,sa=profiles(directory/f'{year}_{side}_Maize_Soil-water.xlsx',year,min(planting_by_lys.values()))
            info['soil']=sa
            for (lys,tube),targets in sorted(obs.items()):
                planting=planting_by_lys[lys]
                targets=[r for r in targets if datetime.fromisoformat(r['timestamp']).date()>=planting]
                forcing={stamp:{**v,'eto_mm':weather.get(stamp)} for stamp,v in water[lys].items()}
                series.append({'year':year,'lys':lys,'tube':tube,'planting':planting,
                    'observations':targets,'forcing':forcing,'inlet':0})
        audit['sides'][side]=info
    return series,audit


def calendar_1994(path,side):
    w=load_workbook(path,read_only=True,data_only=True)
    sheet=next(s for s in w if not s.title.startswith('Dic.'))
    header=next(sheet.values);doy=header.index('DOY')
    activity=next(i for i,v in enumerate(header) if str(v).upper()=='ACTION/ACTIVITY')
    dates=defaultdict(set);notes=[]
    fields=('NE','SE') if side=='East' else ('NW','SW')
    for r in sheet.iter_rows(min_row=2,values_only=True):
        if not isinstance(r[0],datetime):continue
        text=str(r[activity]);day=r[0].date()
        try: consistent=day==date(1994,1,1)+timedelta(days=int(str(r[doy]).strip())-1)
        except (TypeError,ValueError):consistent=False
        if text.lower().startswith('planted') and 'lysimeter' in text.lower():
            if not consistent:raise ValueError('Planting date/DOY conflict')
            for lys in fields:
                if lys in text.upper() or text.lower().strip()=='planted lysimeters':dates[lys].add(day)
        if not consistent or any(k in text.lower() for k in ('plant','drain','water','radiation','irrig')):
            notes.append({'date':day.isoformat(),'date_matches_doy':consistent,'text':text})
    w.close()
    if any(len(dates[lys])!=1 for lys in fields):raise ValueError('Unique actual lysimeter planting required')
    return {lys:next(iter(dates[lys])) for lys in fields},notes


def preflight():
    """Audit source eligibility; this stage never evaluates numeric soil targets."""
    prepare(True)
    _,audit=load_year(1994,read_targets=False)
    for side in ('East','West'):
        path=ROOT/f'data/raw/profile_water_1994/1994_{side}_Maize_Soil-water.xlsx'
        audit['sides'][side].update(soil_clock_preflight(path))
    eligible=bool(audit['weather'].get('valid_station_intervals',0)) and bool(
        audit['sides']['West']['metadata_rows_with_clock'])
    audit.update(status='metadata_preflight_passed' if eligible else 'blocked_before_numeric_outcome_access',
                 primary_timestamp_test_eligible=eligible,
                 numeric_water_targets_read=False, independent_test_farms=0,
                 accuracy_evaluation_performed=False)
    write('reserved_forcing_preflight.json',audit)
    print(json.dumps({'status':audit['status'], 'eligible':eligible,
        'weather_intervals':audit['weather'].get('valid_station_intervals',0),
        'recorded_soil_clock_rows':{s:v['metadata_rows_with_clock'] for s,v in audit['sides'].items()},
        'numeric_water_targets_read':False},indent=2))
    return audit


def freeze():
    if (OUT/'freeze_manifest.json').exists():raise ValueError('Freeze already exists')
    if not (OUT/'selected_model.json').exists():raise ValueError('Development must precede freeze')
    audit=preflight()
    if not audit['primary_timestamp_test_eligible']:
        raise ValueError('Reserved data fail metadata eligibility; no numerical soil-water targets accessed')
    names=['docs/PROFILE_WATER_SECOND_RESERVATION.md','docs/PROFILE_WATER_SECOND_PROTOCOL.md','docs/PROFILE_WATER_PROTOCOL.md','configs/profile_soil.json',
           'src/hmaos/profile_water.py','src/hmaos/bushland_maize_sources.py','src/hmaos/reference_et.py',
           'src/hmaos/timed_water.py','src/hmaos/soil_water_repair.py','src/hmaos/crop_response.py',
           'src/hmaos/usda_maize.py','src/hmaos/sources.py','tools/run_profile_water_1994.py','src/hmaos/profile_weather.py','tests/test_profile_water.py','tests/test_profile_weather.py','src/hmaos/profile_metadata.py','tests/test_profile_metadata.py',
           'results/profile_water_1994/selected_model.json','results/profile_water_1994/development.json',
           'results/profile_water_1994/source_pins.json','results/profile_water_1994/reserved_forcing_preflight.json']
    names+=list(json.loads((OUT/'source_pins.json').read_text()))
    write('freeze_manifest.json',{'status':'frozen_before_reserved_1994_numerical_targets_parsed',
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
    series,audit=load_year(1994); traces=[];failures=[]
    schedules=[('nominal',0,False,0,0.),('delay3',3,False,0,0.),('delay10',10,False,0,0.),
               ('open_loop',0,True,0,0.),('clock_minus_1h',0,False,-1,0.),
               ('fc_minus_0_02',0,False,0,-.02),('fc_plus_0_02',0,False,0,.02)]
    for s in series:
        for schedule,delay,open_loop,shift,fc_shift in schedules:
            print(f"Reserved 1994 {s['lys']} tube {s['tube']} {schedule}",flush=True)
            soil=mapped_properties(config,fc_shift)
            args=(s['observations'],s['forcing'],s['planting'])
            conditions={'delay':delay,'open_loop':open_loop,'clock_shift':shift}
            rows,excluded=replay(*args,[model['selected_layered'],DEFAULT],soil,irrigation_layer=s['inlet'],**conditions)
            simple,_=replay(*args,[model['selected_reservoir']],soil,family='reservoir',**conditions)
            if [(r['timestamp'],r['anchor_timestamp']) for r in rows]!=[(r['timestamp'],r['anchor_timestamp']) for r in simple]:raise ValueError('Unmatched test baselines')
            for collection in (rows,simple):
                for r in collection:r.update(year=1994,lysimeter=s['lys'],tube=s['tube'],schedule=schedule)
            for method,i in [('layered_selected',0),('layered_default',1),('persistence',None),('linear_fitted',None)]:
                traces+=materialize(rows,method,i,model['linear'])
            traces+=materialize(simple,'reservoir_fitted',0)
            failures.extend({**r,'year':1994,'lysimeter':s['lys'],'tube':s['tube'],'schedule':schedule} for r in excluded)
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
    write('report.json',{'status':'reserved_same_farm_earlier_year_profile_storage_test','test_year':1994,
        'development_years':[2016,2018],'external_farms':0,'total_farms':1,'selected_model':model,
        'profile_depth_cm':160,'primary_target':'absolute_neutron_profile_storage_mm',
        'results':results,'input_audit':audit,'excluded_predictions':failures,
        'primary_criterion_met':results['nominal']['criterion_met'],
        'direct_independent_tube_hydraulics':False,'historical_arrival_known':False,
        'crop_response_validated':False,'hmaos_intervention_effect_measured':False,'q1_readiness_established':False})
    compressed('predictions.jsonl.gz',traces)
    print(json.dumps({'nominal':results['nominal']['methods'],'trace_count':len(traces),'criterion':results['nominal']['criterion_met']},indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('prepare','preflight','freeze','evaluate'))
    stage=parser.parse_args().stage
    {'prepare':prepare,'preflight':preflight,'freeze':freeze,'evaluate':evaluate}[stage]()
