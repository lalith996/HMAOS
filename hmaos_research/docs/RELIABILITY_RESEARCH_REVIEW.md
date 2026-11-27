# Research review: independent evidence policies

This is an execution/research log, not manuscript text. Manuscript files were not edited during this work.

## Stage 1 — Sources and target audit

Acquired [Belgian vegetable-field observations](https://doi.org/10.48804/FQAAAM), version 1.0, CC-BY-4.0, and [Cook Farm observations](https://doi.org/10.15482/USDA.ADC/1349683), public domain. Source checksums, file hashes and processing audits are retained. Belgium has 18 module-year series across four municipalities. These are not independent farms. Dataset coordinates and true field identities are absent.

Belgian readings were filtered under the published range rule, aggregated only with at least 12 distinct timestamps and two valid probes, and never interpolated. Primary targets are generic-calibration sensor-derived 15 cm VWC, not root-zone storage. Cook targets are source-calibrated 30 cm VWC at 42 locations on one farm. Neither archive records an HMAOS intervention.

Review: useful independent measured prediction targets obtained. Sensor conversion error, changing probe availability, irregular averaging and unrecorded ingestion times remain limitations.

## Stage 2 — Partitions and temporal architecture

Protocol 876adb7 preceded Belgian outcome inspection. Development used 2021 outside Herent; calibration used 2022 outside Herent; tests used 2023 and all Herent records. Initial freeze 48ba7c0; stronger comparator added before test scores (e75ce60); final frozen parameters committed in 6bafdc9. These are internal versioned protocols, not external preregistration.

Only earlier arrived inputs enter current predictions. Delays are controlled assumptions. Risk models used temporal development residuals; threshold selection excluded both test partitions. A mutation test changes held-out values without changing fitted parameters or thresholds.

Review: dated estimation, separated labels and reproducibility implemented. The original rule-derived oracle is no longer the only evaluation target.

## Stage 3 — Independent predictor result

| Test partition | Eligible measured targets, nominal | Persistence MAE, m3/m3 | Ridge MAE, m3/m3 |
| --- | ---: | ---: | ---: |
| 2023 outside Herent | 503 | 0.00871 | 0.01230 |
| Withheld Herent | 374 | 0.00740 | 0.01532 |

Review: the fitted predictor loses to persistence on both test partitions. Development late-block performance favored ridge, so this is a genuine transfer/year failure rather than a successful predictor claim. Revised methods must treat all inspected Belgian results as development information.

## Stage 4 — Frozen gate comparison

The event is absolute sensor-target prediction error >0.03 m3/m3. This engineering tolerance references generic sensor accuracy and is not an agronomic safety threshold. Risk is conditional on issued predictions with observed targets; all-date coverage has a different denominator. Missing-target outcomes remain unknown.

### Later-year test, nominal arrivals

| Method | All-date coverage | Scored issued targets | Error-event risk |
| --- | ---: | ---: | ---: |
| no_gate | 58.86% | 503 | 9.54% |
| age_1 | 44.08% | 487 | 9.03% |
| age_3 | 47.19% | 496 | 9.07% |
| age_7 | 50.39% | 500 | 9.40% |
| age_calibrated | 0.00% | 0 | undefined |
| uncertainty_only | 0.00% | 0 | undefined |
| combined | 40.88% | 418 | 5.74% |

### Withheld-location test, nominal arrivals

| Method | All-date coverage | Scored issued targets | Error-event risk |
| --- | ---: | ---: | ---: |
| no_gate | 73.15% | 374 | 6.95% |
| age_1 | 69.44% | 373 | 6.70% |
| age_3 | 70.00% | 374 | 6.95% |
| age_7 | 70.74% | 374 | 6.95% |
| age_calibrated | 0.00% | 0 | undefined |
| uncertainty_only | 0.00% | 0 | undefined |
| combined | 46.48% | 247 | 7.69% |

Review: the combined gate reduces risk at a coverage cost in the later-year test. At Herent it has lower coverage and higher risk than the one-day gate. Uncertainty-only and age-calibrated policies issue nothing after conservative calibration screening; their undefined risks cannot be called zero risk or strong successful comparators. Fixed freshness and ungated arms remain meaningful alternatives. The primary goal of transferable improved coverage at the declared error limit is not established.

The nominal 90% combined interval covers 84.69% of all scored chronological predictions and 65.24% at Herent. For issued Herent predictions it covers only 48.99%. Do not claim calibrated confidence under transfer. Municipality-bootstrap intervals involve only three groups for the chronological test; Herent has one group and no between-location interval.

## Stage 5 — Reviewed revision and external test

After the Belgian failure, protocol f3fb0bc fixed a persistence predictor and rolling arrived-error calibration. Online age normalization, error-only and age-binned alternatives were implemented with identical predictors, observations, warm-up and permissions. Test predictions can update future calibration only after their observed labels arrive. This is prequential adaptation, not a permanently fixed model that never sees external past labels.

Before first external scoring, quality audit found that conservative exclusion of a whole day for any hourly warning left only 173 of 17976 targets. Most exclusions were flatness warnings. Amendment 0f0d228 added a separate sensitivity retaining range-valid advisory-flagged readings; the strict primary analysis remained intact. External algorithm freeze 8dc9333 preceded scoring.

### Cook Farm strict primary quality, nominal arrivals

| Method | All-date coverage | Scored issued targets | Error-event risk |
| --- | ---: | ---: | ---: |
| no_gate | 11.02% | 118 | 5.93% |
| age_1 | 0.96% | 66 | 3.03% |
| age_7 | 3.78% | 105 | 4.76% |
| online_error | 0.17% | 29 | 0.00% |
| online_age | 0.17% | 29 | 0.00% |
| online_age_bin | 0.15% | 25 | 0.00% |

### Cook Farm advisory-flag sensitivity, nominal arrivals

| Method | All-date coverage | Scored issued targets | Error-event risk |
| --- | ---: | ---: | ---: |
| no_gate | 87.45% | 15137 | 0.22% |
| age_1 | 84.30% | 15109 | 0.22% |
| age_7 | 85.30% | 15135 | 0.22% |
| online_error | 77.16% | 13466 | 0.19% |
| online_age | 77.10% | 13466 | 0.19% |
| online_age_bin | 74.88% | 13438 | 0.19% |

The sensitivity has 15150 target dates, but these retain source warnings and cannot replace the strict primary comparison. Near-constant readings can make persistence artificially easy if they reflect malfunction; field truth is unavailable to resolve that. Original source QC and calibration are retrospective, with no logged historical availability.

Review: strict primary coverage is severely limited. The online age policy does not establish a useful advantage over online error-only. On nominal sensitivity targets, their scored counts and risks coincide. Better coverage than an unusable one-day gate under constructed delay is insufficient: broader simple gates also work. Show every delay, monitor/year and quality condition in the JSON report.

## Stage 6 — Architecture and resource checks

Both studies confirm equivalence of the HMAOS pathway and simpler pathway when given the same predictor and gate. Water and seasonal limits are respected, and external logged future-label leakage count is 0. The architecture still has no demonstrated additional allocation advantage.

The water conversion, VWC target and budgets are illustrative permissions checks. Recommendations never alter observed data. No water-saving, harvest, profit, crop-rotation or GenAI effect is measured. The earlier failed crop-response model remains unchanged and unvalidated.

## Stage 7 — Verification and reproduction

37 tests passed, including adversarial future-outcome changes, withheld-target fitting separation, delayed residual arrival, missing-input handling, common-gate equivalence and daily/seasonal caps. Source, data, protocol and code hashes are checked before evaluation. Individual decisions, exclusions and frozen parameters are retained. `scripts/reproduce_reliability.sh` reruns these studies and artifacts without manuscript generation or API keys. Direct public downloads are needed only when source caches are absent.

## Decision and remaining research

This work strengthens independent evaluation and identifies why earlier claims were unsupported. It does **not** establish Q1 submission readiness or a transferable superior decision policy.

1. Freeze any next revision using inspected Belgian/Cook data as development; reserve a new archive before assessing improvements.
2. Obtain better supported reference targets, sensor quality labels and meaningful observation-age variation. More weather or price records cannot supply these.
3. Diagnose depth/crop/location bias and compare local adaptation against strong simple predictors. Do not tune to a consumed holdout and call it validation.
4. Evaluate improvement at matched coverage and prespecified measured risk, with independent spatial groups and calibration diagnostics. Report ties and losses.
5. Establish an actual technical contribution over existing selective prediction/irrigation methods. A combination of existing gates and agents is insufficient by itself.
6. For farm-outcome claims, collect actual delivered water, harvest and costs after HMAOS-selected interventions. This cannot be completed with the present public archives.

No manuscript or submission claim was generated in this work. All favorable and unfavorable outcomes remain in the research record.
