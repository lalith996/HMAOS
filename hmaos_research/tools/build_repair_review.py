"""Retained blocker review, descriptive dependence-aware checks and plots."""
from collections import defaultdict
import gzip
import json
from pathlib import Path
import random
from statistics import mean

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from hmaos.repair_architecture import joint_policy
from hmaos.joint_allocation import worst_unmet
from hmaos.sources import sha256

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/repair_review'
OUT.mkdir(parents=True,exist_ok=True)
sensor=json.loads((ROOT/'results/adaptive_repair/external_report.json').read_text())
crop=json.loads((ROOT/'results/crop_repair/report.json').read_text())
simple=json.loads((ROOT/'results/crop_repair/simple_baseline.json').read_text())
reference=sensor['reference_calibration']
with gzip.open(ROOT/'results/adaptive_repair/external_trace.jsonl.gz','rt') as stream:
    rows=[json.loads(line) for line in stream]
nominal=sensor['results']['delay_0']


def percent(v):return 'undefined' if v is None else f'{100*v:.2f}%'


def interval(values):
    values=sorted(values)
    return [values[24],values[974]]


def temporal_bootstrap(delay,comparator):
    # Same resampled calendar dates for every point: retain cross-point dependence.
    by_date=defaultdict(list)
    for r in rows:
        if r['delay']==delay and r['eligible'] and r['target_vwc'] is not None:
            y=r['target_vwc'];by_date[r['date']].append(abs(r['predictions'][comparator]-y)-abs(r['predictions']['mixture']-y))
    dates=sorted(by_date)
    if not dates:return {'count':0,'interval':None}
    rng=random.Random(20261001)
    values=[]
    for _ in range(1000):
        sampled=[]
        while len(sampled)<len(dates):
            start=rng.randrange(len(dates))
            sampled.extend(dates[(start+j)%len(dates)] for j in range(7))
        errors=[v for day in sampled[:len(dates)] for v in by_date[day]]
        values.append(mean(errors))
    return {'calendar_days':len(dates),'point_targets':sum(map(len,by_date.values())),
            'block_days':7,'draws':1000,'baseline_minus_mixture_mae_95pct_interval':interval(values)}


yield_rows=[json.loads(line) for line in (ROOT/'results/crop_repair/yield_predictions.jsonl').read_text().splitlines()]
simple_by_plot={r['plot']:r for r in simple['predictions']}
blocks=defaultdict(list)
for r in yield_rows:blocks[str(r['block'])].append(r)
crop_intervals={}
for comparator in ('training_mean','water_input_regression'):
    rng=random.Random(20261001);values=[]
    for _ in range(1000):
        sample=[r for block in rng.choices(list(blocks.values()),k=len(blocks)) for r in block]
        values.append(mean(abs((r['baseline_grain_kg_ha'] if comparator=='training_mean' else simple_by_plot[r['plot']]['simple_grain_kg_ha'])-r['observed_grain_kg_ha'])-
                           abs(r['model_grain_kg_ha']-r['observed_grain_kg_ha']) for r in sample))
    crop_intervals[comparator]={'original_blocks':len(blocks),'draws':1000,
                               'baseline_minus_model_mae_95pct_interval_kg_ha':interval(values)}

allocation=sensor['joint_allocation']
integration=[]
for scenario in allocation['scenarios']:
    approved,audit=joint_policy(scenario['requests_mm'],[8.]*len(scenario['requests_mm']),scenario['budget_mm_sum'])
    original=scenario['allocations_mm']['minimax']
    integration.append({'date':scenario['date'],'scenario_budget_fraction':scenario['scenario_budget_fraction'],
                        'coordinator_changed_allocation':any(abs(a-b)>1e-9 for a,b in zip(approved,original)),
                        'objective':worst_unmet(scenario['requests_mm'],approved),'audit':audit})
prediction_gain={key:1-v['mixture']['mae']/v['persistence']['mae'] for key,v in sensor['results'].items()}
width_gain=1-nominal['mixture']['intervals']['adaptive']['mean_width']/nominal['mixture']['intervals']['fixed']['mean_width']
yield_gain=1-crop['model_plot_mae_kg_ha']/crop['baseline_plot_mae_kg_ha']
strong_yield_gain=1-crop['model_plot_mae_kg_ha']/simple['mae_kg_ha']
summary={'status':'research_improvements_with_unresolved_publication_gates',
    'q1_submission_ready':False,'acceptance_probability_estimated':False,'tests_passed':45,
    'prediction_relative_improvement_over_persistence':prediction_gain,
    'prediction_bootstrap':{f'delay_{d}:{baseline}':temporal_bootstrap(d,baseline) for d in (0,1,3)
                             for baseline in ('persistence','rolling_winner')},
    'crop_bootstrap':crop_intervals,'adaptive_interval_relative_width_reduction':width_gain,
    'crop_yield_relative_mae_reduction_vs_mean':yield_gain,
    'crop_yield_relative_mae_reduction_vs_posthoc_water_baseline':strong_yield_gain,
    'coordinator_scenarios':len(integration),'coordinator_changed_allocations':sum(r['coordinator_changed_allocation'] for r in integration),
    'blockers':{
        'prediction':{'status':'partial','resolved':sensor['primary_prediction_advantage_supported'],
                      'reason':'Small nominal gain; declared 5% advantage over every simple predictor fails, and longer-delay losses remain.'},
        'location_transfer':{'status':'partial','resolved':False,'reason':'New Spanish domain evaluated, but it is one farm; robust superiority is not established.'},
        'uncertainty':{'status':'partial','resolved':False,'reason':'Pooled coverage is plausible, width improvement small, and per-series calibration band not met everywhere.'},
        'architecture':{'status':'mechanism_improved','resolved':False,'reason':'Joint policy changes actions and improves its engineering objective; field value and methodological novelty unestablished.'},
        'reference_quality':{'status':'measurement_calibration_improved','resolved':False,'reason':'Manual-reference calibration reduces error; depth/support mismatch and residual measurement error remain.'},
        'crop_response':{'status':'yield_prediction_improved_water_validation_failed','resolved':False,'reason':'Yield MAE beats training mean but water MAE fails even an initial-state baseline; blank-event assumptions remain.'},
        'farm_outcomes':{'status':'external_intervention_required','resolved':False,'reason':'No farm executed an HMAOS-selected treatment. Public observational replays cannot create those outcomes.'},
        'technical_novelty':{'status':'unestablished','resolved':False,'reason':'Online aggregation, adaptive empirical calibration, affine sensor calibration and minimax filling are known methods.'}},
    'limitations':['Bootstraps are descriptive checks added after primary score inspection, not preregistered significance tests.',
                   'Seven-day calendar blocks preserve within-farm point dependence, not a sample of independent farms.',
                   'Crop block bootstrap has four original blocks; calibration/model uncertainty not included.',
                   'Software research gates are project criteria, not formal journal acceptance rules.']}

report=f"""# HMAOS blocker repair: executed research review

No manuscript was written or edited. This report records code changes, independent checks and unresolved evidence. Q1 submission readiness has not been established.

## 1. Prediction accuracy

Implemented persistence, damped trend, bias-corrected persistence, a rolling winning expert and an online mixture. Updates use only arrived previous observations. All experts receive the same inputs; context forecasts do not spend evaluation water budgets. Tested the frozen method on seven control points at one Spanish commercial tomato farm, [Zenodo v2](https://doi.org/10.5281/zenodo.17598316). The 637 nominal targets and 1,911 traces across delays are repeated dates/conditions, not independent farms.

| Added soil delay | Persistence MAE, VWC | Mixture MAE, VWC | Mixture improvement |
| --- | ---: | ---: | ---: |
"""
for key,values in sensor['results'].items():
    report+=f"| {key} | {values['persistence']['mae']:.6f} | {values['mixture']['mae']:.6f} | {percent(prediction_gain[key])} |\n"
report+=f"""
Review: nominal error improves slightly. The two longer-delay cases lose to persistence. The declared 5% improvement over all simple predictors is not met. The nominal baseline-minus-mixture MAE moving-block interval is [{summary['prediction_bootstrap']['delay_0:persistence']['baseline_minus_mixture_mae_95pct_interval'][0]:.6f}, {summary['prediction_bootstrap']['delay_0:persistence']['baseline_minus_mixture_mae_95pct_interval'][1]:.6f}] VWC, crossing zero. The small gain is not a dependable superiority finding. These results are now consumed test information and cannot become a fresh test for a retuned model.

## 2. Location transfer

This adds a genuine different-country observed-sensor test to the Belgian/Cook evaluations. It remains one farm with multiple control points. No broad-location superiority is established. All seven points are retained, including weaker results. Prior Belgian/Cook failures remain intact.

## 3. Uncertainty

Implemented delayed adaptive error calibration alongside a fixed empirical interval. Nominal mixture adaptive coverage is {percent(nominal['mixture']['intervals']['adaptive']['coverage'])} on {nominal['mixture']['intervals']['adaptive']['targets']} targets; fixed coverage is {percent(nominal['mixture']['intervals']['fixed']['coverage'])}. Adaptive mean width is {nominal['mixture']['intervals']['adaptive']['mean_width']:.6f} VWC versus {nominal['mixture']['intervals']['fixed']['mean_width']:.6f}, a {percent(width_gain)} reduction. The nominal engineering coverage band is not met at every point (one is overconservative). Warm-up/unbounded dates remain excluded from finite-interval coverage and are counted explicitly.

Review: empirical behavior improves modestly; this is not proof of farm safety or a distribution-free guarantee. The clipped delayed update differs from theoretical algorithms. Adaptive calibration already exists; see [Gibbs and Candès, NeurIPS 2021](https://papers.neurips.cc/paper_files/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html).

## 4. Architecture and allocation

Implemented a joint policy minimizing worst unmet request fraction under the common budget and per-point caps. Requests use the forecast upper bound as a conservative engineering deficit. Applied the policy to measured-input-derived request sets under constructed budget fractions. It improves this objective over proportional allocation in {allocation['strict_improvements_over_proportional']}/{allocation['scenario_count']} scenarios. Those {allocation['action_differences_from_proportional']} scenarios also change allocations. No cap violation occurs.

The new policy was routed through the existing HMAOS approval coordinator in {len(integration)} integration checks; {summary['coordinator_changed_allocations']} allocations changed during approval. Spatial indices are request identifiers only; no measured adjacency is inferred. The original roster and previous same-gate equivalence finding remain intact.

Review: a meaningful shared-resource decision mechanism now exists. It is known minimax water filling. Its mathematical objective improvement is not measured yield, water saving, agronomic fairness or proof that 18 agents are necessary. Target VWC, equal-area interpretation and 200 mm conversion are illustrative assumptions. Retrieval/GenAI and crop rotation gains remain unestablished.

## 5. Reference quality and sensor calibration

Acquired {sensor['reference_source_audit']['complete_pairs']} sensor/manual pairs across {sensor['reference_source_audit']['cases']} sensor-module cases in [KU Leuven calibration data](https://doi.org/10.48804/M6WKTN). Fixed groups before scoring; used 2021 for fitting, 2022 for error calibration, 2023 and withheld module groups for separate checks. Compared the pooled affine map with the raw sensor reading.

| Check | Pairs | Raw MAE, VWC | Calibrated MAE, VWC |
| --- | ---: | ---: | ---: |
| 2023 non-withheld cases | {reference['chronological_test']['pairs']} | {reference['chronological_test']['identity_mae']:.5f} | {reference['chronological_test']['affine_mae']:.5f} |
| Withheld cases, all years | {reference['location_test']['pairs']} | {reference['location_test']['identity_mae']:.5f} | {reference['location_test']['affine_mae']:.5f} |

Review: calibration materially reduces reference error. The same-date manual sample covers 0–30 cm and sensors measure a small volume at 15 cm; neither is error-free root-zone truth. The calibration 90% radius is {json.loads((ROOT/'results/adaptive_repair/reference_model.json').read_text())['radius_q90']:.5f} VWC, much larger than the forecast's 0.03 engineering event. Predicting a sensor well does not ensure comparable accuracy against actual soil conditions. This related Belgian archive is not independent farm validation. Pooled calibration and measurement-error analysis were already studied by [Hendrickx et al., SOIL 2025](https://doi.org/10.5194/soil-11-435-2025).

## 6. Crop-response validation

Refitted the transparent water-stress/seasonal grain model using consumed Colorado 2012/2013 observations. Parameters and coefficients were frozen before evaluating [the separate 2011 maize experiment](https://doi.org/10.15482/USDA.ADC/1254006). This is an earlier-year, same-farm transfer check; it is not prospective temporal validation or a new independent site.

Protocol wording clarification: the frozen protocol says “12 development treatment means”; the frozen executable actually uses 12 treatments in each development year, or 24 year-treatment means, derived from 94 complete plot harvests (48 in 2012 and 46 in 2013). This clarification was recorded after scoring. No code, fitted coefficient or test outcome was changed to address the wording discrepancy.

| Yield predictor | MAE, kg/ha at 15.5% moisture |
| --- | ---: |
| Revised crop-response model | {crop['model_plot_mae_kg_ha']:.1f} |
| Development mean | {crop['baseline_plot_mae_kg_ha']:.1f} |
| Water-input regression, added post-test | {simple['mae_kg_ha']:.1f} |

The model reduces yield MAE by {percent(yield_gain)} against the mean, but only {percent(strong_yield_gain)} against the stronger water-input regression. The latter comparison was added after inspecting primary scores and is explicitly exploratory. The model's signed yield bias is {crop['model_bias_kg_ha']:.1f} kg/ha. Report all 24 plots and six treatments, not just the favorable aggregate.

Water-deficit MAE is {crop['model_water_mae_mm']:.1f} mm versus {crop['initial_state_persistence_mae_mm']:.1f} mm for the assumed initial-state baseline. This fails water validation. No treatment has a fully numeric daily management sequence; blank event cells were conditionally interpreted as no logged event. The source definitions do not establish zero versus missing. The initial 45 mm depletion and observation timing are also assumptions.

Review: the yield-response component improved, but the crop twin remains unvalidated for irrigation planning. The model is not AquaCrop. Earlier Colorado 2013 and Texas transfer failures remain unchanged. Original observed harvests followed researchers' treatments, not HMAOS recommendations.

## 7. Farm outcomes and technical novelty

No HMAOS-selected field intervention exists. A laptop replay cannot supply that causal evidence. A methods study can target prediction, evidence handling and resource permissions, provided its claims match those outcomes. A farming-benefit claim still requires measured delivered water and harvest after HMAOS actions.

The added algorithms have existing antecedents. Integration alone does not establish a Q1 technical contribution. The protocol and per-component ablations provide a basis for further research, not an acceptance guarantee. A defensible new contribution must outperform strong comparators or provide a demonstrated capability they cannot offer, with independent evidence and literature comparison.

## 8. Verification and reproducibility

45 tests pass, including future-label mutation, delayed feedback, cold start, context budgets, same-date target fitting separation, conflicting timestamp exclusion, minimax objectives/caps and integration through the existing coordinator. All pinned source MD5s and frozen hashes agree. A single reproduction script downloads/checks public inputs, preserves frozen models, reruns experiments and rebuilds this review without touching manuscript files.

Descriptive uncertainty checks use 1,000 seven-day moving-block resamples of calendar dates, keeping all control points together, and original-block resamples for crop plots. They were added after primary testing. They do not describe variation across independent farms; source/model uncertainty is not included. Details and intervals are retained in `results/repair_review/summary.json`.

## Next decision

This stage produced concrete improvements, including reference calibration, a small nominal prediction gain, actual joint-policy action differences and better conditional yield prediction. It did not resolve every blocker. Do not submit with improved-yield/water-saving claims or call this Q1-ready.

The remaining work is: a stronger predictor that handles delayed observations; independent reference-quality measurements in new locations; a crop model that predicts both water and harvest; reliable irrigation-event conventions and initial conditions; and a validated technical contribution beyond the known algorithms. Any new revision must reserve new outcomes, because all results in this review have now been inspected. Intervention efficacy remains an external requirement for a farm-outcome paper. No manuscript was edited.
"""
(ROOT/'docs/BLOCKER_REPAIR_REVIEW.md').write_text(report)

plt.rcParams.update({'font.size':9,'svg.fonttype':'none','svg.hashsalt':'hmaos-repair-review'})
fig,axes=plt.subplots(2,2,figsize=(12,8.5))
baselines=['persistence','damped_trend','bias_corrected','rolling_winner']
matrix=np.array([[100*(1-v['mixture']['mae']/v[b]['mae']) for b in baselines] for v in sensor['results'].values()])
ax=axes[0,0];ax.imshow(matrix,cmap='RdYlGn',vmin=-10,vmax=10,aspect='auto')
ax.set_xticks(range(4),['Persistence','Damped trend','Bias correction','Rolling winner'],rotation=15)
ax.set_yticks(range(3),['0 days','1 day','3 days']);ax.set_ylabel('Added observation delay')
for i in range(3):
    for j in range(4):ax.text(j,i,f'{matrix[i,j]:+.1f}%',ha='center',va='center',fontweight='bold')
ax.set_title('Prediction: mixture MAE reduction vs each baseline')
ax.text(.5,-.30,'Prespecified goal: ≥5% reduction against every baseline',transform=ax.transAxes,ha='center',fontsize=8)
ax=axes[0,1];points=[];fixed=[];adaptive=[]
for key,value in sensor['by_series'].items():
    if key.endswith('delay_0'):
        points.append(key.split(':')[1]);fixed.append(value['mixture']['intervals']['fixed']['coverage']);adaptive.append(value['mixture']['intervals']['adaptive']['coverage'])
ax.axhspan(.85,.95,color='#d6e7db',alpha=.65);ax.axhline(.9,color='#666',linestyle='--',linewidth=.8)
ax.plot(points,fixed,'s-',label='Fixed',color='#286799');ax.plot(points,adaptive,'o-',label='Adaptive',color='#a05523')
ax.set_ylim(.80,1.);ax.set_ylabel('Observed interval coverage');ax.set_title('Interval calibration: 84 scored targets per point');ax.legend(frameon=False)
ax=axes[1,0];x=np.arange(2);width=.33
ax.bar(x-width/2,[reference[k]['identity_mae'] for k in ('chronological_test','location_test')],width,label='Raw',color='#829fb5')
ax.bar(x+width/2,[reference[k]['affine_mae'] for k in ('chronological_test','location_test')],width,label='Calibrated',color='#377d65')
ax.set_xticks(x,['2023: 88 pairs','Withheld modules: 78 pairs']);ax.set_ylabel('MAE vs manual sample (VWC)')
ax.set_title('Measurement calibration: related Belgian archive');ax.legend(frameon=False)
ax=axes[1,1];values=[crop['model_plot_mae_kg_ha'],crop['baseline_plot_mae_kg_ha'],simple['mae_kg_ha']]
bars=ax.bar(['Crop model','Training mean','Water-input rule*'],values,color=['#377d65','#829fb5','#a05523'])
for bar,v in zip(bars,values):ax.text(bar.get_x()+bar.get_width()/2,v+60,f'{v:,.0f}',ha='center')
ax.set_ylim(0,max(values)*1.22);ax.set_ylabel('Yield MAE (kg/ha)');ax.set_title('Conditional 2011 yield predictions: 24 plots')
ax.text(.5,-.22,'* Added post-test. Water validation fails; blank-event assumption.',transform=ax.transAxes,ha='center',fontsize=8)
fig.suptitle('HMAOS repair results: improvements and remaining failures',fontsize=14,fontweight='bold')
fig.text(.5,.025,'Observed public inputs; irrigation allocations are counterfactual. No measured HMAOS farm benefit.\n'
         'Sensor points and repeated dates are not independent farms. Assessment criteria are project goals, not journal rules.',ha='center',fontsize=9)
fig.tight_layout(rect=(0,.075,1,.95));fig.savefig(OUT/'repair_results.png',dpi=200)
fig.savefig(OUT/'repair_results.svg',metadata={'Date':None});plt.close(fig)
svg=OUT/'repair_results.svg';svg.write_text('\n'.join(r.rstrip() for r in svg.read_text().splitlines())+'\n')
sources=[ROOT/'results/adaptive_repair/external_report.json',ROOT/'results/crop_repair/report.json',ROOT/'results/crop_repair/simple_baseline.json']
summary['source_hashes']={str(p.relative_to(ROOT)):sha256(p) for p in sources}
summary['artifact_hashes']={str(p.relative_to(ROOT)):sha256(p) for p in (ROOT/'docs/BLOCKER_REPAIR_REVIEW.md',OUT/'repair_results.png',OUT/'repair_results.svg')}
(OUT/'summary.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')
(OUT/'coordinator_checks.json').write_text(json.dumps(integration,sort_keys=True,indent=2)+'\n')
print('Research review, descriptive checks and figures generated. Manuscript untouched.')
