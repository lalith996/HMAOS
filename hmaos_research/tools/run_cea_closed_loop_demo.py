"""Matched closed-loop software demonstration with simulated observations.

Not a field validation or a frozen scientific efficacy experiment. Both arms
receive the same scenario, observation fields, 7-day decision opportunities,
240 mm water budget and 20 mm action menu. Infiltration assumption is explicitly
changed from the upstream example to NOTINF=0, without fitting to outcomes.
"""
from pathlib import Path
from datetime import timedelta
import sys, json, time, hashlib
import requests
from pcse import signals
from run_cea_engine_probe import factory,clean
B=Path(__file__).resolve().parents[1];sys.path.insert(0,str(B/'src'))
from hmaos.twin_policy import Action,Evidence,feasible_actions,validate_proposal,select_joint_plan,irrigation_menu
O=B/'output/cea_twin_20261026';MODEL='qwen2.5:3b'

def main(guarded=False):
    report=dict(status='uncalibrated_closed_loop_demonstration',field_validated=False,
                config=dict(NOTINF=0,water_budget_mm=240,action_mm=20,profile_depth_cm=60,
                            threshold_vwc=.24,decision_interval_days=7,amendment_kg_ha=5000,
                            organic_material_properties='constructed; same as organic_probe'),arms={})
    report['posthoc_threshold_repair']=guarded
    for arm in (('local_genai_guarded',) if guarded else ('capped_rule','local_genai')):
        engine=factory('organic_closed_loop',notinf=0.)
        remaining=240.;trace=[];start=time.perf_counter()
        while not engine.flag_terminate:
            day=engine.day
            if day.month>=6 and day.weekday()==0 and day.isoformat()<='2020-09-21':
                sm=clean(engine.get_variable('SM'))
                vwc=sum(x*w for x,w in zip(sm[:3],[25,15,20]))/60
                evidence=[Evidence('simulated-soil-'+day.isoformat(),day,day,0)]
                abstain=Action('no_irrigation','demo-plot',1,0,0,None,(evidence[0].record_id,),(0,))
                actions=[abstain]
                if remaining>=20:
                    actions.append(Action('irrigate_20_mm','demo-plot',1,20,0,None,(evidence[0].record_id,),(0,)))
                allowed,_=feasible_actions(actions,evidence,day,set())
                if guarded:
                    allowed=irrigation_menu(allowed,vwc,.24)
                snapshot=dict(date=day.isoformat(),soil_profile_0_60cm_vwc=vwc,threshold_vwc=.24,
                              remaining_irrigation_mm=remaining,observation_origin='crop simulator, not a sensor',
                              permitted_proposals=[dict(action_id=a.action_id,evidence_ids=list(a.required_evidence)) for a in allowed])
                response=None;error=None;accepted=False;latency=None
                if arm=='capped_rule':
                    proposal=dict(action_id='irrigate_20_mm' if vwc<.24 and remaining>=20 else 'no_irrigation',evidence_ids=[evidence[0].record_id])
                else:
                    request=dict(model=MODEL,stream=False,format='json',options={'temperature':0,'seed':42,'num_predict':180},
                                 messages=[{'role':'system','content':'This is a simulation. Choose irrigation if soil water is below the stated threshold and the water budget permits it; otherwise choose no_irrigation. Return exactly one permitted JSON proposal with only action_id and evidence_ids. Do not invent identifiers.'},
                                           {'role':'user','content':json.dumps(snapshot)}])
                    tick=time.perf_counter()
                    try:
                        r=requests.post('http://localhost:11434/api/chat',json=request,timeout=60);r.raise_for_status();response=r.json()
                        proposal=json.loads(response['message']['content'])
                    except (requests.RequestException,ValueError,KeyError) as exc:
                        error=str(exc);proposal=None
                    latency=time.perf_counter()-tick
                try:
                    chosen=validate_proposal(proposal,allowed)
                    plan=select_joint_plan([[chosen]],remaining*10,{},('demo_only',))
                    if plan is None:raise ValueError('budget guard failed')
                    accepted=True
                except (ValueError,TypeError) as exc:
                    error=error or str(exc);chosen=abstain
                # End-of-day decision queues the next day's irrigation rate.
                # PCSE integrates that rate into storage on the following step.
                if chosen.irrigation_mm:
                    engine._send_signal(signal=signals.irrigate,amount=chosen.irrigation_mm/10,efficiency=1.)
                    remaining-=chosen.irrigation_mm
                trace.append(dict(snapshot=snapshot,proposal=proposal,accepted=accepted,error=error,
                                  executed_action=chosen.action_id,irrigation_mm=chosen.irrigation_mm,
                                  rate_date=(day+timedelta(days=1)).isoformat(),
                                  state_integration_date=(day+timedelta(days=2)).isoformat(),
                                  request=request if arm!='capped_rule' else None,response=response,latency_s=latency))
            engine.run(1)
        summary=clean(engine.get_summary_output());terminal=clean(engine.get_terminal_output())
        delivered=terminal['TOTIRR']*10;logged=sum(t['irrigation_mm'] for t in trace)
        if abs(delivered-logged)>1e-6:raise RuntimeError('Irrigation ledger differs from engine total')
        report['arms'][arm]=dict(trace=trace,summary=summary,terminal=terminal,seconds=time.perf_counter()-start,
                                decisions=len(trace),rejected_proposals=sum(not t['accepted'] for t in trace),
                                delivered_irrigation_mm=delivered,ledger_reconciles=True)
        (O/(arm+'_closed_loop_daily.json')).write_text(json.dumps(clean(engine.get_output()),indent=2))
        print(arm,len(trace),delivered,summary[0]['TWSO'],flush=True)
    report['source_sha256']={str(p.relative_to(B)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),B/'tools/run_cea_engine_probe.py',B/'src/hmaos/twin_policy.py']}
    (O/('closed_loop_guarded_development.json' if guarded else 'closed_loop_demo.json')).write_text(json.dumps(report,indent=2))
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--guarded',action='store_true');args=p.parse_args();main(args.guarded)
