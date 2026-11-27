"""Independent sensor-depth archive; flags remain retrospective source processing."""
from collections import Counter
import csv
from datetime import date,datetime,timedelta
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen
import zipfile

from .flanders import number
from .sources import sha256

DOI="10.15482/USDA.ADC/1349683"
FILE_ID=44335805
MD5="2794eba51d839384b64a74104f2f5cf8"


def download(root):
    directory=root/"data/raw/cook_farm"
    directory.mkdir(parents=True,exist_ok=True)
    path=directory/"CAF_Sensor_Dataset_2.zip"
    if not path.exists():
        with urlopen(f"https://ndownloader.figshare.com/files/{FILE_ID}",timeout=45) as response:
            path.write_bytes(response.read())
    if hashlib.md5(path.read_bytes()).hexdigest()!=MD5:
        raise ValueError("Cook Farm source checksum mismatch")
    return path


def read_table(archive,name):
    return csv.DictReader(io.StringIO(archive.read(name).decode()),delimiter="\t")


def parse_date(value):
    return datetime.strptime(value,"%m/%d/%Y").date()


def prepare(root):
    path=download(root)
    flags={}
    counts=Counter()
    series=[]
    with zipfile.ZipFile(path) as archive:
        for kind in ("missing","range","flats","spikes","breaks"):
            for r in read_table(archive,f"QC/Flags/{kind}VW_30.txt"):
                if r["VW_30cm"] in {"M","C","D"}:
                    key=(r["Location"],parse_date(r["Date"]).isoformat())
                    flags.setdefault(key,set()).add(kind)
        for name in sorted(archive.namelist()):
            if not name.startswith("caf_sensors/Daily/") or not name.endswith(".txt"):
                continue
            rows={}
            for r in read_table(archive,name):
                day=parse_date(r["Date"])
                if day.year not in (2014,2015) or not date(day.year,3,1)<=day<=date(day.year,10,31):
                    continue
                sensor=r["Location"]
                value=number(r["VW_30cm"])
                temperature=number(r["T_30cm"])
                labels=sorted(flags.get((sensor,day.isoformat()),set()))
                advisory_value=value
                if value is None or not 0<=value<=.6 or (temperature is not None and temperature<0) or any(
                        flag in {"missing","range"} for flag in labels):
                    advisory_value=None
                reason=None
                if labels:
                    reason="source_flag:"+",".join(labels)
                elif value is None:
                    reason="missing_vwc"
                elif not 0<=value<=.6:
                    reason="outside_source_range"
                elif temperature is not None and temperature<0:
                    reason="freezing_soil"
                counts["source_daily_rows"]+=1
                if reason:
                    counts[reason]+=1
                    value=None
                if day.isoformat() in rows:
                    raise ValueError("Duplicate daily source reading")
                rows[day.isoformat()]={"date":day.isoformat(),"target_vwc":value,"quality_reason":reason,
                                       "range_valid_vwc":advisory_value,"source_advisories":labels,
                                       "evaluated":day>=date(day.year,4,1)}
            for year in (2014,2015):
                first,last=date(year,3,1),date(year,10,31)
                days=[]
                for offset in range((last-first).days+1):
                    day=first+timedelta(days=offset)
                    days.append(rows.get(day.isoformat(),{"date":day.isoformat(),"target_vwc":None,
                                "range_valid_vwc":None,"source_advisories":[],
                                "quality_reason":"missing_source_day","evaluated":day>=date(year,4,1)}))
                series.append({"series_id":f"{Path(name).stem}:{year}","sensor":Path(name).stem,
                               "year":year,"site":"cook_farm","source_doi":DOI,"depth_cm":30,"days":days})
        member_hashes={name:hashlib.sha256(archive.read(name)).hexdigest() for name in archive.namelist()
                       if (name.startswith("caf_sensors/Daily/") and name.endswith(".txt"))
                       or name in ("readme.txt","QC/README.txt") or (name.startswith("QC/Flags/") and "VW_30" in name)}
    destination=root/"data/processed/cook_farm"
    destination.mkdir(parents=True,exist_ok=True)
    (destination/"series.json").write_text(json.dumps(series,sort_keys=True)+"\n")
    sensitivity=json.loads(json.dumps(series))
    for group in sensitivity:
        for row in group["days"]:
            row["target_vwc"]=row["range_valid_vwc"]
            row["quality_reason"]="advisory:"+",".join(row["source_advisories"]) if row["source_advisories"] else None
    (destination/"series_advisory_sensitivity.json").write_text(json.dumps(sensitivity,sort_keys=True)+"\n")
    evaluation=[r for s in series for r in s["days"] if r["evaluated"]]
    audit={"source_doi":DOI,"source_file_url":f"https://ndownloader.figshare.com/files/{FILE_ID}",
           "archive_sha256":sha256(path),"source_md5":MD5,"license":"U.S. Public Domain",
           "member_sha256":member_hashes,"monitoring_locations":len({s['sensor'] for s in series}),
           "independent_farms":1,"series":len(series),"evaluation_dates":len(evaluation),
           "valid_target_dates":sum(r['target_vwc'] is not None for r in evaluation),"qa_counts":dict(counts),
           "advisory_sensitivity_target_dates":sum(r['range_valid_vwc'] is not None for r in evaluation),
           "quality_rule":"any hourly source moisture flag excludes corresponding day; conservative",
           "limitations":["Source calibration and QC are retrospective; their real-time availability is unrecorded.",
                           "All source-flagged days excluded; selected-target risk may not represent bad sensor days.",
                           "Point-depth 30cm targets differ from Belgian 15cm targets; not root-zone stores.",
                           "42 monitoring locations share one farm; no HMAOS interventions.",
                           "April-October is a calendar evaluation window, not a documented planting-to-harvest period."]}
    (destination/"audit.json").write_text(json.dumps(audit,indent=2,sort_keys=True)+"\n")
    return audit
