"""Frozen-coefficient external maize evaluation; no fit command exists."""
import argparse
from collections import defaultdict
from datetime import datetime,timedelta
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import mean
import subprocess
from urllib.request import urlopen

from hmaos.bushland_maize_sources import calendar,station_weather,water_inputs,soil_targets
from hmaos.soil_water_repair import Parameters,paired_interval
from hmaos.timed_water import replay_at_times
from hmaos.sources import sha256

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/bushland_maize'
RAW=ROOT/'data/raw/bushland_maize'


def prepare():
    pins=json.loads((OUT/'source_pins.json').read_text())
    for name,pin in pins.items():
        path=RAW/name
        if not path.exists():
            with urlopen(pin['download_url'],timeout=50) as response:body=response.read()
            if hashlib.sha256(body).hexdigest()!=pin['sha256']:raise ValueError('Pinned download changed')
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(body)
        if sha256(path)!=pin['sha256']:raise ValueError(f'Cached input changed: {name}')
    print('Fourteen pinned sources verified; no refitting.')


def freeze():
    if (OUT/'freeze_manifest.json').exists():raise ValueError('External freeze already exists')
    prepare()
    paths=['docs/EXTERNAL_MAIZE_RESERVATION.md','docs/EXTERNAL_MAIZE_PROTOCOL.md',
           'src/hmaos/timed_water.py','src/hmaos/reference_et.py','src/hmaos/bushland_maize_sources.py',
           'src/hmaos/soil_water_repair.py','src/hmaos/crop_response.py','src/hmaos/usda_maize.py','src/hmaos/sources.py',
           'tools/run_external_maize.py','tests/test_timed_water.py',
           'results/soil_water_repair/frozen_model.json','results/bushland_maize/source_pins.json']
    paths.extend('data/raw/bushland_maize/'+name for name in json.loads((OUT/'source_pins.json').read_text()))
    manifest={'status':'frozen_before_raw_maize_soil_targets_parsed','commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
              'test_years':[2016,2018],'hashes':{p:sha256(ROOT/p) for p in paths}}
    (OUT/'freeze_manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print('Frozen external protocol, clock-aware calculation and unchanged coefficients before target parsing.')


def metrics(rows):
    if not rows:return {'targets':0,'mae_mm':None,'rmse_mm':None,'bias_mm':None}
    errors=[r['prediction_mm']-r['observed_deficit_mm'] for r in rows]
    return {'targets':len(rows),'mae_mm':mean(map(abs,errors)),'rmse_mm':math.sqrt(mean(e*e for e in errors)),
            'bias_mm':mean(errors),'max_mass_residual_mm':max((r['max_mass_residual_mm'] for r in rows if r['max_mass_residual_mm'] is not None),default=None)}


def summarize(traces,selected):
    groups=defaultdict(list)
    for r in traces:groups[(r['year'],r['schedule'],r['method'])].append(r)
    results={}
    for year in (2016,2018):
        results[str(year)]={}
        for schedule in ('nominal','delay3','open_loop','clock_minus_1h'):
            primary=groups[(year,schedule,selected)]
            entry={'methods':{},'comparisons':{},'criterion_met':bool(primary)}
            for method in ('single_fitted','single_default','linear_fitted','dual','persistence'):
                rows=groups[(year,schedule,method)]
                keys={(r['treatment'],r['timestamp']) for r in rows}
                if keys!={(r['treatment'],r['timestamp']) for r in primary}:raise ValueError('Unmatched external target sets')
                m=metrics(rows)
                m['by_lysimeter']={lys:metrics([r for r in rows if r['lysimeter']==lys]) for lys in ('NE','SE','NW','SW')}
                m['by_tube']={f"{lys}_{tube}":metrics([r for r in rows if r['lysimeter']==lys and r['tube']==tube])
                             for lys,tube in sorted({(r['lysimeter'],r['tube']) for r in rows})}
                entry['methods'][method]=m
                if method!=selected:
                    improvement=1-metrics(primary)['mae_mm']/m['mae_mm'] if primary and m['mae_mm'] else None
                    # Preserve exact target identity if a tube was read twice on a day;
                    # calendar resampling still groups all profiles by actual date.
                    aligned_primary=[{**r,'treatment':(r['treatment'],r['timestamp'])} for r in primary]
                    aligned_baseline=[{**r,'treatment':(r['treatment'],r['timestamp'])} for r in rows]
                    interval=paired_interval(aligned_primary,aligned_baseline) if primary else None
                    passed=improvement is not None and improvement>=.10 and interval[0]>0
                    entry['comparisons'][method]={'relative_mae_improvement':improvement,
                        'baseline_minus_selected_95pct_calendar_block_interval_mm':interval,'criterion_met':passed}
                    entry['criterion_met'] &= passed
            results[str(year)][schedule]=entry
    return results


def evaluate():
    manifest=json.loads((OUT/'freeze_manifest.json').read_text())
    for name,expected in manifest['hashes'].items():
        if sha256(ROOT/name)!=expected:raise ValueError(f'Frozen external file changed: {name}')
    model=json.loads((ROOT/'results/soil_water_repair/frozen_model.json').read_text())
    methods={'single_fitted':(Parameters(**model['single_parameters']),'single',None),
             'single_default':(Parameters(**model['default_parameters']),'single',None),
             'linear_fitted':(Parameters(**model['default_parameters']),'linear',model['linear_coefficients']),
             'dual':(Parameters(**model['dual_parameters']),'dual',None)}
    traces=[];audits=[];excluded=[]
    for year in (2016,2018):
        weather,weather_audit=station_weather(RAW/f'{year}_15-min_weather_SWMRU_CPRL_1.xlsx',year)
        water,water_audit=water_inputs(RAW/f'{year}_Maize_water_balance.xlsx',year)
        year_audit={'year':year,'weather':weather_audit,'water':water_audit,'sides':{}}
        for side in ('East','West'):
            cal_name=f'{year}_{side}_Maize_Calendar'+('_0' if (year,side)!=(2018,'West') else '')+'.xlsx'
            planting,notes=calendar(RAW/cal_name,year)
            observations,soil_audit=soil_targets(RAW/f'{year}_{side}_Maize_Soil-water.xlsx',year,planting)
            year_audit['sides'][side]={'planting_date':planting.isoformat(),'soil':soil_audit,'calendar_notes':notes}
            for (lys,tube),targets in sorted(observations.items()):
                forcing={stamp:{**values,'eto_mm':weather.get(stamp)} for stamp,values in water[lys].items()}
                for schedule,delay,open_loop,clock_shift in [('nominal',0,False,0),('delay3',3,False,0),('open_loop',0,True,0),('clock_minus_1h',0,False,-1)]:
                    actual=[{**r,'timestamp':(datetime.fromisoformat(r['timestamp'])+timedelta(hours=clock_shift)).isoformat()} for r in targets]
                    shared=None
                    for method,(params,kind,linear) in methods.items():
                        rows,failures=replay_at_times(actual,forcing,planting,params,kind=kind,linear=linear,extra_delay=delay,open_loop=open_loop)
                        for r in rows:r.update(year=year,lysimeter=lys,tube=tube,treatment={'NE':0,'SE':100,'NW':200,'SW':300}[lys]+tube,
                                             method=method,schedule=schedule,soil_clock_offset_hours=clock_shift)
                        keys=[(r['timestamp'],r['observation_timestamp'],r['observation_arrival_timestamp']) for r in rows]
                        if shared is not None and keys!=shared:raise ValueError('Methods have different observation release or eligibility')
                        shared=keys;traces.extend(rows)
                        if method=='single_fitted':
                            excluded.extend({**r,'year':year,'lysimeter':lys,'tube':tube,'schedule':schedule} for r in failures)
                            for r in rows:
                                persistent={**r,'method':'persistence','prediction_mm':r['persistence_mm'],
                                            'max_mass_residual_mm':None,'above_capacity_initialization':False}
                                for k in ('cumulative_effective_supply_mm','cumulative_model_et_mm','cumulative_model_drainage_mm','surface_store_at_anchor_assumed_mm'):
                                    persistent[k]=None
                                traces.append(persistent)
        audits.append(year_audit)
    results=summarize(traces,model['selected_method'])
    report={'status':'frozen_coefficient_timestamp_supported_different_site_maize_test','site':'Bushland Texas',
            'development_site':'LIRF Colorado','development_years':[2011,2012,2013],'test_years':[2016,2018],
            'selected_method':model['selected_method'],'model_sha256':sha256(ROOT/'results/soil_water_repair/frozen_model.json'),
            'freeze_manifest_sha256':sha256(OUT/'freeze_manifest.json'),'results':results,'input_audits':audits,
            'excluded_predictions':excluded,'external_farms':1,'lysimeters':4,'schedules':['nominal','delay3','open_loop','clock_minus_1h'],
            'primary_nominal_criterion_met_both_years':all(results[str(y)]['nominal']['criterion_met'] for y in (2016,2018)),
            'independently_measured_profile_field_capacity':False,'historical_arrival_times_available':False,
            'crop_response_validated':False,'hmaos_intervention_effect_measured':False,'q1_submission_readiness_established':False,
            'limitations':['One external farm, adjacent lysimeters/tubes; no independent farm-level effect.',
             'Exact measurement clocks are present, but soil-clock timezone is assumed; prespecified one-hour sensitivity retained.',
             'Quarter-hour floor alignment differs from exact measurement time by up to 15 minutes.',
             '0–105 cm partial-layer integration and field-capacity reference 0.33 are declared approximations.',
             'All coefficients frozen on Colorado, but quarter-hour integration is a prespecified new discretization.',
             'Observed weather/management through the issue time are retrospective conditional forcings, not prior weather forecasts.',
             'Source weather is QA checked and gap filled by its authors; input gaps in this project are not changed to zero.',
             'No harvest/policy/GenAI/agent-necessity benefit is inferred; prior Texas sunflower failure remains unchanged.']}
    (OUT/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    raw=''.join(json.dumps(r,sort_keys=True)+'\n' for r in traces).encode()
    with (OUT/'predictions.jsonl.gz').open('wb') as handle:
        with gzip.GzipFile(filename='',mode='wb',fileobj=handle,mtime=0) as compressed:compressed.write(raw)
    print(json.dumps({'primary_nominal_criterion_met_both_years':report['primary_nominal_criterion_met_both_years'],
        'by_year':{y:{s:{m:v['mae_mm'] for m,v in e['methods'].items()} for s,e in r.items()} for y,r in results.items()},
        'trace_count':len(traces),'excluded_prediction_count':len(excluded)},indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('prepare','freeze','evaluate'))
    {'prepare':prepare,'freeze':freeze,'evaluate':evaluate}[parser.parse_args().stage]()
