"""Exploratory evidence benchmark. Outputs assess a declared point-sensor policy only."""
from collections import defaultdict
import math
from .selective_advice import predict, finite_quantile

PREDICTORS=('persistence','ridge','trend')
GATES=('no_gate','age_1','age_3','age_7','radius','decision_stable')

def estimate(case, name, frozen_predictor):
    x=case.get('features')
    if x is None:return None
    if name=='persistence':return float(x[0])
    if name=='ridge':return predict(frozen_predictor,x)
    if name=='trend':return min(1.,max(.01,float(x[0]+x[1]*x[2])))
    raise ValueError('Unknown predictor')

def calibrate(cases, model, predictors=PREDICTORS):
    groups=defaultdict(list)
    for c in cases:
        if c['partition']!='calibration' or c['features'] is None or c['target_vwc'] is None:continue
        for name in predictors:
            e=abs(estimate(c,name,model)-c['target_vwc'])
            groups[(name,c['delay'])].append((c['location'],e,c['age_days']))
    result={}
    for (name,delay),rows in sorted(groups.items()):
        locations=sorted({r[0] for r in rows});per={}
        for loc in locations:
            selected=[r for r in rows if r[0]==loc]
            per[loc]={'n':len(selected),'q90':finite_quantile([e/math.sqrt(age) for _,e,age in selected]) if len(selected)>=20 else None}
        values=[v['q90'] for v in per.values()]
        result[f'{name}:delay_{delay}']={'n':len(rows),'pooled_radius':finite_quantile([r[1] for r in rows]),'age_q90':max(values) if values and all(v is not None for v in values) else None,'by_calibration_location':per}
    return result

def radius(case,name,calibration):
    if case.get('features') is None:return None
    group=calibration.get(f"{name}:delay_{case['delay']}")
    q=group['age_q90'] if group else None
    return q*math.sqrt(case['age_days']) if q is not None else None

def stable(predicted,width,threshold=.25):
    if predicted is None or width is None:return False
    if not (math.isfinite(predicted) and math.isfinite(width) and width>=0):raise ValueError('Invalid interval')
    lower=max(.01,predicted-width);upper=min(1.,predicted+width)
    return upper<threshold or lower>=threshold

def recommend(case,name,gate,model,calibration,threshold=.25):
    y=estimate(case,name,model);r=radius(case,name,calibration)
    issued=False
    if y is not None:
        if gate=='no_gate':issued=True
        elif gate.startswith('age_'):issued=case['age_days']<=int(gate.split('_')[1])
        elif gate=='radius':issued=r is not None and r<=.03
        elif gate=='decision_stable':issued=stable(y,r,threshold)
        else:raise ValueError('Unknown gate')
    return {'issued':bool(issued),'prediction':y,'radius':r,'binary_advice':int(y<threshold) if issued else None,'source_date':case.get('last_soil_on'),'used_predictor':name}

def has_pending(case,recovered):
    return (recovered.get('features') is not None and recovered.get('last_soil_on') is not None
            and recovered['last_soil_on']<recovered['date']
            and (case.get('last_soil_on') is None or recovered['last_soil_on']>case['last_soil_on']))

def recovery_workflow(case,recovered,model,calibration,*,predictor='persistence',gate='decision_stable',recovery=True,fallback=False,threshold=.25):
    initial=recommend(case,predictor,gate,model,calibration,threshold)
    result=dict(initial,query_count=0,recovered=False,fallback_used=False,added_issue=False,recovered_issue=False)
    usable=case
    if not result['issued'] and recovery and has_pending(case,recovered):
        usable=recovered;result.update(recommend(usable,predictor,gate,model,calibration,threshold));result.update(query_count=1,recovered=True,recovered_issue=result['issued'])
    if not result['issued'] and fallback:
        alternate=recommend(usable,'persistence','decision_stable',model,calibration,threshold)
        if alternate['issued']:result.update(alternate);result['fallback_used']=True
    result['added_issue']=result['issued'] and not initial['issued']
    return result

def score(rows,decisions,threshold=.25):
    issued=[(r,d) for r,d in zip(rows,decisions) if d['issued']]
    scored=[(r,d) for r,d in issued if r['target_vwc'] is not None]
    labeled=[r for r in rows if r['target_vwc'] is not None]
    positive=[(r,d) for r,d in zip(rows,decisions) if r['target_vwc'] is not None and r['target_vwc']<threshold]
    mean=lambda x:sum(x)/len(x) if x else None
    qs=sum(d.get('query_count',0) for d in decisions);added=sum(d.get('added_issue',False) for d in decisions)
    return {'dates':len(rows),'measured_targets':len(labeled),'issued':len(issued),'scored_issued':len(scored),'coverage_all_dates':len(issued)/len(rows) if rows else None,
            'prediction_risk':mean([abs(r['target_vwc']-d['prediction'])>.03 for r,d in scored]),
            'policy_disagreement':mean([int(r['target_vwc']<threshold)!=d['binary_advice'] for r,d in scored]),
            'mae_vwc':mean([abs(r['target_vwc']-d['prediction']) for r,d in scored]),
            'positive_reference_targets':len(positive),'missed_positive_reference':sum(not d['issued'] or d['binary_advice']!=1 for r,d in positive),
            'false_positive_advice':sum(d['binary_advice']==1 and r['target_vwc']>=threshold for r,d in scored),
            'queries':qs,'added_issued':added,'added_issued_per_query':added/qs if qs else None,
            'recovered_issued':sum(d.get('recovered_issue',False) for d in decisions),'recovered_issued_per_query':sum(d.get('recovered_issue',False) for d in decisions)/qs if qs else None,
            'fallback_issued':sum(d.get('fallback_used',False) for d in decisions),
            'interval_coverage_scored':mean([abs(r['target_vwc']-d['prediction'])<=d['radius'] for r,d in scored if d['radius'] is not None])}
