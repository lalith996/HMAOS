"""Observed Bushland maize inputs; target VWC is parsed only during evaluation."""
from collections import defaultdict,Counter
from datetime import date,datetime,time,timedelta
import math
from pathlib import Path
from openpyxl import load_workbook
from .reference_et import hourly_eto

REFERENCE_CAPACITY_VWC=.33  # Declared reference, not a field-specific calibration.
DEPTH_WEIGHTS_MM={10:200.,30:200.,50:200.,70:200.,90:200.,110:50.}


def numeric(v):
    try:
        x=float(v)
        return x if math.isfinite(x) else None
    except (TypeError,ValueError):return None


def read_clock(v):
    if isinstance(v,datetime):return v.time()
    if isinstance(v,time):return v
    if isinstance(v,str):
        try:return time.fromisoformat(v.strip())
        except ValueError:return None
    if isinstance(v,(int,float)) and 0<=v<1:
        seconds=round(v*86400)
        if seconds<86400:return (datetime(2000,1,1)+timedelta(seconds=seconds)).time()
    return None


def calendar(path,year):
    w=load_workbook(path,read_only=True,data_only=True)
    sheet=next(s for s in w if not s.title.startswith('Dic.'))
    planting=[];notes=[]
    for r in sheet.iter_rows(min_row=2,values_only=True):
        if not isinstance(r[0],datetime):continue
        text=' '.join(str(x) for x in r[2:] if x is not None)
        if text.lower().startswith('planted '):planting.append(r[0].date())
        if 'drain' in text.lower() or 'hand water' in text.lower():notes.append({'date':r[0].date().isoformat(),'text':text})
    w.close()
    if len(set(planting))!=1:raise ValueError('Unique actual planting event required')
    return planting[0],notes


def station_weather(path,year):
    w=load_workbook(path,read_only=True,data_only=True)
    sheet=w[f'{year} 15-min weather']
    header=next(sheet.values)
    expected=('Date time','Solar irradiance in W/m2','RH in %','Air temperature in °C','Wind speed in m/s','Air pressure in kPa')
    if any(k not in header for k in expected):raise ValueError('Station schema changed')
    cols=[header.index(k) for k in expected[1:]]
    out={};counts=Counter();cloud=.75
    for r in sheet.iter_rows(min_row=2,values_only=True):
        end=r[0]
        if not isinstance(end,datetime):continue
        if end in out:raise ValueError('Duplicate station interval')
        vals=[numeric(r[i]) for i in cols]
        if any(v is None for v in vals):
            out[end]=None;counts['missing_station_intervals']+=1;continue
        if vals[0]<0:
            counts['negative_solar_clipped_to_physical_zero']+=1;vals[0]=0.
        try:result=hourly_eto(end,*vals,cloud_ratio=cloud)
        except ValueError:
            out[end]=None;counts['invalid_station_intervals']+=1;continue
        cloud=result['next_cloud_ratio']
        out[end]=result['eto_mm'];counts['valid_station_intervals']+=1
    w.close()
    return out,dict(counts)


def water_inputs(path,year):
    w=load_workbook(path,read_only=True,data_only=True)
    sheet=w[f'{year} Maize 15-min WBal'];header=next(sheet.values)
    indexes={lys:{name:next(i for i,k in enumerate(header) if str(k).lower()==f'{lys} {name} in mm'.lower())
                   for name in ('precip','irrig')} for lys in ('NE','SE','NW','SW')}
    water={lys:{} for lys in indexes};counts={lys:Counter() for lys in indexes}
    for r in sheet.iter_rows(min_row=2,values_only=True):
        if numeric(r[0])!=year or numeric(r[1]) is None:continue
        minutes=round((float(r[1])-1)*1440/15)*15
        end=datetime(year,1,1)+timedelta(minutes=minutes)
        for lys,cols in indexes.items():
            if end in water[lys]:raise ValueError('Duplicate water interval')
            rain,irrig=[numeric(r[cols[k]]) for k in ('precip','irrig')]
            for label,v in (('rain',rain),('irrigation',irrig)):
                counts[lys][f'{label}_explicit_zero']+=v==0
                counts[lys][f'{label}_missing_or_invalid']+=v is None or v<0
            water[lys][end]={'rain_mm':rain if rain is not None and rain>=0 else None,
                             'irrigation_mm':irrig if irrig is not None and irrig>=0 else None}
    # Independent consistency check within the two published aggregation tables.
    daily=w[f'{year} Maize Daily WBal'];header=next(daily.values)
    check=[]
    for r in daily.iter_rows(min_row=2,values_only=True):
        if numeric(r[0])!=year or numeric(r[1]) is None:continue
        day=date(year,1,1)+timedelta(days=int(r[1])-1)
        for lys in water:
            for name,daily_name,key in (('rain','precip','rain_mm'),('irrigation','irrig.','irrigation_mm')):
                col=next(i for i,k in enumerate(header) if str(k).lower()==f'{lys} {daily_name} in mm'.lower())
                value=numeric(r[col])
                ends=[datetime.combine(day,time())+timedelta(minutes=15*i) for i in range(1,97)]
                span=[water[lys].get(t,{}).get(key) for t in ends]
                if value is not None and all(v is not None for v in span):
                    check.append({'lysimeter':lys,'date':day.isoformat(),'variable':name,'absolute_daily_minus_subdaily_mm':abs(value-sum(span))})
    w.close()
    audit={'interval_counts':{k:dict(v) for k,v in counts.items()},'matched_daily_aggregation_checks':len(check),
           'max_daily_aggregation_difference_mm':max((r['absolute_daily_minus_subdaily_mm'] for r in check),default=None),
           'aggregation_disagreements_over_0_01mm':[r for r in check if r['absolute_daily_minus_subdaily_mm']>.01]}
    return water,audit


def soil_targets(path,year,planting):
    """Use 0–105 cm tube profiles; never read source modelled/summary storage."""
    w=load_workbook(path,read_only=True,data_only=True)
    sheet=next(s for s in w if s.title.endswith('Soil VWC') and not s.title.startswith('Dic.'))
    if tuple(next(sheet.values)[:8])!=('Year','DOY','Date','Time','Depth in cm','Tube no.','VWC','Location'):
        raise ValueError('Raw calibrated VWC schema changed')
    profiles=defaultdict(dict);conflicts=set();reasons=Counter()
    for r in sheet.iter_rows(min_row=2,values_only=True):
        if not isinstance(r[2],datetime) or numeric(r[5]) is None or numeric(r[4]) is None:continue
        location=str(r[7]).strip()
        if 'lys' not in location.lower():continue
        lys=location[:2].upper();tube=int(r[5]);depth=int(r[4]);day=r[2].date()
        if lys not in ('NE','SE','NW','SW') or float(r[5])!=tube:raise ValueError('Invalid lysimeter/tube label')
        if float(r[4])!=depth or not planting<=day<date(year,11,1) or depth not in DEPTH_WEIGHTS_MM:continue
        clock=read_clock(r[3]);value=numeric(r[6])
        key=(lys,tube,day,clock)
        if depth in profiles[key]:
            if profiles[key][depth] != value:conflicts.add(key)
            else:reasons['identical_duplicate_depth_rows']+=1
            continue
        profiles[key][depth]=value if value is not None and 0<=value<1 else None
    output=defaultdict(list)
    for (lys,tube,day,clock),profile in sorted(profiles.items(),key=lambda item:str(item[0])):
        if clock is None:
            reasons['missing_measurement_clock']+=1;continue
        if (lys,tube,day,clock) in conflicts:
            reasons['conflicting_duplicate_profile']+=1;continue
        if set(profile)!=set(DEPTH_WEIGHTS_MM) or any(v is None for v in profile.values()):
            reasons['incomplete_or_invalid_six_depth_profile']+=1;continue
        stamp=datetime.combine(day,clock)
        storage=sum(profile[d]*weight for d,weight in DEPTH_WEIGHTS_MM.items())
        reference=1050*REFERENCE_CAPACITY_VWC
        output[(lys,tube)].append({'timestamp':stamp.isoformat(),
             'arrival_timestamp':datetime.combine(day+timedelta(days=1),time()).isoformat(),
             'observed_storage_105cm_mm':storage,'observed_deficit_mm':max(0.,reference-storage),
             'above_reference_field_capacity':storage>reference,'tube':tube,'lysimeter':lys})
    w.close()
    return dict(output),{'profile_candidates':len(profiles),'accepted_profiles':sum(len(v) for v in output.values()),
                        'excluded_profile_reasons':dict(reasons),'declared_reference_vwc':REFERENCE_CAPACITY_VWC,
                        'reference_field_capacity_is_independently_measured':False,
                        'depth_weights_mm':DEPTH_WEIGHTS_MM}
