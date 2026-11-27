# Adaptive repair protocol — 1 October 2026

This is a research protocol, not manuscript text or an acceptance promise. Belgian 2021–2023 and Cook 2014–2015 results are consumed development data. All previous losses remain reported. No farm trial is available.

## Reserved external archive

Reserve the Spanish processing-tomato sensor series in Zenodo record 17598316, version v2, DOI 10.5281/zenodo.17598316, for independent-domain testing. Only its metadata and data dictionaries may be inspected before the algorithm freeze. Its authors' interventions are not HMAOS interventions. Their yield/water comparisons cannot be attributed to HMAOS. If the dictionary provides only modeled/aggregated values rather than dated observed moisture, record ineligibility; do not silently substitute another successful archive. Sensor calibration, quality flags and actual ingestion timestamps must be audited.

## Prediction repair

Use a sensor-only dated interface so all compared predictors receive identical evidence. Latest soil observation must precede the decision and have arrived under a fixed next-day arrival assumption; additional delays 0/1/3 days are explicitly controlled scenarios. Retain natural gaps, a maximum 30-day age, and no interpolation of targets. Predictions for all eligible dates are recorded, even when advice is withheld.

Fixed experts: persistence; damped trend (half the slope of the last three arrived readings, clipped to ±0.02 VWC/day); bias-corrected persistence (median of the last 20 arrived signed persistence errors, clipped to ±0.03); and the proposed mixture. Mixture weights use the last 60 arrived absolute errors for each expert with temperature 0.005 VWC. Before 20 arrived forecasts use persistence. A rolling winning expert is an additional simple baseline. Clip all predictions to [0,1]. No test outcome or future label selects a model or parameter. Experts, mixture and winner each receive separately calibrated intervals using their own arrived errors.

## Uncertainty repair

Compare a fixed empirical 90% interval with adaptive empirical calibration. Both retain the last 60 arrived absolute errors, require 20 labels, and use a finite-sample quantile. The adaptive miscoverage level starts at 0.10 and updates on each arrived forecast by alpha <- clip(alpha + 0.01*(0.10-miss), 0.01, 0.50), using the interval actually recorded before its outcome. This is an empirical dependent-data diagnostic; no distribution-free guarantee is claimed. A missing or unbounded interval is explicit and cannot count as safe zero risk.

Primary prediction endpoint: MAE on the same eligible measured dates, reported per source and series. Proposed advantage requires at least 5% lower MAE than each declared simple comparator on the external archive, not just the worst comparator. Report RMSE, bias, counts, and failures. Primary uncertainty diagnostic: interval coverage on all labeled eligible predictions after warm-up, nominal 90%, with 85%–95% an engineering assessment band. Report per series, mean width and calibration error, not just accepted predictions. An advantage requires narrower intervals than the fixed method while meeting the band. This threshold is not agronomic safety evidence.

Operational advice requires interval half-width <=0.03 VWC. Compare risk and advice coverage with the same controller, threshold and caps. Additional ranking curves at 40/60/80% of interval-bearing dates are descriptive offline comparisons, not deployable thresholds or future-aware advice. Absolute error >0.03 remains an engineering event, not proof of crop harm. Missing targets have unknown risk.

## Architecture and resource repair

Implement a separate joint allocation module that minimizes the worst unmet fraction of admissible requests under a shared water limit. Compare proportional filling, sequential filling and the joint allocator under identical evidence, per-plot caps and budget. Numerical optimality and permissions can be tested; illustrative VWC-to-water conversions and constructed budgets cannot establish farm water savings. Record action differences and objective differences separately from harvest effects. Novelty over known optimization methods is not assumed.

## Reference quality and outcomes

Acquire the paired sensor/manual-sample calibration archive DOI 10.48804/M6WKTN. It is related to the consumed Belgian archive and cannot be called an independent farm test. Audit repeated measurements, units and spatial/depth support. Calibration can diagnose measurement error but cannot turn a 15 cm point sensor into a validated root-zone measurement. Freeze its grouped split after reading only its README/header and before scoring.

Retain the failed crop-response and Texas-transfer evaluations. No revised model may be called validated using the same inspected test targets. Public data can support prediction and model validation; HMAOS efficacy remains unavailable until a real intervention records delivered water and crop outcomes. Code and source hashes must be committed before external outcomes are scored. Freeze is internal, not external preregistration.

### Source-schema amendment before scoring

The tomato dictionary and first two CSV header rows show seven separate timestamped blocks, each with three probes at 20 cm. Require at least two range-valid probes (0–1 VWC) per timestamp and at least 12 distinct timestamps for a daily mean. Identical duplicate timestamps are deduplicated; conflicting timestamps excluded and counted. Keep calendar gaps, with the first 14 calendar days used only as context. Parse each block's own timestamp; CP4 shares the CP3 timestamp columns. No agronomic threshold or meter/yield columns enter the forecast. Detect seven consecutive near-identical daily means causally and report a subgroup diagnostic; do not treat absence of a flatness warning as confirmation of sensor truth.

For paired Belgian calibration, a case is withheld if SHA256(str(case)) interpreted as an integer modulo five is zero. Fit a pooled affine sensor-to-manual-reference map using 2021 non-withheld cases, calibrate its empirical 90% error interval on 2022 non-withheld cases, and score 2023 non-withheld cases and all years of withheld cases separately. Require complete finite mean-sensor/manual pairs in [0,1]; count and remove identical case/date duplicates, reject conflicting duplicates. The same-date identity mapping is the comparator. This is measurement calibration, not temporal forecasting or proof of independent farms; 15 cm sensor and 0–30 cm sample supports differ.

## Decision rules

Do not adjust thresholds to make this external test positive. Mark each blocker as improved, unresolved, or externally dependent based on the retained outputs. Reserve a further untouched archive for any subsequent revision. Generate a research review and readiness checks only; do not generate or edit a manuscript.
