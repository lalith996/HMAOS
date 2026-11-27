"""Publish an auditable stage review, including unavailable validation."""
import json
from pathlib import Path
import re
from hmaos.profile_water import mapped_properties
from hmaos.sources import sha256

ROOT=Path(__file__).resolve().parents[1]
FIRST=ROOT/'results/profile_water'
SECOND=ROOT/'results/profile_water_1994'


def main():
    audit=json.loads((SECOND/'reserved_forcing_preflight.json').read_text())
    if audit['numeric_water_targets_read'] or audit['primary_timestamp_test_eligible']:
        raise ValueError('This report covers the metadata-blocked reservation only')
    if (SECOND/'freeze_manifest.json').exists() or (SECOND/'report.json').exists():
        raise ValueError('Unexpected outcome artifacts in metadata-only reservation')
    first=json.loads((FIRST/'freeze_manifest.json').read_text())
    for name,digest in first['hashes'].items():
        if sha256(ROOT/name)!=digest:raise ValueError(f'First frozen input or executable changed: {name}')
    pins=json.loads((SECOND/'source_pins.json').read_text())
    for name,pin in pins.items():
        if sha256(ROOT/name)!=pin['sha256']:raise ValueError(f'Source changed: {name}')
    original=json.loads((FIRST/'selected_model.json').read_text())
    transferred=json.loads((SECOND/'selected_model.json').read_text())
    for name in ('selected_layered','selected_reservoir','linear','default_layered','development_years'):
        if original[name]!=transferred[name]:raise ValueError('Reserved model coefficients changed')
    config=json.loads((ROOT/'configs/profile_soil.json').read_text())
    fc,wp,saturation=mapped_properties(config)
    summary=json.loads((FIRST/'verified_summary.json').read_text())
    if summary['trace_count'] or summary['saved_prediction_checks_exercised']:
        raise ValueError('First evaluation expected unavailable, not successful')
    log=(SECOND/'test_log.txt').read_text()
    matches=re.findall(r'Ran (\d+) tests',log)
    if not matches or not log.rstrip().endswith('OK'):raise ValueError('Passing test evidence missing')
    names=['src/hmaos/profile_metadata.py','src/hmaos/profile_weather.py',
           'tools/run_profile_water_1994.py','tools/build_profile_stage_review.py',
           'tests/test_profile_metadata.py','tests/test_profile_weather.py',
           'docs/PROFILE_WATER_SECOND_RESERVATION.md','docs/PROFILE_WATER_SECOND_PROTOCOL.md',
           'configs/profile_soil.json','results/profile_water_1994/source_pins.json',
           'results/profile_water_1994/selected_model.json',
           'results/profile_water_1994/reserved_forcing_preflight.json',
           'results/profile_water_1994/test_log.txt']
    manifest={'status':'blocked_before_numeric_outcome_access',
              'purpose':'source and implementation audit; NOT an accuracy-test freeze',
              'numeric_water_targets_read':False,'accuracy_evaluation_performed':False,
              'coefficient_transfer_verified':True,'first_freeze_unchanged':True,
              'unit_tests_passed':int(matches[-1]),
              'hashes':{name:sha256(ROOT/name) for name in names},
              'source_hashes':{name:pin['sha256'] for name,pin in pins.items()}}
    (SECOND/'preflight_manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    counts=audit['sides']['West']['clock_cell_counts']
    text=f'''# Soil-property and profile-depth repair: stage review

## Current decision

The profile model has been rebuilt and tested as software. **Revised-model superiority on untouched observations has not been established.** The first reserved year produced no eligible predictions; the replacement reservation failed its metadata gate before numerical soil-water outcomes were accessed. No manuscript was edited.

## Completed work

1. **Published soil parameters with explicit pedigree.** Anapalli et al. (2016), Table 2, supplies horizon-specific field capacity, wilting point and saturation. Its nearby measurements and pedotransfer estimates were refined using 1990 water content. These are externally published estimates independent of our 2016/2018 selection; they are not direct hydraulic measurements of each evaluation tube. Printed horizon gaps are resolved through an explicit contiguous-boundary assumption.
2. **Matched profile geometry.** Readings at 10, 30, …, 150 cm represent eight assumed 20-cm cells over 0–160 cm. Point readings approximate cell means; they do not measure entire cell volumes. Horizon overlap weights provide the corresponding storage limits: field capacity {sum(fc):.3f} mm, wilting point {sum(wp):.3f} mm, saturation {sum(saturation):.3f} mm. This removes the previous 105-cm target and arbitrary uniform reference moisture. Old and new MAEs use different targets and cannot be compared as an improvement.
3. **Layer water accounting.** Rain and irrigation enter documented layers. Finite drainage permits water above field capacity; bounded root uptake and a separate surface evaporation term replace immediate clipping. The numerical balance is checked. This is a simplified cascade, not a validated Richards-equation model. It omits upward/lateral flow, emitter geometry, runoff and hysteresis. Root growth remains an assumption.
4. **Development evidence only.** All inspected Texas 2016/2018 observations are development data. The selected layer model uses demand multiplier {original['selected_layered']['demand']}, drainage rate {original['selected_layered']['drainage_per_day']} per day and {original['selected_layered']['roots']} root weighting. Its balanced development storage MAE is 17.175 mm. This is a selection score, not held-out validation or evidence of farming benefit.
5. **Separate weather repair.** The new adapter prefers recorded pressure and permits the independently specified FAO-56 altitude pressure approximation when pressure is absent. It keeps other weather gaps missing and counts approximations. The first test's frozen adapter, code and outputs remain unchanged.
6. **Metadata gate before outcomes.** The new gate distinguishes absent clock columns, blank entries and `#N/A`. Source checksums, unchanged transferred coefficients and the first freeze are verified. Tests cover conservation, exact horizon geometry, timing/arrival causality, missing forcing, FAO pressure, outcome-independent metadata checks and calendar conflicts. **{int(matches[-1])} tests passed.** These demonstrate implementation behaviour, not field accuracy.

## Reservation outcomes

| Reservation | What was inspected | Outcome | Scientific status |
| --- | --- | --- | --- |
| Bushland 2013 | Frozen code, weather and numerical soil profiles | Missing pressure under the original strict adapter: zero eligible predictions | Outcomes are now consumed; no MAE or confidence interval |
| Bushland 1994 | Weather, management calendars, source schemas and clock metadata only | East has no clock column; West has no usable clocks | Numeric soil-water values remain uninspected; primary accuracy test stopped |

West clock metadata comprise **{counts.get('blank_clock_rows',0):,} blanks** and **{counts.get('not_available_clock_rows',0):,} `#N/A` entries**, with zero recorded clock rows. The source dictionary explicitly declares `#N/A` as missing. Weather has {audit['weather']['valid_station_intervals']:,} valid intervals, all with recorded pressure; the pressure fallback is not exercised on 1994. Management forcing also contains genuine missing rain and irrigation intervals. They remain missing, never zero-filled. A nonzero weather count alone would not establish complete forcing for each prediction.

The 1994 result is an eligibility finding, not a model failure or success. No outcome MAE, conservation check on predictions, confidence interval or superiority statistic exists for this reservation. The preflight manifest is an audit of this blocked stage, **not** an outcome-test freeze. Neither Texas reservation represents a new farm.

## What remains before a defensible validation claim

1. **Obtain a compatible public dataset at another site**, or documented source corrections for existing records: soil measurement dates and times, known depth support, source soil hydraulic properties, dated planting and crop information, and independent rain/irrigation/weather forcing. Resolve time zone and whether event amounts refer to interval start/end before accessing outcomes. Station pressure may use the declared FAO approximation; missing management amounts need genuine records, not guessed zeros.
2. **Reserve outcomes before model selection or prediction scoring.** First check schemas and timing metadata. Freeze coefficients, depth mapping, candidate comparisons, missing-data exclusions, metrics and uncertainty design. Keep all previously inspected years as development evidence. The 1994 VWC remains numerically uninspected, but exact-time primary testing is unavailable unless source times can be recovered independently.
3. **Run the unchanged model against matched baselines**, on identical eligible targets. Report depth-specific errors, storage errors, coverage/exclusions, delayed-input and open-loop failures. Cluster uncertainty by genuinely independent experimental units; adjacent lysimeters and tubes are not separate farms. The project’s 10% advantage criterion is an internal decision rule, not a journal requirement. If it fails, retain the result and obtain another independently reserved dataset before further tuning.
4. **Investigate remaining model assumptions on development evidence**, particularly tube-specific hydraulic variability, root depth, capillary rise and SDI wetting geometry. Improving software conservation cannot replace independent soil-water prediction validation.
5. **Evaluate decisions and crop response separately.** Water-model accuracy alone does not show HMAOS saves irrigation or improves yield/profit. Keep matched-policy comparisons, retrieval contribution and crop-response validation distinct. Without intervention observations, any farm benefit remains simulated.

## Reproduce and inspect

- `sh scripts/reproduce_profile_water.sh`: reproduces the frozen 2013 unavailable evaluation and its exclusions without fitting or manuscript generation.
- `sh scripts/reproduce_profile_preflight.sh`: runs metadata-only 1994 eligibility, the test suite and this audit; it does not parse numeric 1994 VWC or freeze/score outcomes.
- [Original unavailable-test review](PROFILE_WATER_REVIEW.md)
- [Second reservation](PROFILE_WATER_SECOND_RESERVATION.md) and [protocol](PROFILE_WATER_SECOND_PROTOCOL.md)
- [Replacement-site metadata screening](PROFILE_WATER_DATA_SCREENING.md): three public candidates, none yet accepted for primary scoring
- [Soil source table and calibration pedigree](https://doi.org/10.1016/j.agwat.2016.08.009)
- [FAO-56 pressure equation and Example 2](https://www.fao.org/4/x0490e/x0490e07.htm)

This stage strengthens model traceability and prevents an invalid validation claim. It does **not** establish independent-site prediction superiority, measured HMAOS farm benefits, Q1 submission readiness or acceptance.
'''
    (ROOT/'docs/PROFILE_WATER_STAGE_REVIEW.md').write_text(text)
    print(json.dumps({k:v for k,v in manifest.items() if k not in ('hashes','source_hashes')},indent=2))


if __name__=='__main__':main()
