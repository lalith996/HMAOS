"""Acquire, freeze or evaluate the separate external prequential experiment."""
import argparse
import json
from pathlib import Path
import subprocess

from hmaos.cook_farm import prepare
from hmaos.online_reliability import evaluate
from hmaos.sources import sha256

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument("stage",choices=("prepare","freeze","evaluate"))
args=parser.parse_args()
if args.stage=="prepare":
    r=prepare(root)
    result={k:v for k,v in r.items() if k!='member_sha256'}
elif args.stage=="freeze":
    dest=root/"results/online_reliability"
    dest.mkdir(parents=True,exist_ok=True)
    paths=("docs/ONLINE_RELIABILITY_PROTOCOL.md","src/hmaos/online_reliability.py","src/hmaos/cook_farm.py",
           "src/hmaos/selective_advice.py","src/hmaos/flanders.py","src/hmaos/agents.py","src/hmaos/twin.py",
           "data/processed/cook_farm/series.json","data/processed/cook_farm/audit.json",
           "data/processed/cook_farm/series_advisory_sensitivity.json")
    result={"protocol_commit":"f3fb0bc","implementation_commit":subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=root,text=True).strip(),
        "hashes":{p:sha256(root/p) for p in paths},"settings":{"years":[2014,2015],"depth_cm":30,
        "delays":[0,1,3],"window":30,"minimum_arrived_residuals":20,"nominal_interval":.9,"tolerance":.03},
        "source_doi":"10.15482/USDA.ADC/1349683","meaning":"fixed online algorithm before first external test scoring"}
    (dest/"freeze_manifest.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
else:
    full=evaluate(root)
    result={"matched_hmaos_equivalence":full["hmaos_equals_same_gate_simple_controller"],
            "future_label_leakage_count":full["future_label_leakage_count"],"results":full["results"],
            "advisory_sensitivity_results":full["advisory_sensitivity_results"],
            "results_file":str(root/"results/online_reliability/report.json")}
print(json.dumps(result,indent=2))
