"""Exploratory diagnostics of consumed cotton data; frozen primary code unchanged."""
from collections import defaultdict, deque
from datetime import date, timedelta
from math import sqrt
from hmaos.cotton_decision import choose, replay
from hmaos.cotton_flux_model import predict
from hmaos.cotton_flux_evaluation import metrics


def cases_at_delay(records, delay):
    if delay < 1:
        raise ValueError('Delay must be at least one full day')
    groups = defaultdict(list)
    for r in records: groups[(r['experiment'],r['plot'])].append(r)
    out=[]
    for (e,p), rows in groups.items():
        rows=sorted(rows,key=lambda r:r['date'])
        for i,r in enumerate(rows):
            now=date.fromisoformat(r['date'])
            arrived=[x for x in rows[:i] if (now-date.fromisoformat(x['date'])).days >= delay]
            waiting=[x for x in rows[:i] if (now-date.fromisoformat(x['date'])).days < delay]
            out.append(dict(experiment=e,site=r['site'],plot=p,date=r['date'],index=i,target=r['depletion'],
                    last=arrived[-1]['depletion'] if arrived else None,last_date=arrived[-1]['date'] if arrived else None,
                    pending=waiting[-1]['depletion'] if waiting else None,pending_date=waiting[-1]['date'] if waiting else None))
    return sorted(out,key=lambda c:(c['experiment'],c['plot'],c['date']))


def forced(p):
    return None if p is None else int(2*(1-p) <= 4*p)


def flux_at_delay(cases, root, model, delay, online):
    pending=deque();matured=deque();out=[]
    for c in sorted(cases,key=lambda c:(c['date'],c['experiment'],c['plot'])):
        now=date.fromisoformat(c['date'])
        while pending and date.fromisoformat(pending[0]['date'])+timedelta(days=delay)<=now:
            matured.append(pending.popleft())
        while matured and date.fromisoformat(matured[0]['date'])<now-timedelta(days=45):
            matured.popleft()
        b=predict(c,root,model)
        p=b['probability'];forecast=b['forecast'];bias=0.
        if forecast is not None:
            if online:
                bias=sum(x['target']-x['base'] for x in matured)/(len(matured)+10)
                forecast+=bias
                days=(now-date.fromisoformat(b['used_date'])).days
                cut=(.65-forecast)/sqrt(days)
                p=(1+sum(r>=cut for r in model['residuals']))/(len(model['residuals'])+2)
            pending.append(dict(date=c['date'],target=c['target'],base=b['forecast']))
        out.append({'case':c,'decision':dict(advice=choose(p)[0],probability=p,forecast=forecast,
                 online_bias=bias,used_date=b['used_date'],queried=False)})
    return sorted(out,key=lambda r:(r['case']['experiment'],r['case']['plot'],r['case']['date']))


def arms(records, root, fitted, delay=10):
    cases=cases_at_delay(records,delay)
    out={m:replay(cases,fitted['residuals'],m) for m in ('persistence','cost','query_abstain','query_all','value_of_record')}
    for online in (False,True):
        name='online' if online else 'uncorrected'
        rows=flux_at_delay(cases,root,fitted['flux'],delay,online)
        out[name+'_selective']=rows
        out[name+'_forced']=[{'case':r['case'],'decision':{**r['decision'],'advice':forced(r['decision']['probability'])}} for r in rows]
    return out


def calibration(rows, bins=10):
    usable=[r for r in rows if r['decision']['probability'] is not None]
    counts=[[] for _ in range(bins)]
    for r in usable:
        p=r['decision']['probability'];counts[min(bins-1,int(p*bins))].append((p,int(r['case']['target']>=.65)))
    out=[]
    for i,values in enumerate(counts):
        n=len(values)
        out.append(dict(lower=i/bins,upper=(i+1)/bins,n=n,
                mean_probability=sum(p for p,y in values)/n if n else None,
                observed_frequency=sum(y for p,y in values)/n if n else None))
    n=len(usable)
    return dict(available=n,missing=len(rows)-n,bins=out,
       brier=sum((r['decision']['probability']-(r['case']['target']>=.65))**2 for r in usable)/n if n else None,
       mean_probability=sum(r['decision']['probability'] for r in usable)/n if n else None,
       prevalence=sum(r['case']['target']>=.65 for r in usable)/n if n else None,
       ece=sum(x['n']*abs(x['mean_probability']-x['observed_frequency']) for x in out if x['n'])/n if n else None)


def retrospective_risk_envelope(rows, limits=(.01,.03,.05,.10)):
    groups=defaultdict(list)
    for r in rows:
        p=r['decision']['probability']
        if p is not None:groups[min(2*(1-p),4*p)].append(r)
    options=[];n=err=positive=0
    for cutoff, group in sorted(groups.items()):
        for r in group:
            n+=1;event=r['case']['target']>=.65;positive+=event
            err+=forced(r['decision']['probability'])!=event
        options.append(dict(cutoff=cutoff,issued=n,errors=err,risk=err/n,coverage_all_dates=n/len(rows),positive_issued=positive))
    output=[]
    for limit in limits:
        eligible=[x for x in options if x['risk']<=limit]
        best=max(eligible,key=lambda x:x['issued']) if eligible else dict(cutoff=None,issued=0,errors=0,risk=None,coverage_all_dates=0.,positive_issued=0)
        output.append({'empirical_risk_limit':limit,**best})
    return {'label':'retrospective upper envelope selected using test labels; NOT an operational policy or risk guarantee','tie_groups_kept_intact':True,'points':output}
