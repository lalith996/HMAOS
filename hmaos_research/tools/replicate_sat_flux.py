"""Reproduce already-published model and metrics without overwriting the test."""
import json
import math
from run_sat_flux import OUT, RAW, DEV, RESERVED, load, verify, write
from hmaos.cotton_flux_evaluation import train, evaluate, metrics


def main():
    freeze=verify()
    dev,_=load(DEV)
    model=train([r for group in dev.values() for r in group],str(RAW))
    saved=json.loads((OUT/"fitted_model.json").read_text())
    discrepancies=[]
    def compare(a,b,path):
        if isinstance(a,dict):
            if a.keys()!=b.keys():discrepancies.append(path+" keys")
            for k in a.keys() & b.keys():compare(a[k],b[k],path+"/"+str(k))
        elif isinstance(a,list):
            if len(a)!=len(b):discrepancies.append(path+" length")
            for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+"/"+str(i))
        elif isinstance(a,(int,float)) and isinstance(b,(int,float)):
            if not math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-12):discrepancies.append(path)
        elif a!=b:discrepancies.append(path)
    compare(model,saved,"model")
    expected=json.loads((OUT/"reserved_report.json").read_text())
    held,_=load(RESERVED)
    for e,records in held.items():
        results=evaluate(records,str(RAW),model)
        for m,v in expected["by_experiment"][e].items():
            compare(metrics(results[m]),v,e+"/"+m)
    report={"status":"PASS" if not discrepancies else "FAIL","discrepancies":discrepancies,
            "scope":"Retrained the frozen model on the same development raw data and reproduced all 22 reserved method/experiment metric sets; replication of consumed data, not independent validation"}
    write(OUT/"replication.json",report)
    print(json.dumps(report,indent=2))
    if discrepancies:raise SystemExit(1)


if __name__ == "__main__":main()
