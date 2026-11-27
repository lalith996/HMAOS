# Frozen-coefficient, timestamp-supported external maize test

2 October 2026. Implements the earlier reservation of Bushland 2016/2018 maize. Source headers, field dictionaries, timestamps, tube maps and calendars have been inspected; no numerical soil-water target has been parsed or scored. The outcome parser runs only after the final freeze. All Colorado results, including 2009/2010, are consumed; no coefficient is changed using them in this stage.

## Scope and declared source geometry

Test all four Bushland lysimeters in both years, using the two neutron-probe tubes in each lysimeter as separate correlated measurement series. These are one external farm, not sixteen farms. Texas sunflower outcomes at this farm were previously inspected; this is a different geographic site from Colorado with untouched maize seasons, not an entirely unknown site.

Use calibrated raw VWC columns and documented measurement clocks. Integrate a fixed **0–105 cm** profile: 200 mm layer weights at sensing centers 10/30/50/70/90 cm and 50 mm at 110 cm. This assumes piecewise constant layer VWC, with a partial last layer; it is a declared rebinning approximation. Require all six depths and a unique clock in each date/tube profile. Invalid/missing readings or clocks are excluded and counted without interpolation. Limit to dates at or after logged planting and before 1 November. Require lysimeter location labels; do not replace them with surrounding field readings.

Group profiles by date, clock and tube; multiple complete profiles on a day can remain separate timestamped observations. Identical duplicate depth rows are deduplicated; conflicting duplicates invalidate their profile. This source-adapter rule is fixed before outcome parsing.

Define deficit as max(0, 346.5 mm − measured profile storage), using the **declared reference VWC 0.33**, inherited from the earlier Bushland 1.5 m/495 mm reference. This is not an independently measured per-depth field-capacity calibration. Count above-reference profiles and preserve raw storage. This reference assumption affects model stress and is a remaining limitation; do not tune it to new outcomes.

## Time alignment and frozen-model discretization amendment

The source station and water-balance clocks are Central Standard Time, with timestamps marking the end of 15-minute intervals. Soil dictionaries provide hh:mm, but do not explicitly confirm the soil clock timezone. Primary assumes the same CST convention; also report a prespecified **minus-one-hour soil-clock sensitivity** to represent possible daylight-saving notation. Do not select the better convention.

Use only forcing intervals whose end is at or before the measurement clock rounded down to the preceding quarter hour. Record target and anchor offsets (less than 15 minutes). The target is observed at its actual clock; model state is at the immediately preceding complete interval. These are approximate aligned measurements, not exact within-interval ground truth. No forcing from a later completed interval may enter a prediction.

Source reference grass ETo is not supplied in the station workbook. Calculate short-grass reference ET from the observed 15-minute solar irradiance, RH, temperature, 2-m wind and pressure using [FAO-56 hourly Equation 53](https://www.fao.org/4/x0490e/x0490e08.htm), scaling radiation and the hourly aerodynamic term to 0.25 hours. Use site latitude 35.186714 N, longitude 102.094189 W, elevation 1170 m and CST central meridian 90 W. Use the last available 2–3-hour-before-sunset cloud ratio at night, initially 0.75. Reference ET cannot be negative; negative solar readings are clipped to physical zero and counted. Missing/invalid meteorology remains missing, with no weather replacement invented by this project. Published source QA/gap filling remains part of the source provenance.

**Before-outcomes discretization amendment:** the reserved daily model code and all fitted coefficients remain unchanged, but timestamped evaluation requires a quarter-hour integration kernel. The new kernel uses the same process equation and coefficients, normalizing stress-threshold ET to a daily-equivalent rate. The 24-hour kernel limit must match the old step numerically. The integration timestep, rate normalization, and zero evaporation-memory restart at each assimilated observation differ from the earlier daily replay; do not call this an identical-executable transfer. Freeze this extension before target parsing. The selected physical family remains the development-selected single coefficient; no model selection on Bushland is allowed.

## Measurements, management, and comparison

Assume each observation is released at midnight of the next calendar day, with separate nominal, three-extra-day-delay, and no-update schedules. Historical observation delivery times are absent. At each target, initialize/reconstruct from the latest arrived earlier measurement (first arrived measurement for no-update). Current/future measured soil water cannot enter prediction.

Use published **15-minute quality-controlled water-balance rain and irrigation**, with explicit numeric zero preserved. `#N/A`, empty/non-numeric cells, negative inputs and absent intervals remain missing. Exclude a prediction when any intervening required forcing is missing, with its first missing timestamp recorded. A later arrived observation can restart a new reconstruction interval. Apply the same eligibility to all methods. Cross-check complete subdaily water totals against the source daily totals. These water inputs derive from independently calibrated lysimeter mass changes; soil targets derive from neutron-probe readings. Do not use lysimeter measured ET, counterweight adjustments, soil-profile changes, manual source crop coefficients, or target-derived modelled soil water as primary forcing.

Pre-freeze forcing-only audit found daily versus summed subdaily discrepancies up to 0.487 mm (2016) and 1.113 mm (2018). Retain these in the input audit; do not replace the timestamped record with daily amounts or choose a correction based on target errors. They remain source uncertainty. No soil-water outcomes were accessed by this forcing audit.

Compare frozen selected single balance, alternative evaporation balance, uncalibrated single balance, development-fitted simple linear balance, and persistence, with identical observed weather/water and arrival schedules. Resource advice and crop-yield models are not optimized or evaluated here. Keep daily-model parameters TAW, efficiencies and demand scales exactly as frozen on Colorado 2011–2013, including the original mean-year model selection.

## Metrics, uncertainty and decision

Report all eligibility counts, each year/lysimeter/tube, MAE/RMSE/bias, physical residuals, each clock and arrival sensitivity, no-update drift, and individual predictions. Primary criterion: selected nominal CST reconstruction has at least 10% lower MAE than every comparator in each year, with a positive lower descriptive paired seven-day moving-calendar-block interval (2,000 draws, seed 20261002), grouping all tubes by resampled dates. Use the same preexisting interval function. These are conditional within-farm intervals; they exclude field-capacity, time discretization, model-selection and source-error uncertainty. They are not guarantees or a Q1 journal rule. Do not refit or change exclusions after scores.

## Freeze, reproduction and claims

Freeze protocol, reservation, implementation, tests, imported process functions, existing frozen model, source-pins manifest and every raw workbook before scoring. Record full hashes, a local commit and the parsed input audits. Raw targets are parsed only during evaluate. Evaluation refuses changed files.

Pre-scoring implementation amendment: before any raw target parsing or evaluation, preserve the initial freeze as `initial_prescoring_freeze_manifest.json` and issue a new final freeze. The paired-comparison join now includes tube **and exact timestamp**, preventing a repeated same-day measurement from being matched to the wrong comparator. Location parsing tolerates source separators while retaining the two-letter quadrant. No outcome-driven change, parameter update, source filtering change or scoring occurred between freezes.

This can test conditional water-state transfer and known-timing robustness. It cannot prove crop-harvest response, HMAOS intervention benefits, water saving, profit, India generalization, agent necessity, novel physical equations or Q1 readiness. Retain every earlier failure.
