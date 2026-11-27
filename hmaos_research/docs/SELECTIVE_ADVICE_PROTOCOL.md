# Frozen protocol: dated soil-water prediction and selective advice

This is a research protocol, not manuscript text. Freeze before reading the new sensor outcomes. Dataset metadata and README were inspected to determine units, measurement timing and partitions; sensor values have not been inspected. This is an internal timestamped protocol, not external preregistration. Earlier US HMAOS outcomes were known.

## Data and independent partitions

Source: Hendrickx et al. (2025), KU Leuven RDR, DOI 10.48804/FQAAAM, version 1.0, CC-BY-4.0. Archive includes TEROS 10 sensor readings at 15 cm, manual samples to 30 cm, recorded irrigation and daily meteorology. Precipitation includes publisher radar gap-filling; ETo is calculated from station weather. Original ingestion logs, exact coordinates and field identifiers are absent.

- Development: 2021 records outside Herent.
- Calibration: 2022 records outside Herent.
- Untouched chronological test: 2023 outside Herent.
- Untouched location test: all 2021–2023 Herent records; no Herent values enter model fitting, uncertainty fitting or threshold selection.
- Municipality is the available grouping proxy; modules, dates and probes do not establish independent farms. Repeat locations across years remain dependent.

## Target and time contract

Primary target is the mean of valid published VWC readings across the module's three 15 cm probes and the decision day's timestamps. It is a sensor-derived daily mean in m3/m3, not a root-zone water store, unbiased true soil water, harvest, or agronomic correctness label. Retain natural missing targets; never interpolate them. Manual 0–30 cm samples have a different support and are not interchangeable primary targets.

Decision occurs at the start of local calendar day. Daily observations arrive next morning, an explicit assumption. Only records dated strictly before the decision and arrived by it are usable. Predict the current day's daily-mean VWC; current-day weather, delivered irrigation and moisture are withheld. Nominal soil delay is zero extra days; secondary scenarios add 1 and 3 days to soil arrivals only. Meteorological arrival remains next morning. These delays are constructed scenarios, not identified natural delivery failures.

Daily means require at least 12 distinct measurement timestamps and at least two valid probes per timestamp. Filter VWC outside the publisher-recommended 0.01–1 range. Conflicting duplicate timestamps are excluded and counted. Restrict to days on/after documented planting, up to 180 days after planting or the next planting on the same module, whichever occurs first. This is an evaluation window, not a documented harvest period. Both target-present and target-missing dates are retained. A source-recommended calibration derived from this dataset is not used because it could introduce held-out information; use published generic-calibration VWC and acknowledge measurement error.

## Predictors and fitting

Compare persistence, a last-three-available-observation linear trend, and a ridge-regression increment predictor. Ridge penalty is fixed at 10; standardization uses development values only. Features are last VWC, observation age, prior available slope and variability, known cumulative rain/irrigation/ETo since the last soil date, preceding-seven-day weather means and variability, and cyclic day-of-year. No crop outcome or future management is a predictor. Clip predicted VWC to 0.01–1.

Use temporal early 60% versus late 40% partitions within each development module-year to construct honest development residuals for risk-model fitting. Final predictor fits all development records only. Training includes nominal and labeled soil-delay cases; repeated targets across scenarios are not independent observations. No hyperparameter search against calibration or test errors is permitted in this version.

Two fixed ridge log-absolute-error models use those honest residuals: uncertainty-only features (recent soil variability, slope, prior weather variation and size of predictor correction); combined features additionally contain explicit observation age and development-support distance. Penalty is 10. Clamp predicted error scale to 0.001–0.5. Calibration normalized residuals give nominal 90% prediction widths using a finite-sample order statistic. These are empirical diagnostics: temporal dependence and location shift prevent an unconditional conformal or selective-risk guarantee.

## Gates, common controller and resource limits

All gates use the same final ridge predictor and eligibility checks. Compare no gate; age limits 1, 3 and 7 days; uncertainty-only gate; age-plus-uncertainty gate. Learned gates select among 21 calibration score quantiles, maximizing issued fraction subject to empirical error risk <=0.10 in every available calibration municipality, with at least 20 scored issued records per group. A candidate must also have prediction half-width <=0.03 m3/m3. If none qualifies, abstain everywhere. Screening on calibration is not a deployment guarantee. Freeze both thresholds before scoring either test partition.

Primary error event: absolute error >0.03 m3/m3. This is an engineering tolerance referenced to typical TEROS 10 generic mineral-soil accuracy, not a crop-safety threshold; sensor measurement error remains unresolved. Prespecified descriptive sensitivities use 0.02 and 0.05. Thresholds are not reselected for these tolerances.

Every issued arm uses the same illustrative controller: request max(0, (0.25 - predicted VWC) * 150 mm), capped at 8 mm/day and 350 mm per module-year. The 0.25 target and 150 mm conversion are experiment assumptions, not calibrated root-zone irrigation requirements. Issued zero-water advice counts as advice. No recommendation is applied to the farm or replay environment; delivered historic water is only a dated predictor. Cap compliance tests software permissions, not water savings. The HMAOS pathway and simple pathway given the same predictor and combined gate must be compared for exact equivalence.

## Metrics, uncertainties and decision point

Report denominator across all evaluation dates; evidence-eligible counts; target-present counts; issued coverage across all dates; target-scored issuance; conditional error event risk; MAE/RMSE; nominal interval coverage/width; by municipality, year, age and delay; exact matched-gate actions; resource violations; runtime. Missing-target selection is a limitation; report labeled-date versus all-date coverage separately. Fixed-age curves and uncertainty score sweeps are descriptive; highlight frozen operating points.

Bootstrap whole municipality groups for pooled descriptive intervals and paired differences (1,000 draws, seed 20261002). Only four locations exist, so intervals cannot establish population-wide farm performance. Within-location summaries stay descriptive. Report zero issued targets as undefined risk, never zero risk. Report individual predictions, cutoffs, exclusions, source/code hashes and frozen model parameters.

Success requires an observed risk/coverage advantage over credible simple gates on untouched targets, without concealing coverage losses, prediction failures or between-location reversals. Equal or unfavorable results are retained. No fixed percentage gain, first-ever claim, crop-benefit claim or Q1 acceptance promise is an objective.

## Review gates

1. Audit source units, windows, partitions and missingness before fitting.
2. Check dated predictors for leakage and evaluate development-only residual construction.
3. Freeze predictor, risk models and thresholds before opening test scores.
4. Evaluate all fixed policies once; retain every location/scenario result.
5. Decide what is supported; any post-test algorithm revision requires new untouched evaluation data.

References: [Dataset](https://doi.org/10.48804/FQAAAM); [manufacturer specifications](https://metergroup.com/products/teros-10/); [dataset calibration paper](https://doi.org/10.5194/soil-11-435-2025).

## Amendment before test scoring: stronger simple uncertainty comparator

After development/calibration fitting, the uncertainty-only policy had no qualifying threshold. Before any held-out scoring, add an age-stratified calibration comparator using the same final predictor. Fixed bins: 1, 2, 3, 4–7, 8–30 days. In each bin take the largest municipality-specific finite-sample 90% absolute-error quantile. Require at least 20 calibration targets in each calibration municipality; otherwise the bin abstains. Issue only if this radius <=0.03. This strengthens the baseline without changing HMAOS parameters or examining test performance. Initial model freeze commit: 48ba7c0. Retain this amendment and its timing in the execution report.
