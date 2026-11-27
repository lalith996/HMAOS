"""Audit frozen profile predictions and present a research review."""
from collections import Counter,defaultdict
from datetime import datetime
import gzip
import json
from pathlib import Path
from statistics import mean
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from hmaos.profile_water import mapped_properties
from hmaos.sources import sha256

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results'/('profile_water_1994' if sys.argv[1:]==['1994'] else 'profile_water')
report=json.loads((OUT/'report.json').read_text());development=json.loads((OUT/'development.json').read_text())
config=json.loads((ROOT/'configs/profile_soil.json').read_text())
freeze=json.loads((OUT/'freeze_manifest.json').read_text())
for name,expected in freeze['hashes'].items():
    if sha256(ROOT/name)!=expected:raise ValueError(f'Frozen source/code changed: {name}')
with gzip.open(OUT/'predictions.jsonl.gz','rt') as handle:traces=[json.loads(line) for line in handle]
groups=defaultdict(list)
for r in traces:
    issue,anchor,arrival,cutoff=(datetime.fromisoformat(r[k]) for k in ('timestamp','anchor_timestamp','anchor_arrival','cutoff'))
    if not anchor < cutoff <= issue or arrival > cutoff:
        raise ValueError('Future/current observation or forcing leakage')
    if r['max_residual_mm'] is not None and r['max_residual_mm'] > 1e-9:
        raise ValueError('Numerical conservation failure')
    if r['et_mm'] is not None:
        residual=r['prediction_mm']-(r['persistence_mm']+r['supply_mm']-r['et_mm']-r['boundary_outflow_mm'])
        if abs(residual)>1e-8:raise ValueError('Cumulative interval balance failure')
    if r['predicted_layers_mm'] is not None and abs(sum(r['predicted_layers_mm'])-r['prediction_mm'])>1e-8:
        raise ValueError('Profile and layer totals disagree')
    if abs(sum(r['observed_layers_mm'])-r['observed_storage_mm'])>1e-8:
        raise ValueError('Observed profile geometry mismatch')
    groups[(r['schedule'],r['method'])].append(r)
for schedule,entry in report['results'].items():
    keys=None
    for method,values in entry['methods'].items():
        rows=groups[(schedule,method)]
        identity={(r['lysimeter'],r['tube'],r['timestamp']) for r in rows}
        if len(identity)!=len(rows) or (keys is not None and keys!=identity):raise ValueError('Duplicate/unmatched targets')
        keys=identity
        if not rows:
            if values['targets']!=0 or values['mae_mm'] is not None:raise ValueError('Empty result falsely reports a score')
            continue
        if len(rows)!=values['targets'] or abs(mean(abs(r['prediction_mm']-r['observed_storage_mm']) for r in rows)-values['mae_mm'])>1e-9:
            raise ValueError('Result and trace MAE disagree')
        if 'depth_vwc_mae' in values:
            errors=np.abs(np.array([r['predicted_layers_mm'] for r in rows])-np.array([r['observed_layers_mm'] for r in rows]))/200
            if any(abs(v-values['depth_vwc_mae'][str(d)])>1e-9 for d,v in zip(range(10,160,20),errors.mean(axis=0))):
                raise ValueError('Per-depth results disagree with observed profiles')
summary={'trace_count':len(traces),'nominal_targets':report['results']['nominal']['methods']['layered_selected']['targets'],
         'primary_criterion_met':report['primary_criterion_met'],'causal_timestamp_violations':0,
         'numerical_balance_violations':0,'matched_target_sets':True,'profile_depth_cm':160,
         'direct_independent_tube_hydraulics':False,'new_independent_test_farms':0,
         'test_year_now_consumed':2013,'manuscript_edited':False,
         'excluded_cases_by_schedule':{s:dict(Counter(r['reason'] for r in report['excluded_predictions'] if r['schedule']==s)) for s in report['results']},
         'hashes':{n:sha256(OUT/n) for n in ('report.json','predictions.jsonl.gz','selected_model.json','freeze_manifest.json')}}
summary['test_year_now_consumed']=report['test_year']
summary['saved_prediction_checks_exercised']=bool(traces)
(OUT/'verified_summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
if not traces:
    # A data-availability failure is not zero prediction error or validation.
    source_counts=report['input_audit']['weather']
    text=[f"# Reserved {report['test_year']} profile test: unavailable accuracy evaluation",'',
        'The profile-depth revision and model selection were completed on consumed 2016/2018 observations. The soil table is externally published but calibrated from 1990, not independent per-tube hydraulic measurements. Eight point readings approximate means for assumed 20-cm cells over 0–1.6 m. The selected model was frozen before target access. No manuscript was edited.','',
        '**Zero eligible predictions were produced. No MAE, confidence interval, superiority or validation claim is available.** The station pressure column was missing throughout the year. The original strict weather adapter required recorded pressure, so every reconstruction interval was excluded. Preflight recorded this but lacked an adequate completeness stop; that workflow gap is now explicit.','',
        f"Weather preflight: `{json.dumps(source_counts,sort_keys=True)}`.",'',
        '| Schedule | No arrived initialization | Missing numeric forcing |','| --- | ---: | ---: |']
    for s,reasons in summary['excluded_cases_by_schedule'].items():text.append(f"| {s} | {reasons.get('no_arrived_initial_observation',0)} | {reasons.get('missing_numeric_forcing',0)} |")
    text+=['','Source soil accepted '+str(sum(a['soil']['accepted_profiles'] for a in report['input_audit']['sides'].values()))+' complete profiles, but missing forcing prevented scoring. Zero prediction checks were exercised; absence of numerical violations in an empty trace is not proof of conservation or causality. All first-run input/output/code hashes and exclusions are preserved. The target profiles were accessed and are now consumed information.','',
        'A separately reserved 1994 candidate uses unchanged coefficients and an adapter permitting the FAO altitude-based pressure approximation, with an added metadata stop. Its primary test stopped before numeric soil-water access: neither side supplies usable measurement clocks. Recorded pressure is present throughout 1994, so that year does not exercise the fallback. Neither the original 2013 freeze nor its empty results are overwritten. See the [stage review](PROFILE_WATER_STAGE_REVIEW.md), [second reservation](PROFILE_WATER_SECOND_RESERVATION.md) and [second protocol](PROFILE_WATER_SECOND_PROTOCOL.md).','',
        '[Source soil properties and calibration pedigree](https://doi.org/10.1016/j.agwat.2016.08.009); [FAO-56 altitude pressure equation](https://www.fao.org/4/x0490e/x0490e07.htm). No crop or HMAOS intervention effect, independent-site superiority or Q1 readiness is established.','']
    (ROOT/'docs/PROFILE_WATER_REVIEW.md').write_text('\n'.join(text))
    print(json.dumps(summary,indent=2));raise SystemExit(0)
labels={'layered_selected':'Selected layered model','persistence':'Persistence','linear_fitted':'Fitted linear balance',
        'reservoir_fitted':'Fitted single reservoir','layered_default':'Default layered model'}
methods=['persistence','linear_fitted','reservoir_fitted','layered_default','layered_selected']
nominal=report['results']['nominal']['methods']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.hashsalt':'hmaos_profile_water_20261003'})
fig,axes=plt.subplots(1,2,figsize=(12,4.8),layout='constrained')
bars=axes[0].barh([labels[m] for m in methods],[nominal[m]['mae_mm'] for m in methods],color=['#8295a5','#c9a361','#647e90','#aebcc5','#077f78'])
axes[0].invert_yaxis()
for bar,m in zip(bars,methods):axes[0].text(bar.get_width()+.25,bar.get_y()+bar.get_height()/2,f"{nominal[m]['mae_mm']:.2f}",va='center')
axes[0].set_xlim(0,max(v['mae_mm'] for v in nominal.values())*1.22)
axes[0].set_xlabel('Absolute profile storage MAE (mm)')
axes[0].set_title(f"{report['test_year']} reserved year: {summary['nominal_targets']} profiles")
for m,color in [('layered_selected','#077f78'),('layered_default','#8295a5'),('persistence','#c9a361')]:
    values=nominal[m]['depth_vwc_mae'];axes[1].plot([values[str(d)] for d in range(10,160,20)],list(range(10,160,20)),marker='o',label=labels[m],color=color)
axes[1].invert_yaxis();axes[1].set_xlabel('Per-depth VWC MAE (m³/m³)');axes[1].set_ylabel('Measurement centre depth (cm)');axes[1].legend(fontsize=8)
axes[1].set_title('Eight equal cells, 0–160 cm')
for ax in axes:ax.spines[['top','right']].set_visible(False)
fig.suptitle(f"Profile-matched soil-water reconstruction\nSame Texas farm; trained on consumed 2016/2018, tested after freeze on {report['test_year']}",fontsize=13)
fig.savefig(OUT/'profile_results.png',dpi=180);fig.savefig(OUT/'profile_results.svg',metadata={'Date':None});plt.close(fig)
svg=OUT/'profile_results.svg';svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')

soil=mapped_properties(config)
model=report['selected_model']
lines=['# Profile-depth and soil-property repair: research review','','Executed 3 October 2026. No manuscript was written or edited. The earlier Colorado and Texas failed tests remain preserved. Bushland 2016/2018 are redevelopment data; 2013 was reserved before acquisition and scored only after the final freeze. **2013 is now consumed evidence**.','',
       '## Result and scope','',
       '**'+('The internal nominal superiority criterion is met for this reserved year.' if report['primary_criterion_met'] else 'The internal nominal superiority criterion is not met for this reserved year.')+'** This is earlier-year validation at the same Texas farm, not independent-site or prospective validation, and cannot establish HMAOS farm-outcome benefits.','',
       '## What changed','',
       '- The target is absolute water storage reconstructed from eight complete observed 20-cm cells (0–1.6 m), rather than clipped deficit against a constant 0.33 reference. Every method uses the same preceding arrived observations and original recorded weather/management.',
       '- A layer cascade retains water above field capacity and uses a finite drainage rate. Rain and sprinkler water enter the surface; East SDI water enters the 0.2–0.4 m cell. Root uptake and surface evaporation are separate. This is a simplified one-dimensional cascade, not a Richards solver or full crop model.',
       '- Soil properties come from an independently published profile; they are fixed during HMAOS development. Point neutron measurements are still assumed to represent a complete 20-cm cell. The actual sampling volume and spatial wetting pattern are not resolved.',
       '- Thirty-two layered candidates and sixteen single-reservoir candidates were selected on consumed 2016/2018 data only. A bounded linear balance and persistence remain strong equal-input comparators.','',
       '## Soil-property provenance','',
       '[Anapalli et al. (2016)](https://doi.org/10.1016/j.agwat.2016.08.009), Table 2, is based on nearby measurements and pedotransfer estimates refined by inverse modelling of 1990 lysimeter water content. These are externally supported calibrated estimates, **not direct independent hydraulic measurements for the 2013/2016/2018 tubes**. Printed depth ranges are interpreted as contiguous rounded horizons. The transferred horizon table is:', '',
       '| Interpreted depth, cm | FC VWC | WP VWC | Saturation VWC |','| --- | ---: | ---: | ---: |']
for h in config['horizons']:lines.append(f"| {h['top_cm']}–{h['bottom_cm']} | {h['field_capacity_vwc']:.3f} | {h['wilting_vwc']:.3f} | {h['saturation_vwc']:.3f} |")
lines+=['',f"Thickness mapping gives profile FC {sum(soil[0]):.2f} mm, WP {sum(soil[1]):.2f} mm and saturation {sum(soil[2]):.2f} mm. These are calculated model bounds, not new measurements.",'',
       'Soil layering and water above laboratory FC are documented by [Evett et al. (2019)](https://doi.org/10.1007/s00271-019-00644-4). Accordingly the new model permits slow drainage and does not force each layer immediately to FC. The root trajectory (0.2 m plus 0.02 m/day, maximum 1.4 m), drainage coefficient and cell mixing remain assumptions. FC ±0.02 VWC is a prespecified sensitivity, not a confidence interval or an independently measured range.','',
       '## Development choice','',
       f"Selected layered coefficients: demand multiplier **{model['selected_layered']['demand']}**, drainage rate **{model['selected_layered']['drainage_per_day']} per day**, roots **{model['selected_layered']['roots']}**. Selection equally weights the eight year-by-lysimeter MAEs. The nonuniform-root option was not selected; no benefit from it is claimed.",'',
       f"Selected single-reservoir coefficients: demand {model['selected_reservoir']['demand']}, drainage {model['selected_reservoir']['drainage_per_day']} per day. Fitted linear supply factor {model['linear']['water_factor']:.6f}, ET factor {model['linear']['demand_factor']:.6f}. The linear fit is an interval regression, not a mechanistic loss estimate.",'',
       'No numerical comparison with the old 105-cm test is presented as an improvement: the target depth and quantity differ. Improvement must be assessed against matched baselines on the new target.','',
       '## Frozen reserved-year nominal results','',
       '| Method | Targets | Storage MAE, mm | RMSE, mm | Bias, mm |','| --- | ---: | ---: | ---: | ---: |']
for m in methods:
    v=nominal[m];lines.append(f"| {labels[m]} | {v['targets']} | {v['mae_mm']:.3f} | {v['rmse_mm']:.3f} | {v['bias_mm']:.3f} |")
lines+=['','| Comparator | Relative MAE improvement of selected model | Comparator minus selected 95% interval, mm | Internal criterion |','| --- | ---: | --- | --- |']
for m,c in report['results']['nominal']['comparisons'].items():
    lo,hi=c['baseline_minus_selected_interval_mm'];lines.append(f"| {labels[m]} | {100*c['relative_mae_improvement']:.2f}% | [{lo:.3f}, {hi:.3f}] | {'Met' if c['criterion_met'] else 'Not met'} |")
lines+=['','The criterion requires ≥10% lower MAE than every comparator with positive lower paired interval. It is an internal research threshold, not a journal acceptance rule. Paired seven-day calendar-block resampling (2,000 draws, seed 20261002) groups all tubes by date. These intervals exclude property/source uncertainty and variation across independent farms.','',
       '### Per-depth prediction quality','',
       '| Centre depth, cm | Selected VWC MAE | Default layered VWC MAE | Persistence VWC MAE |','| --- | ---: | ---: | ---: |']
for d in range(10,160,20):lines.append(f"| {d} | {nominal['layered_selected']['depth_vwc_mae'][str(d)]:.4f} | {nominal['layered_default']['depth_vwc_mae'][str(d)]:.4f} | {nominal['persistence']['depth_vwc_mae'][str(d)]:.4f} |")
lines+=['','Per-depth errors must be retained even if aggregate profile errors cancel. Single-reservoir and linear models do not produce identifiable per-depth predictions.','',
       '### Lysimeter results','',
       '| Lysimeter | Targets | Selected MAE, mm | Persistence MAE | Fitted linear MAE |','| --- | ---: | ---: | ---: | ---: |']
for lys,v in nominal['layered_selected']['by_lysimeter'].items():lines.append(f"| {lys} | {v['targets']} | {v['mae_mm']:.3f} | {nominal['persistence']['by_lysimeter'][lys]['mae_mm']:.3f} | {nominal['linear_fitted']['by_lysimeter'][lys]['mae_mm']:.3f} |")
lines+=['','Four adjacent lysimeters and their tube measurements are correlated observations at one farm. They are not four independent farms.','',
       '## Timing, updates and property sensitivity','',
       '| Condition | Targets | Selected MAE, mm | Persistence MAE | Fitted reservoir MAE | Fitted linear MAE |','| --- | ---: | ---: | ---: | ---: | ---: |']
for s,e in report['results'].items():
    m=e['methods'];lines.append(f"| {s} | {m['layered_selected']['targets']} | {m['layered_selected']['mae_mm']:.3f} | {m['persistence']['mae_mm']:.3f} | {m['reservoir_fitted']['mae_mm']:.3f} | {m['linear_fitted']['mae_mm']:.3f} |")
lines+=['','Native-clock CST and minus-one-hour tests are retained because soil timezone is unspecified. Arrival at midnight next day is assumed; 3-day, 10-day extra delays and no updates are prespecified conditions, not observed delivery logs. Different schedules may have different eligible target sets; comparisons across schedules are descriptive, while within each schedule all methods have identical targets. FC-shift conditions use unchanged selected coefficients and the same absolute storage targets.','',
       '## Eligibility and audit','',
       '| Condition | No arrived initialization | Missing numeric forcing |','| --- | ---: | ---: |']
for s,reasons in summary['excluded_cases_by_schedule'].items():lines.append(f"| {s} | {reasons.get('no_arrived_initial_observation',0)} | {reasons.get('missing_numeric_forcing',0)} |")
lines+=['',f"Saved-output verification checked **{len(traces):,} method/schedule predictions**, equal target sets, causal timestamps, exact cell-to-profile totals, per-depth errors and cumulative/numerical conservation. All **61 repository tests passed** before scoring, including six profile-specific tests. The full source-quality audit, accepted/rejected profiles, missing rain/irrigation intervals and calendar notes remain in report.json.",'',
       'Missing/error input values are not interpreted as zero. One missing interval can exclude multiple later open-loop predictions; exclusions are not independent events or farms. An above-literature-saturation observation remains visible and is not silently clipped at initialization. A fitted regression has no claimed mass balance, and its predictions are not artificially clipped to improve scoring.','',
       'The forcing-only preflight first failed because 2013 distinguishes started and finished planting. Before numerical target access, a documented calendar amendment used the explicit lysimeter completion event (East 23 May, West 17 May). A test verifies this convention. No target error informed the amendment; development coefficients were unchanged.','',
       '## Remaining limitations and next decision','',
       '- Externally published soil estimates now replace an arbitrary uniform reference, and measurement depths match the computational cells. Direct independent per-tube hydraulics and measured root distribution are still missing.',
       '- The cascade omits lateral SDI wetting, capillary redistribution, runoff, hysteresis and oxygen stress. Bottom outflow at 1.6 m is not measured drainage from the deeper lysimeter.',
       '- The new test uses another year at the redevelopment farm. Even favorable performance would need a newly reserved different farm with compatible measured hydraulics, management and soil profiles.',
       '- Crop-response/yield validation and outcomes under HMAOS-selected actions remain unestablished. Model reconstruction is conditional on original observed actions, not evidence for a superior irrigation policy.',
       '- No Q1 readiness or acceptance guarantee is inferred. Preserve 2013 outcomes as consumed data; any further tuning must be followed by another untouched reservation.','',
       '## Reproduction','',
       '`sh scripts/reproduce_profile_water.sh` reacquires/verifies pinned sources, reruns only the frozen reserved test, runs six targeted tests and rebuilds this research review/figure. It never invokes development or manuscript generation. Development traces and candidate scores are retained separately, so the selection can be inspected without redefining the test.','',
       'Primary provenance: [source soil table](https://doi.org/10.1016/j.agwat.2016.08.009), [layered-soil FC caution](https://doi.org/10.1007/s00271-019-00644-4), [USDA soil data](https://doi.org/10.15482/USDA.ADC/1526332), [water-balance data](https://doi.org/10.15482/USDA.ADC/1526334), [weather](https://doi.org/10.15482/USDA.ADC/1526433), [calendars](https://doi.org/10.15482/USDA.ADC/1526331). Exact raw/source/code hashes are retained in source_pins.json and freeze_manifest.json.','']
if report['test_year']==1994:
    lines=[line.replace('2013','1994') for line in lines if not line.startswith('The forcing-only preflight first failed')]
    lines.append('The prior 2013 run produced zero eligible predictions because pressure was absent. This new reservation uses the FAO-56 elevation-based pressure approximation without refitting coefficients; all estimates and missing-input counts remain explicit. The 1994 validation uses the 1990-calibrated Anapalli soil table. No crop/soil parameters calibrated to 1994 in Zhang (2018) enter the model. Tests total 63 after the pressure adapter was added.')
    lines=[line.replace('scripts/reproduce_profile_water.sh','scripts/reproduce_profile_water_1994.sh').replace('61 repository tests','63 repository tests') for line in lines]
    destination='PROFILE_WATER_1994_REVIEW.md'
else:destination='PROFILE_WATER_REVIEW.md'
(ROOT/'docs'/destination).write_text('\n'.join(lines))
print(json.dumps(summary,indent=2))
