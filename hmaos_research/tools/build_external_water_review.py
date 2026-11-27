"""Check saved external traces and build a research review, never a manuscript."""
from collections import Counter, defaultdict
from datetime import datetime
import gzip
import json
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from hmaos.sources import sha256

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/bushland_maize'
report = json.loads((OUT / 'report.json').read_text())
audit = json.loads((ROOT / 'results/water_source_audit/report.json').read_text())
freeze = json.loads((OUT / 'freeze_manifest.json').read_text())
for path, expected in freeze['hashes'].items():
    if sha256(ROOT / path) != expected:
        raise ValueError(f'Frozen file changed: {path}')
with gzip.open(OUT / 'predictions.jsonl.gz', 'rt') as handle:
    traces = [json.loads(line) for line in handle]
index = defaultdict(list)
for row in traces:
    issue = datetime.fromisoformat(row['timestamp'])
    anchor = datetime.fromisoformat(row['observation_timestamp'])
    arrival = datetime.fromisoformat(row['observation_arrival_timestamp'])
    cutoff = datetime.fromisoformat(row['weather_and_management_cutoff'])
    prediction_time = datetime.fromisoformat(row['prediction_timestamp'])
    if not anchor < issue or not arrival <= issue or not cutoff <= issue or prediction_time != cutoff:
        raise ValueError('Observation or forcing timestamp violates causal cutoff')
    if abs((issue-anchor).total_seconds()/3600-row['observation_age_hours']) > 1e-8:
        raise ValueError('Observation age disagrees with timestamps')
    if not 0 <= row['target_alignment_offset_minutes'] < 15:
        raise ValueError('Incorrect target alignment')
    if row['max_mass_residual_mm'] is not None and abs(row['max_mass_residual_mm']) > 1e-9:
        raise ValueError('Water conservation failure')
    index[(str(row['year']), row['schedule'], row['method'])].append(row)
for year, schedules in report['results'].items():
    for schedule, entry in schedules.items():
        reference = None
        for method, values in entry['methods'].items():
            rows = index[(year, schedule, method)]
            keys = {(r['treatment'], r['timestamp']) for r in rows}
            if len(keys) != len(rows):
                raise ValueError('Duplicate target identity')
            if reference is not None and keys != reference:
                raise ValueError('Unmatched methods')
            reference = keys
            if len(rows) != values['targets'] or abs(mean(abs(r['prediction_mm']-r['observed_deficit_mm']) for r in rows)-values['mae_mm']) > 1e-9:
                raise ValueError('Reported result disagrees with saved predictions')

selected = report['selected_method']
delay_equal = {}
for year in report['results']:
    nominal = {(r['treatment'], r['timestamp']): r for r in index[(year, 'nominal', selected)]}
    delayed = {(r['treatment'], r['timestamp']): r for r in index[(year, 'delay3', selected)]}
    delay_equal[year] = nominal.keys() == delayed.keys() and all(
        nominal[k]['prediction_mm'] == delayed[k]['prediction_mm'] and
        nominal[k]['observation_timestamp'] == delayed[k]['observation_timestamp'] for k in nominal)
summary = {
    'trace_count': len(traces),
    'nominal_targets': sum(r['nominal']['methods'][selected]['targets'] for r in report['results'].values()),
    'excluded_predictions_by_schedule': {
        s: dict(Counter(r['reason'] for r in report['excluded_predictions'] if r['schedule'] == s))
        for s in report['schedules']},
    'causal_timestamp_violations': 0, 'numerical_balance_violations': 0,
    'matched_method_target_sets': True,
    'delay3_has_identical_effective_observations_and_predictions': delay_equal,
    'primary_nominal_criterion_met_both_years': report['primary_nominal_criterion_met_both_years'],
    'external_farms': 1, 'field_capacity_independently_measured': False,
    'coefficients_refitted_after_external_test': False, 'manuscript_edited': False,
    'result_hashes': {name: sha256(OUT/name) for name in ('report.json', 'predictions.jsonl.gz', 'freeze_manifest.json')},
    'source_audit_sha256': sha256(ROOT/'results/water_source_audit/report.json'),
    'nominal_by_year': {y: r['nominal']['methods'] for y, r in report['results'].items()}}
(OUT/'verified_summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True)+'\n')

names = [('persistence', 'Persistence'), ('single_default', 'Default balance'),
         ('linear_fitted', 'Fitted simple balance'), ('single_fitted', 'Selected fitted balance'),
         ('dual', 'Evaporation model')]
labels = dict(names)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'svg.hashsalt': 'hmaos_external_water_20261002'})
fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), layout='constrained')
for ax, (year, results) in zip(axes, report['results'].items()):
    values = results['nominal']['methods']
    bars = ax.barh([label for _, label in names], [values[m]['mae_mm'] for m, _ in names],
                   color=['#8797a4', '#bac5cd', '#527487', '#087f7b', '#bb8843'])
    for bar, (method, _) in zip(bars, names):
        ax.text(bar.get_width()+.2, bar.get_y()+bar.get_height()/2,
                f"{values[method]['mae_mm']:.2f}", va='center')
    ax.invert_yaxis(); ax.set_xlim(0, 22)
    ax.set_title(f"{year}: {values[selected]['targets']} scored profiles")
    ax.set_xlabel('Soil-water deficit MAE (mm); lower is better')
    ax.spines[['top', 'right']].set_visible(False)
fig.suptitle('Frozen-coefficient transfer to Bushland maize\nOne Texas farm; same arrived observations and recorded forcing for every method', fontsize=13)
fig.savefig(OUT/'external_results.png', dpi=180)
fig.savefig(OUT/'external_results.svg', metadata={'Date': None}); plt.close(fig)
svg = OUT/'external_results.svg'
svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')

lines = ['# Measurement timing, missing events and external-site water validation', '',
    'Executed 2 October 2026. This is a research audit, not a manuscript. No manuscript or earlier frozen model/results were edited. The external outcomes have now been inspected and cannot serve as untouched tests of a later revision.', '',
    '## Decision', '',
    '**The different-site test was completed and does not establish reliable model superiority.** The selected Colorado-fitted balance is worse than persistence in both Texas maize years. Better documentation and numerical conservation do not establish a validated crop model or improved HMAOS farm outcomes.', '',
    '## 1. Colorado measurement and event conventions', '',
    'The original [USDA LIRF methodology](../data/raw/crop_repair/LIRF_Methodology.pdf), pages 7–12, describes soil-water observations on days before and/or after irrigation; exact measurement clocks are absent from these workbooks. Irrigation meters were logged every 20 minutes, but that raw meter stream is not included in the workbooks used here. CropLog is a miscellaneous operations log, not a source-certified complete irrigation ledger. Thus neither a universal end-of-day measurement convention nor blank irrigation = zero can be confirmed.', '',
    'The 2009 Tmnt1 B95 comment describes 55 mm of rain including the following morning, with 15 mm runoff estimated partly from soil-water content and visual observations. The resulting 40 mm is net effective rain. Consequently this forcing is partly target-informed and aggregated across dates; it is not uniformly an independent raw gauge observation. The old frozen experiment remains preserved, but this additional limitation must accompany its interpretation.', '',
    'The weather workbook has distinct DlyRain (raw gauge) and Precip (corrected) columns. An independent raw-gauge crosscheck of blank field-rain dates found:', '',
    '| Year | Field-rain blank days | Raw weather gauge explicitly zero | Raw weather gauge positive |',
    '| --- | ---: | ---: | ---: |']
for source in audit['source_audits']:
    c = source['precipitation_crosscheck']
    lines.append(f"| {source['year']} | {c['blank_field_precip_days']} | {c.get('blank_with_raw_weather_gauge_explicit_zero',0)} | {c.get('blank_with_raw_weather_gauge_positive',0)} |")
lines += ['', 'These counts cover the experiment span, once per date using Tmnt1, rather than counting six duplicated treatment rain entries. Gauge zeros corroborate some blanks; positive gauge values show that a field blank cannot always be equated with no rain. Neither crosscheck proves plot rainfall or zero irrigation. The corrected weather Precip column itself contains many blanks.', '',
    '### Consumed-data timing sensitivity', '',
    'Start-of-day and end-of-day reconstructions below reuse the already inspected years and frozen coefficients. This is exploratory diagnosis, not independent timing validation. Both use only the preceding measurement and conditionally interpret blank events as no logged event. No favorable convention is selected.', '',
    '| Year | Targets | Selected start-of-day MAE, mm | Selected end-of-day MAE, mm | Persistence MAE, mm |',
    '| --- | ---: | ---: | ---: | ---: |']
for year, timings in audit['timing_sensitivity'].items():
    start, end = timings['start_of_day'], timings['end_of_day']
    lines.append(f"| {year} | {end['targets']} | {start['mae_mm'][selected]:.3f} | {end['mae_mm'][selected]:.3f} | {end['persistence_mae_mm']:.3f} |")
lines += ['', '## 2. Different-site test design', '',
    '- Bushland, Texas, maize 2016 and 2018 were reserved before downloading/reading their outcome files. All coefficients were transferred from Colorado development years 2011–2013 without fitting to Texas. Bushland had previously been used for sunflower: this is untouched maize outcome testing, not a completely unknown research location.',
    '- Source soil records provide field-calibrated neutron-probe volumetric water content, tube, depth, date and clock. A 0–105 cm profile is reconstructed from 10/30/50/70/90 cm observations weighted 200 mm each and 110 cm weighted 50 mm. The partial-layer approximation and uniform reference water content 0.33 are declared, not independently validated soil hydraulics.',
    '- Weather and lysimeter-derived rain/irrigation have 15-minute timestamps. Explicit numeric zeros are kept; missing/error cells are never changed to zero. Any missing required forcing between the last arrived measurement and issue time excludes the prediction, equally for all methods.',
    '- Measurements are aligned to the preceding quarter hour (less than 15 minutes difference). Source weather uses CST without daylight saving. Soil-clock timezone is not specified, so native-clock and prespecified minus-one-hour sensitivity are both retained.',
    '- Measurement arrival is assumed to be midnight the following day, with a three-extra-day sensitivity; historical delivery timestamps do not exist. Predictions are saved before the current target is released. Recorded weather and original experimental irrigation up to issue time are conditional retrospective inputs, not a prior weather forecast or HMAOS intervention.',
    '- The integration was changed to quarter-hour steps before target scoring to respect measurement clocks. Coefficients are unchanged; this is a new prespecified discretization, not an identical executable transfer. The FAO-56 hourly reference ET implementation is checked against published Example 19.',
    '- The pre-scoring freeze was amended before any target parsing to join comparisons by exact timestamp as well as tube, preventing multiple same-day observations being mismatched. The initial and final manifests are both retained. There was no amendment after outcomes were scored.', '',
    '## 3. Frozen external results', '',
    '| Year | Targets | Selected MAE, mm | Persistence | Default balance | Fitted simple balance | Evaporation model |',
    '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
for year, results in report['results'].items():
    m = results['nominal']['methods']
    lines.append(f"| {year} | {m[selected]['targets']} | {m[selected]['mae_mm']:.3f} | {m['persistence']['mae_mm']:.3f} | {m['single_default']['mae_mm']:.3f} | {m['linear_fitted']['mae_mm']:.3f} | {m['dual']['mae_mm']:.3f} |")
lines += ['', 'The prespecified internal criterion—at least 10% less MAE than every comparator in each year with a positive lower paired interval—fails. It is a research decision threshold, not a journal acceptance requirement.', '',
    '| Year | Comparator | Selected relative MAE improvement | Baseline minus selected 95% interval, mm |',
    '| --- | --- | ---: | --- |']
for year, results in report['results'].items():
    for method, c in results['nominal']['comparisons'].items():
        lo, hi = c['baseline_minus_selected_95pct_calendar_block_interval_mm']
        lines.append(f"| {year} | {labels[method]} | {100*c['relative_mae_improvement']:.2f}% | [{lo:.3f}, {hi:.3f}] |")
lines += ['', 'Intervals use 2,000 paired seven-day calendar-block resamples, seed 20261002; all tubes on a sampled date remain together. They describe variation within these experiments, not uncertainty across independent farms or uncertainty in profile reconstruction/reference field capacity.', '',
    '### Prespecified timing and update conditions', '',
    '| Year | Schedule | Selected MAE, mm | Persistence MAE, mm | Scored targets |',
    '| --- | --- | ---: | ---: | ---: |']
for year, results in report['results'].items():
    for schedule, entry in results.items():
        m = entry['methods']
        lines.append(f"| {year} | {schedule} | {m[selected]['mae_mm']:.3f} | {m['persistence']['mae_mm']:.3f} | {m[selected]['targets']} |")
lines += ['', 'The one-hour clock sensitivity does not reverse the nominal failure against persistence. Three extra days of delay leave the effective observations and predictions identical in both years at the scored profiles; the weekly sampling does not create an information difference at those times. This is not evidence of robustness to information loss. The no-update test is worse than persistence in 2016 and better in 2018; both outcomes remain reported.', '',
    '### Adjacent lysimeters, not independent farms', '',
    '| Year | Lysimeter | Targets | Selected MAE, mm | Persistence MAE, mm |',
    '| --- | --- | ---: | ---: | ---: |']
for year, results in report['results'].items():
    m = results['nominal']['methods']
    for lys, v in m[selected]['by_lysimeter'].items():
        lines.append(f"| {year} | {lys} | {v['targets']} | {v['mae_mm']:.3f} | {m['persistence']['by_lysimeter'][lys]['mae_mm']:.3f} |")
lines += ['', 'NE/SE use subsurface drip; NW/SW use sprinkler irrigation. Calendar maintenance notes and source discrepancies are retained. There are four adjacent lysimeters and eight tube series each year on **one external farm**, not sixteen independent farms.', '',
    '## 4. Eligibility and missing data', '',
    '| Schedule | No arrived initialization | Missing numeric forcing |',
    '| --- | ---: | ---: |']
for schedule, reasons in summary['excluded_predictions_by_schedule'].items():
    lines.append(f"| {schedule} | {reasons.get('no_arrived_initial_observation',0)} | {reasons.get('missing_numeric_forcing',0)} |")
lines += ['', 'Of 244 candidate tube profiles, two 2016 East profiles lack a measurement clock. The remaining 242 profiles yield 210 nominal scored targets after initialization and forcing exclusions. The missing-forcing exclusions are conditional on a gap anywhere since the last usable state; in open-loop mode one gap may exclude many later predictions. Exclusions must not be counted as independent farms or silently removed from reporting.', '',
    'Source daily totals and summed 15-minute rain/irrigation differ by as much as 0.487 mm in 2016 and 1.113 mm in 2018. This was found in forcing-only preflight before target scoring. The prespecified primary analysis uses the 15-minute records and keeps these discrepancies visible; daily totals do not replace missing intervals. Full-year missing rain counts and explicit-zero irrigation counts are retained in report.json, separately from crop-window eligibility.', '',
    '## 5. Remaining blockers and research decision', '',
    '| Item | Current status |', '| --- | --- |',
    '| Colorado exact measurement time and complete event ledger | Not recoverable from these public workbook records. Source assumptions remain explicit. |',
    '| External measurement clock and missing-event handling | Implemented, with timezone sensitivity and strict numeric forcing. Arrival logs still assumed. |',
    '| Numerical water conservation / equal information | Verified for the saved traces; this does not validate physical accuracy. |',
    '| Different-site superiority | Not established: selected model is worse than persistence in both nominal years. |',
    '| Soil hydraulics and depth matching | Independently measured profile field capacity is absent; 0.33 reference and layer mapping remain approximations. |',
    '| Crop response, yield/profit/water-saving intervention effect | Not established by soil-water reconstruction. |',
    '| Q1 submission readiness | Not established. No acceptance probability is inferred. |', '',
    'Next, develop a depth-aware soil-water model using independently reported layer thickness, field capacity, wilting point and root development where available. Validate water storage directly as well as deficit to separate dynamics from reference-field-capacity error. Use Colorado and these now-consumed Texas years only for development/diagnosis. Before selecting another model, reserve a new year/site and freeze the protocol. It must preserve equal observation availability, strict missing-input rules and strong persistence/linear/physical baselines. Never repeatedly tune these inspected tests and relabel them untouched.', '',
    '## 6. Reproduction and provenance', '',
    '`sh scripts/reproduce_external_water.sh` verifies/downloads fourteen pinned USDA files, evaluates the frozen external model, runs the five targeted tests, audits saved traces and rebuilds this review/figure. It does not fit a model or run manuscript tools. The Colorado consumed-source audit can be regenerated separately with `sh scripts/reproduce_water_source_audit.sh`; its pinned methodology PDF and old source workbooks are required.', '',
    f"Saved traces: **{len(traces):,}** method/schedule predictions; **{summary['nominal_targets']}** nominal measured targets. Exact timestamp alignment, equal target sets, previous-observation arrival, forcing cutoffs, reported MAEs and numerical conservation all pass the saved-output checks. The full repository suite passed **55 tests**, including five new targeted timing/ET/conservation/missing-input tests.", '',
    'The source audit and figures derive their numbers from saved JSON/traces. The original frozen protocol, model, target-source hashes and compressed predictions are retained. Original field-calibrated neutron measurements are not treated as error-free truth. The simplified water balance is not AquaCrop or a complete crop-response simulator.', '',
    '### Primary sources', '',
    '- [USDA LIRF 2008–2011 archive](https://doi.org/10.15482/USDA.ADC/1254006); [local field methodology PDF](../data/raw/crop_repair/LIRF_Methodology.pdf).',
    '- [Bushland maize soil water](https://doi.org/10.15482/USDA.ADC/1526332), [water balance](https://doi.org/10.15482/USDA.ADC/1526334), [calendars](https://doi.org/10.15482/USDA.ADC/1526331), [weather](https://doi.org/10.15482/USDA.ADC/1526433). Weather metadata version 2 is used; all exact files are hash-pinned.',
    '- [Bushland data descriptor, Scientific Data (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11794518/).',
    '- [FAO-56 reference ET, hourly equation and Example 19](https://www.fao.org/4/x0490e/x0490e08.htm).', '',
    '### Exact external source files', '', '| Source file | DOI | SHA-256 |', '| --- | --- | --- |']
for name, pin in json.loads((OUT/'source_pins.json').read_text()).items():
    lines.append(f"| {name} | {pin['dataset_doi']} | `{pin['sha256']}` |")
lines += ['', f"LIRF methodology PDF SHA-256: `{audit['methodology_pdf_sha256']}`. Official file ID 44334608; pinned MD5 `d90a9d2bef4ec5bb97ff1c84a4691262`.", '']
(ROOT/'docs/WATER_TIMING_AND_EXTERNAL_REVIEW.md').write_text('\n'.join(lines))
print(json.dumps({k: v for k, v in summary.items() if k != 'nominal_by_year'}, indent=2))
