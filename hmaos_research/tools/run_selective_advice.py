"""Reproduce the independent reliability study without writing a manuscript."""
import argparse
import json
from pathlib import Path

from hmaos.flanders import prepare
from hmaos.selective_advice import freeze, evaluate

parser = argparse.ArgumentParser()
parser.add_argument("stage",choices=("prepare","freeze","evaluate"))
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
if args.stage == "prepare":
    report = prepare(root)
elif args.stage == "freeze":
    report = freeze(root)
else:
    full = evaluate(root)
    report = {"thresholds":full["thresholds"],"matched_hmaos_equivalence":full["hmaos_equals_same_predictor_same_gate_controller"],
              "nominal":{p:full["results"][p+":delay_0"] for p in ("chronological_test","location_test")},
              "results_file":str(root/"results/selective_advice/report.json")}
print(json.dumps(report,indent=2))
