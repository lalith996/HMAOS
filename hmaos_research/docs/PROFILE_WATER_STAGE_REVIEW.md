# Soil-property and profile-depth repair: stage review

## Current decision

The profile model has been rebuilt and tested as software. **Revised-model superiority on untouched observations has not been established.** The first reserved year produced no eligible predictions; the replacement reservation failed its metadata gate before numerical soil-water outcomes were accessed. No manuscript was edited.

## Completed work

1. **Published soil parameters with explicit pedigree.** Anapalli et al. (2016), Table 2, supplies horizon-specific field capacity, wilting point and saturation. Its nearby measurements and pedotransfer estimates were refined using 1990 water content. These are externally published estimates independent of our 2016/2018 selection; they are not direct hydraulic measurements of each evaluation tube. Printed horizon gaps are resolved through an explicit contiguous-boundary assumption.
2. **Matched profile geometry.** Readings at 10, 30, …, 150 cm represent eight assumed 20-cm cells over 0–160 cm. Point readings approximate cell means; they do not measure entire cell volumes. Horizon overlap weights provide the corresponding storage limits: field capacity 414.270 mm, wilting point 275.400 mm, saturation 646.380 mm. This removes the previous 105-cm target and arbitrary uniform reference moisture. Old and new MAEs use different targets and cannot be compared as an improvement.
3. **Layer water accounting.** Rain and irrigation enter documented layers. Finite drainage permits water above field capacity; bounded root uptake and a separate surface evaporation term replace immediate clipping. The numerical balance is checked. This is a simplified cascade, not a validated Richards-equation model. It omits upward/lateral flow, emitter geometry, runoff and hysteresis. Root growth remains an assumption.
4. **Development evidence only.** All inspected Texas 2016/2018 observations are development data. The selected layer model uses demand multiplier 0.8, drainage rate 0.1 per day and uniform root weighting. Its balanced development storage MAE is 17.175 mm. This is a selection score, not held-out validation or evidence of farming benefit.
5. **Separate weather repair.** The new adapter prefers recorded pressure and permits the independently specified FAO-56 altitude pressure approximation when pressure is absent. It keeps other weather gaps missing and counts approximations. The first test's frozen adapter, code and outputs remain unchanged.
6. **Metadata gate before outcomes.** The new gate distinguishes absent clock columns, blank entries and `#N/A`. Source checksums, unchanged transferred coefficients and the first freeze are verified. Tests cover conservation, exact horizon geometry, timing/arrival causality, missing forcing, FAO pressure, outcome-independent metadata checks and calendar conflicts. **68 tests passed.** These demonstrate implementation behaviour, not field accuracy.

## Reservation outcomes

| Reservation | What was inspected | Outcome | Scientific status |
| --- | --- | --- | --- |
| Bushland 2013 | Frozen code, weather and numerical soil profiles | Missing pressure under the original strict adapter: zero eligible predictions | Outcomes are now consumed; no MAE or confidence interval |
| Bushland 1994 | Weather, management calendars, source schemas and clock metadata only | East has no clock column; West has no usable clocks | Numeric soil-water values remain uninspected; primary accuracy test stopped |

West clock metadata comprise **3,216 blanks** and **2,304 `#N/A` entries**, with zero recorded clock rows. The source dictionary explicitly declares `#N/A` as missing. Weather has 35,040 valid intervals, all with recorded pressure; the pressure fallback is not exercised on 1994. Management forcing also contains genuine missing rain and irrigation intervals. They remain missing, never zero-filled. A nonzero weather count alone would not establish complete forcing for each prediction.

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
