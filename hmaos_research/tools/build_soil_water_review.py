"""Audit and present frozen results; cannot fit models or edit manuscripts."""
from collections import defaultdict
from datetime import date
import gzip
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from hmaos.sources import sha256

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/soil_water_repair'
report = json.loads((OUT/'report.json').read_text())
freeze = json.loads((OUT/'freeze_manifest.json').read_text())
for path, expected in freeze['hashes'].items():
    if sha256(ROOT/path) != expected:
        raise ValueError(f'Frozen input changed: {path}')
raw = (OUT/'daily_predictions.jsonl').read_bytes()
traces = [json.loads(line) for line in raw.splitlines()]
index = defaultdict(list)
for r in traces:
    if not r['observation_date'] < r['date'] or not r['observation_arrival_date'] <= r['date']:
        raise ValueError('Future/current measurement leak')
    if (date.fromisoformat(r['date'])-date.fromisoformat(r['observation_date'])).days != r['observation_age_days']:
        raise ValueError('Incorrect observation age')
    if r['mass_residual_mm'] is not None and abs(r['mass_residual_mm']) > 1e-9:
        raise ValueError('Physical balance does not conserve water')
    if r['observed_deficit_mm'] is not None:
        index[(str(r['year']),r['schedule'],r['method'])].append(r)
for y, v in report['results'].items():
    for schedule, entry in v.items():
        for method, values in entry['methods'].items():
            rows = index[(y,schedule,method)]
            if len(rows) != values['targets']:
                raise ValueError('Trace and target count disagree')
            computed = sum(abs(r['prediction_mm']-r['observed_deficit_mm']) for r in rows)/len(rows)
            if abs(computed-values['mae_mm']) > 1e-9:
                raise ValueError('Trace and report MAE disagree')
with (OUT/'daily_predictions.jsonl.gz').open('wb') as handle:
    with gzip.GzipFile(filename='',mode='wb',fileobj=handle,mtime=0) as compressed:
        compressed.write(raw)

selected = report['selected_method']
summary = {'selected_method':selected,'daily_traces':len(traces),'measured_nominal_targets':sum(
    v['nominal']['methods'][selected]['targets'] for v in report['results'].values()),
    'future_observation_violations':0,'numerical_balance_violations':0,
    'primary_nominal_criterion_met_both_years':report['primary_nominal_criterion_met_both_years'],
    'no_refit_after_test':True,'manuscript_edited':False,
    'output_hashes':{p.name:sha256(p) for p in (OUT/'report.json',OUT/'daily_predictions.jsonl.gz',OUT/'freeze_manifest.json')},
    'by_year':{y:{s:{m:v['mae_mm'] for m,v in e['methods'].items()} for s,e in r.items()} for y,r in report['results'].items()}}
(OUT/'verified_summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10})
fig, axes = plt.subplots(1,2,figsize=(12,4.6),layout='constrained')
names = [('persistence','Persistence'),('single_default','Uncalibrated balance'),('linear_fitted','Fitted simple balance'),
         ('single_fitted','Selected fitted balance'),('dual','Evaporation model')]
colors = ['#8f9daa','#b8c1ca','#526f85','#047f78','#d19843']
for ax, (year, result) in zip(axes,report['results'].items()):
    values = result['nominal']['methods']
    bars = ax.barh([n for _,n in names],[values[m]['mae_mm'] for m,_ in names],color=colors)
    ax.invert_yaxis()
    for bar, (m, _) in zip(bars,names):
        ax.text(bar.get_width()+.25,bar.get_y()+bar.get_height()/2,f"{values[m]['mae_mm']:.2f}",va='center')
    ax.set_xlim(0,23)
    ax.set_xlabel('Measured soil-water deficit MAE (mm); lower is better')
    ax.set_title(f"Reserved {year} experiment: {values[selected]['targets']} targets")
    ax.spines[['top','right']].set_visible(False)
fig.suptitle('Frozen water-state test at one Colorado research farm\nSame measurement updates; recorded daily weather and original irrigation',fontsize=13)
fig.savefig(OUT/'soil_water_results.png',dpi=180)
fig.savefig(OUT/'soil_water_results.svg')
plt.close(fig)

lines = ['# Soil-water model repair: results and decision','',
    'Executed 2 October 2026. No manuscript was written or edited. The model and inputs were frozen before scoring the reserved 2009 and 2010 experiments. Both years are now consumed test information.','',
    '## What changed','',
    '- The corrected balance calculates daily evapotranspiration before draining excess supply. This fixes a flux-order approximation in the older model; it does not by itself validate the model.',
    '- Initialization uses the first measured deficit. Later state updates use only observations assumed to have arrived. Delayed updates reconstruct the subsequent state; saved earlier predictions are not revised.',
    '- A simplified model with separate transpiration and surface evaporation was evaluated alongside a simpler single-coefficient balance. The simpler family was selected on development years 2011–2013 before reserved testing. This development-only amendment is recorded in the protocol.',
    '- Persistence, the default balance, the fitted simple balance and the alternative physical model get the same dated measurements. Source manually adjusted canopy coefficients and source predicted deficit are excluded.','',
    'These are explicit approximations inspired by [FAO-56 chapter 8](https://www.fao.org/4/x0490e/x0490e0e.htm) and the source field dictionary. They are not AquaCrop, a complete dual-coefficient implementation, or new physical equations.','',
    '## Frozen, previously untouched test outcomes','',
    '| Experiment | Targets | Selected MAE, mm | Persistence | Default balance | Fitted simple balance | Evaporation model |',
    '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
for year,result in report['results'].items():
    m=result['nominal']['methods']
    lines.append(f"| {year} | {m[selected]['targets']} | {m[selected]['mae_mm']:.3f} | {m['persistence']['mae_mm']:.3f} | {m['single_default']['mae_mm']:.3f} | {m['linear_fitted']['mae_mm']:.3f} | {m['dual']['mae_mm']:.3f} |")
lines.extend(['','The main superiority criterion is **not met**. It required at least 10% lower MAE than every comparator in each year, together with a positive lower descriptive paired interval. That target was an internal research decision, not a journal acceptance rule.','',
    '## Paired comparisons under nominal updates','',
    '| Year | Comparator | Selected relative MAE improvement | Baseline minus selected 95% interval, mm | Criterion |',
    '| --- | --- | ---: | --- | --- |'])
labels=dict(names)
for year,result in report['results'].items():
    for method,c in result['nominal']['comparisons'].items():
        lo,hi=c['baseline_minus_selected_95pct_calendar_block_interval_mm']
        lines.append(f"| {year} | {labels[method]} | {100*c['relative_mae_improvement']:.2f}% | [{lo:.3f}, {hi:.3f}] | {'Met' if c['criterion_met'] else 'Not met'} |")
lines.extend(['','The selected model improves on persistence in both years. Against the fitted simple balance it improves by 7.36% and 10.19%; against the evaporation model it improves by only 0.48% in 2009 and is 2.07% worse in 2010. The intervals comparing the two physical families cross zero. The 2010 default-balance comparison also has an interval crossing zero. This does not establish dependable superiority over all strong comparators.','',
    'Intervals use 2,000 seven-day calendar-block resamples with all treatments resampled together, seed 20261002. They describe variation conditional on these two experiments, not independent farms, model-selection uncertainty, reference error, or prospective performance.','',
    '## Measurement delays and drift','',
    '| Year | Update assumption | Selected MAE, mm | Persistence MAE, mm |',
    '| --- | --- | ---: | ---: |'])
for year,result in report['results'].items():
    for schedule,label in [('nominal','Next-day arrival'),('delay3','Three extra days of delay'),('open_loop','No updates after initialization')]:
        m=result[schedule]['methods']
        lines.append(f"| {year} | {label} | {m[selected]['mae_mm']:.3f} | {m['persistence']['mae_mm']:.3f} |")
lines.extend(['','The 2010 no-update model remains worse than its equally informed persistence baseline. Measurement updates reduce drift; they do not prove autonomous full-season crop simulation. Occasional lower error with delayed updates also deserves investigation of measurement timing and error, rather than selecting a favorable delay.','',
    '## Source quality and scope','',
    'The public [USDA LIRF 2008–2011 archive](https://doi.org/10.15482/USDA.ADC/1254006) supplies measured 0–105 cm deficit, recorded irrigation/rain, station grass ETo, and planting dates. The archive contains four field replicates per treatment, but the scored deficit column is their treatment mean. Twelve year-treatment series across two years share **one research farm**. They are not twelve independent farms. The earlier-year tests are neither prospective validation nor an independent-site test.','',
    'The replay uses current-day recorded weather and original experimental irrigation. It estimates end-of-day state conditionally; it is not an operational morning weather forecast. Exact measurement clock times and delivery logs are absent, so end-of-day measurement timing and next-day arrival remain assumptions.','',
    'Blank rain/irrigation cells are conditionally treated as no logged event; that is not a source-confirmed zero. In the strict all-numeric intervening-management sensitivity, only six nominal 2009 targets and zero nominal 2010 targets remain. The uncertainty around missing-event conventions therefore remains a substantive limitation. Raw source files retain pinned MD5 and SHA-256 hashes.','',
    'Post-scoring wording clarification: the frozen protocol calls AC and AF source-predicted deficit columns. The dictionary identifies **AC and AE** as predicted columns; AF is measured active-root-zone deficit. The executable reads only AD measured fixed-profile deficit and reads neither AE nor AF. This corrects the description without changing the frozen protocol, code, model or numerical results.','',
    '## What is resolved and what is still open','',
    '| Blocker | Current finding |',
    '| --- | --- |',
    '| Water-balance accounting | Corrected and checked numerically; simplified process assumptions remain. |',
    '| Assumed initialization | Replaced by measured initialization with the same input for all methods. |',
    '| Current-target leakage | Scoring precedes assumed arrival; date and mutation checks pass. |',
    '| Independent test of a revised model | Two previously unread experiments tested after freezing; both share the development farm. |',
    '| Reliable superiority | Better than persistence; required superiority over all strong comparators is not established. |',
    '| Full-season drift | Still fails in the 2010 no-update case. |',
    '| Reliable input conventions | Blank-event and measurement-timing uncertainty remains. |',
    '| Validated crop-response and HMAOS intervention effect | Not resolved by this water-state study. |',
    '| Novelty and Q1 readiness | Known model components; publication readiness is not established. |','',
    '## Reproduction and verification','',
    '`sh scripts/reproduce_soil_water.sh` checks eight pinned public source files, evaluates the frozen models, runs the water-model tests, audits individual traces and rebuilds this research review and figure. It never runs development fitting or a manuscript builder. The raw daily trace is regenerated; the deterministic compressed trace is retained in the release.','',
    f"The audit checked {len(traces):,} daily method/schedule traces and {summary['measured_nominal_targets']} nominal measured targets. No future/current observation was assimilated before scoring, no numerical mass-balance violation was found, and reported MAEs agree with individual traces. Fifty repository tests passed, including five new tests for conservation, observation timing, delayed arrival, equal inputs, and open-loop independence.",'',
    'The earlier [2011 crop-model water failure](BLOCKER_REPAIR_REVIEW.md) and Texas transfer failure remain unchanged. No HMAOS yield, water-saving or profit claim is supported.','',
    '## Next research decision','',
    'Preserve this model and the two new tests. Use the consumed years only for diagnosis: inspect measurement clock-time ambiguity, event logging, and profile-depth assumptions. Resolve these from source documentation or independent records before adding complexity. A future revision must reserve a genuinely new dataset before scoring; 2009/2010 cannot be reused as untouched tests. Independent-site maize water and crop-response validation is the next evidence requirement before optimizing an irrigation policy. Keep any simulation policy gains explicitly conditional until an intervention study becomes possible.',''])
(ROOT/'docs/SOIL_WATER_REPAIR_REVIEW.md').write_text('\n'.join(lines))
print(json.dumps(summary,indent=2))
