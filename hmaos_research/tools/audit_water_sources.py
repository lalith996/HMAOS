"""Document consumed-source ambiguities without changing any frozen model."""
from collections import Counter,defaultdict
from datetime import date,datetime,timedelta
import json
from pathlib import Path
from statistics import mean
import hashlib
from urllib.request import urlopen

from openpyxl import load_workbook
from hmaos.soil_water_repair import Parameters,step
from hmaos.sources import sha256
from run_soil_water_repair import experiment,development

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/water_source_audit';OUT.mkdir(parents=True,exist_ok=True)
methodology=ROOT/'data/raw/crop_repair/LIRF_Methodology.pdf'
if not methodology.exists():
    with urlopen('https://ndownloader.figshare.com/files/44334608',timeout=50) as response:
        body=response.read()
    if hashlib.md5(body).hexdigest()!='d90a9d2bef4ec5bb97ff1c84a4691262':
        raise ValueError('Pinned methodology PDF changed')
    methodology.parent.mkdir(parents=True,exist_ok=True);methodology.write_bytes(body)
if hashlib.md5(methodology.read_bytes()).hexdigest()!='d90a9d2bef4ec5bb97ff1c84a4691262':
    raise ValueError('Cached methodology PDF changed')
groups,_=development()
audit=[]
for year in (2009,2010,2011):
    directory=ROOT/('data/raw/crop_repair' if year==2011 else 'data/raw/soil_water_repair')
    maize=directory/f'maize{year}.xlsx';weather=directory/f'weather{year}.xlsx'
    new,source_audit=experiment(year,maize,weather)
    groups.update(new)
    w=load_workbook(weather,read_only=True,data_only=True)
    header=next(w['Daily'].iter_rows(min_row=4,max_row=4,values_only=True))
    corrected_col=header.index('Precip');raw_col=header.index('DlyRain')
    weather_rain={r[0].date():r[corrected_col] for r in w['Daily'].values if isinstance(r[0],datetime)}
    raw_gauge_rain={r[0].date():r[raw_col] for r in w['Daily'].values if isinstance(r[0],datetime)};w.close()
    w=load_workbook(maize,read_only=False,data_only=False)
    counts=Counter();exceptions=[];comments=[];crop_events=[]
    for row in w['Tmnt1']:
        if not isinstance(row[0].value,(int,float)):continue
        day=date(year,1,1)+timedelta(days=int(row[0].value)-1)
        if not new or day.isoformat()<min(r['date'] for v in new.values() for r in v) or day.isoformat()>max(r['date'] for v in new.values() for r in v):continue
        field=row[1].value;independent=weather_rain.get(day)
        counts['field_precip_days']+=1
        if field is None:
            counts['blank_field_precip_days']+=1
            raw_gauge=raw_gauge_rain.get(day)
            if isinstance(raw_gauge,(int,float)):
                if raw_gauge==0:counts['blank_with_raw_weather_gauge_explicit_zero']+=1
                elif raw_gauge>0:counts['blank_with_raw_weather_gauge_positive']+=1
            else:counts['blank_with_raw_weather_gauge_missing']+=1
            if isinstance(independent,(int,float)):
                if independent==0:counts['blank_with_weather_explicit_zero']+=1
                elif independent>0:
                    counts['blank_with_weather_positive_precip']+=1
                    exceptions.append({'date':day.isoformat(),'weather_daily_precip_mm':independent})
            else:counts['blank_with_weather_missing_or_invalid']+=1
    for s in w:
        if not (s.title.startswith('Tmnt') or s.title=='CropLog'):continue
        for row in s:
            for cell in row:
                if cell.comment:
                    text=cell.comment.text
                    if any(x in text.lower() for x in ('morning','before','after','rain','irrig','missing','blank','zero')):
                        comments.append({'sheet':s.title,'cell':cell.coordinate,'text':text})
    for row in w['CropLog'].values:
        if isinstance(row[0],datetime) and any('irrig' in str(x).lower() for x in row[1:] if x is not None):
            crop_events.append({'date':row[0].date().isoformat(),'note':' | '.join(str(x) for x in row[1:] if x is not None)})
    w.close()
    audit.append({'year':year,'workbook_sha256':sha256(maize),'weather_sha256':sha256(weather),
                  'precipitation_crosscheck':dict(counts),'blank_field_precip_with_positive_weather':exceptions,
                  'cell_comments':comments,'irrigation_crop_log_notes':crop_events,
                  'crop_log_complete_irrigation_ledger':False,'blank_irrigation_is_source_confirmed_zero':False,
                  'exact_soil_measurement_clock_available':False})

model=json.loads((ROOT/'results/soil_water_repair/frozen_model.json').read_text())
methods={'single_fitted':(Parameters(**model['single_parameters']),'single',None),
         'dual':(Parameters(**model['dual_parameters']),'dual',None),
         'single_default':(Parameters(**model['default_parameters']),'single',None),
         'linear_fitted':(Parameters(**model['default_parameters']),'linear',model['linear_coefficients'])}
traces=[]
for (year,treatment),days in sorted(groups.items()):
    measured=[i for i,r in enumerate(days) if r['observed_deficit_mm'] is not None and r['observed_deficit_mm']>=0]
    for timing in ('start_of_day','end_of_day'):
        for index in measured[1:]:
            anchor=max(i for i in measured if i<index)
            for method,(params,kind,linear) in methods.items():
                deficit=min(params.capacity_mm,days[anchor]['observed_deficit_mm']);store=0.
                span=days[anchor:index] if timing=='start_of_day' else days[anchor+1:index+1]
                for source in span:
                    result=step(deficit,store,source,params,kind,linear)
                    deficit=result['deficit_mm'];store=result['evaporation_store_mm']
                traces.append({'year':year,'treatment':treatment,'date':days[index]['date'],'timing':timing,'method':method,
                               'prediction_mm':deficit,'observed_deficit_mm':days[index]['observed_deficit_mm'],
                               'persistence_mm':days[anchor]['observed_deficit_mm'],'last_observation_date':days[anchor]['date']})
summary={}
for year in sorted({r['year'] for r in traces}):
    summary[str(year)]={}
    for timing in ('start_of_day','end_of_day'):
        rows=[r for r in traces if r['year']==year and r['timing']==timing]
        summary[str(year)][timing]={'targets':len(rows)//len(methods),
              'mae_mm':{m:mean(abs(r['prediction_mm']-r['observed_deficit_mm']) for r in rows if r['method']==m) for m in methods},
              'persistence_mae_mm':mean(abs(r['persistence_mm']-r['observed_deficit_mm']) for r in rows)}
report={'status':'post_test_consumed_source_quality_audit_and_timing_sensitivity',
        'no_model_refit':True,'prior_frozen_reports_changed':False,'source_audits':audit,'timing_sensitivity':summary,
        'methodology_pdf_sha256':sha256(ROOT/'data/raw/crop_repair/LIRF_Methodology.pdf'),
        'findings':['The field methodology says soil readings occurred before and/or after irrigation, but does not give exact clocks.',
                    'CropLog is a miscellaneous operations log, not a documented complete irrigation ledger.',
                    'A 2009 rain comment describes cross-date aggregation and runoff estimated from SWC; forcing is not uniformly raw independent gauge rain.',
                    'Weather raw-gauge precipitation can corroborate some field blanks; corrected weather precip also uses blank event cells. Neither proves zero irrigation or identical field rain.',
                    'Timing sensitivity on consumed data is exploratory, not a new untouched test or clock-time confirmation.']}
(OUT/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
(OUT/'timing_predictions.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in traces))
print(json.dumps({'precipitation_crosschecks':[{r['year']:r['precipitation_crosscheck']} for r in audit],
                  'timing_sensitivity':summary},indent=2))
