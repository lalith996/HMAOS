"""Pinned observed-data sources for repair diagnostics; no borrowed efficacy."""
from collections import Counter, defaultdict
import csv
from datetime import datetime,date,timedelta
import hashlib
import json
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

from .sources import sha256

PINS={
    "tomato":("https://zenodo.org/records/17598316/files/DTPT_Figure_8.csv?download=1",
              "13a32a3f6f42a77d62c9bad6a9ac648e","10.5281/zenodo.17598316"),
    "calibration":("https://rdr.kuleuven.be/api/access/datafile/216743",
                   "a8ddbc8de4bbcffda2bf4e58b70d15e7","10.48804/M6WKTN")}


def acquire(root,name):
    url,md5,doi=PINS[name]
    path=root/"data/raw/adaptive_repair"/f"{name}.csv"
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        with urlopen(url,timeout=45) as response:path.write_bytes(response.read())
    if hashlib.md5(path.read_bytes()).hexdigest()!=md5:raise ValueError("Pinned source checksum mismatch")
    return path


def number(value):
    try:
        v=float(value.strip().replace(',','.'))
        return v if 0<=v<=1 else None
    except (ValueError,AttributeError):return None


def parse_day(text):
    for fmt in ('%d/%m/%Y','%d/%m/%y','%Y-%m-%d','%Y-%m-%d %H:%M:%S'):
        try:return datetime.strptime(text.strip(),fmt).date()
        except ValueError:pass
    try:return date(1899,12,30)+timedelta(days=float(text))
    except ValueError:raise ValueError(f"Unsupported date format: {text!r}")


def tomato_series(root):
    path=acquire(root,'tomato')
    records=list(csv.reader(path.read_text(encoding='utf-8-sig').splitlines(),delimiter=';'))
    if len(records)<3:raise ValueError('Missing tomato headers')
    headers=[x.strip() for x in records[1]]
    blocks={3:(1,2),4:(1,2),5:(14,15),6:(22,23),7:(28,29),1:(34,35),2:(39,40)}
    collected=defaultdict(dict)
    conflicts=defaultdict(set)
    counts=Counter()
    for record in records[2:]:
        record=record+['']*max(0,len(headers)-len(record))
        for cp,(date_col,time_col) in blocks.items():
            if not record[date_col].strip():continue
            try:day=parse_day(record[date_col])
            except ValueError:
                counts['unparseable_dates']+=1
                continue
            key=(day.isoformat(),record[time_col].strip())
            values=[number(record[headers.index(f'CP{cp}_S{probe}')]) for probe in (1,2,3)]
            valid=[v for v in values if v is not None]
            counts['timestamp_blocks']+=1
            counts['invalid_probe_values']+=sum(v is None for v in values)
            if len(valid)<2:
                counts['insufficient_probes']+=1
                continue
            value=mean(valid)
            if key in collected[cp]:
                if collected[cp][key]==value:counts['identical_duplicates']+=1
                else:
                    counts['conflicting_duplicates']+=1
                    conflicts[cp].add(key)
            else:collected[cp][key]=value
    groups=[]
    for cp in sorted(blocks):
        daily=defaultdict(list)
        for key,value in collected[cp].items():
            if key not in conflicts[cp]:daily[key[0]].append(value)
        if not daily:continue
        first,last=map(date.fromisoformat,(min(daily),max(daily)))
        if first.year!=last.year or first.year!=2023:raise ValueError('Unexpected tomato calendar, no silent substitution')
        days=[]
        prior=[]
        for offset in range((last-first).days+1):
            day=first+timedelta(days=offset)
            values=daily.get(day.isoformat(),[])
            value=mean(values) if len(values)>=12 else None
            prior.append(value)
            flat=len(prior)>=7 and all(v is not None for v in prior[-7:]) and max(prior[-7:])-min(prior[-7:])<=1e-6
            days.append({'date':day.isoformat(),'target_vwc':value,'evaluated':offset>=14,
                         'timestamps':len(values),'quality_reason':'causal_flat_7_days' if flat else None})
            counts['calendar_days']+=1
            counts['valid_daily_targets']+=value is not None
            counts['flat_daily_targets']+=flat
        groups.append({'series_id':f'tomato:CP{cp}:2023','sensor':f'CP{cp}','source_doi':PINS['tomato'][2],
                       'site':'talavera_la_real','year':2023,'depth_cm':20,'days':days})
    audit={'source_doi':PINS['tomato'][2],'url':PINS['tomato'][0],'source_md5':PINS['tomato'][1],
           'source_sha256':sha256(path),'license':'CC-BY-4.0','counts':dict(counts),'series':len(groups),
           'independent_farms':1,'timestamps':'each control point timestamp parsed; CP4 shares CP3 clock',
           'limitations':['Sensor-derived targets; independent manual reference and calibration coefficients absent.',
                          'Data dictionary describes measured 20cm TEROS10 sensors; not root-zone storage.',
                          'True historical ingestion times and explicit source QC flags absent.',
                          'Different original irrigation treatments are observations, not HMAOS interventions.',
                          'Seven points share one commercial farm; not seven independent farms.']}
    return groups,audit


def calibration_rows(root):
    path=acquire(root,'calibration')
    rows=[]
    seen={}
    counts=Counter()
    for record in csv.DictReader(path.read_text(encoding='utf-8-sig').splitlines()):
        counts['source_rows']+=1
        x=number(record['mean_sensor_data_volumetric(m3m-3)'])
        y=number(record['mean_soil_samp_volumetric(m3m-3)'])
        if x is None or y is None:
            counts['incomplete_or_out_of_range_pair']+=1
            continue
        case=record['case'].strip()
        key=(case,record['date'].strip())
        if key in seen:
            if seen[key]!=(x,y):raise ValueError('Conflicting case/date reference targets')
            counts['identical_duplicates']+=1
            continue
        seen[key]=(x,y)
        year=int(float(record['year']))
        withheld=int(hashlib.sha256(case.encode()).hexdigest(),16)%5==0
        partition='location_test' if withheld else {2021:'development',2022:'calibration',2023:'chronological_test'}[year]
        rows.append({'case':case,'date':record['date'],'year':year,'x':x,'y':y,'partition':partition,
                     'soil_type':record['soil_type'],'irrigation_method':record['irrigation_method']})
    audit={'source_doi':PINS['calibration'][2],'url':PINS['calibration'][0],'source_sha256':sha256(path),
           'source_md5':PINS['calibration'][1],'license':'CC-BY-4.0','counts':dict(counts),
           'complete_pairs':len(rows),'cases':len({r['case'] for r in rows}),
           'partitions':dict(Counter(r['partition'] for r in rows)),
           'limitations':['Related Belgian archive: not independent from consumed development region.',
                          'Same-date sensor calibration against manual samples, not forecasting.',
                          'Sensor point at15cm and mean mixed sample at0–30cm have different spatial support.',
                          'Manual reference depends on bulk density and sampling error; not error-free truth.',
                          'Case IDs denote sensor modules, not verified independent farms.']}
    return rows,audit
