# HMAOS blocker repair: executed research review

No manuscript was written or edited. This report records code changes, independent checks and unresolved evidence. Q1 submission readiness has not been established.

## 1. Prediction accuracy

Implemented persistence, damped trend, bias-corrected persistence, a rolling winning expert and an online mixture. Updates use only arrived previous observations. All experts receive the same inputs; context forecasts do not spend evaluation water budgets. Tested the frozen method on seven control points at one Spanish commercial tomato farm, [Zenodo v2](https://doi.org/10.5281/zenodo.17598316). The 637 nominal targets and 1,911 traces across delays are repeated dates/conditions, not independent farms.

| Added soil delay | Persistence MAE, VWC | Mixture MAE, VWC | Mixture improvement |
| --- | ---: | ---: | ---: |
| delay_0 | 0.004776 | 0.004686 | 1.90% |
| delay_1 | 0.007703 | 0.007742 | -0.51% |
| delay_3 | 0.011590 | 0.011960 | -3.19% |

Review: nominal error improves slightly. The two longer-delay cases lose to persistence. The declared 5% improvement over all simple predictors is not met. The nominal baseline-minus-mixture MAE moving-block interval is [-0.000043, 0.000233] VWC, crossing zero. The small gain is not a dependable superiority finding. These results are now consumed test information and cannot become a fresh test for a retuned model.

## 2. Location transfer

This adds a genuine different-country observed-sensor test to the Belgian/Cook evaluations. It remains one farm with multiple control points. No broad-location superiority is established. All seven points are retained, including weaker results. Prior Belgian/Cook failures remain intact.

## 3. Uncertainty

Implemented delayed adaptive error calibration alongside a fixed empirical interval. Nominal mixture adaptive coverage is 92.52% on 588 targets; fixed coverage is 92.86%. Adaptive mean width is 0.025342 VWC versus 0.025519, a 0.70% reduction. The nominal engineering coverage band is not met at every point (one is overconservative). Warm-up/unbounded dates remain excluded from finite-interval coverage and are counted explicitly.

Review: empirical behavior improves modestly; this is not proof of farm safety or a distribution-free guarantee. The clipped delayed update differs from theoretical algorithms. Adaptive calibration already exists; see [Gibbs and Candès, NeurIPS 2021](https://papers.neurips.cc/paper_files/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html).

## 4. Architecture and allocation

Implemented a joint policy minimizing worst unmet request fraction under the common budget and per-point caps. Requests use the forecast upper bound as a conservative engineering deficit. Applied the policy to measured-input-derived request sets under constructed budget fractions. It improves this objective over proportional allocation in 207/252 scenarios. Those 207 scenarios also change allocations. No cap violation occurs.

The new policy was routed through the existing HMAOS approval coordinator in 252 integration checks; 0 allocations changed during approval. Spatial indices are request identifiers only; no measured adjacency is inferred. The original roster and previous same-gate equivalence finding remain intact.

Review: a meaningful shared-resource decision mechanism now exists. It is known minimax water filling. Its mathematical objective improvement is not measured yield, water saving, agronomic fairness or proof that 18 agents are necessary. Target VWC, equal-area interpretation and 200 mm conversion are illustrative assumptions. Retrieval/GenAI and crop rotation gains remain unestablished.

## 5. Reference quality and sensor calibration

Acquired 402 sensor/manual pairs across 40 sensor-module cases in [KU Leuven calibration data](https://doi.org/10.48804/M6WKTN). Fixed groups before scoring; used 2021 for fitting, 2022 for error calibration, 2023 and withheld module groups for separate checks. Compared the pooled affine map with the raw sensor reading.

| Check | Pairs | Raw MAE, VWC | Calibrated MAE, VWC |
| --- | ---: | ---: | ---: |
| 2023 non-withheld cases | 88 | 0.04494 | 0.03224 |
| Withheld cases, all years | 78 | 0.05292 | 0.03023 |

Review: calibration materially reduces reference error. The same-date manual sample covers 0–30 cm and sensors measure a small volume at 15 cm; neither is error-free root-zone truth. The calibration 90% radius is 0.08281 VWC, much larger than the forecast's 0.03 engineering event. Predicting a sensor well does not ensure comparable accuracy against actual soil conditions. This related Belgian archive is not independent farm validation. Pooled calibration and measurement-error analysis were already studied by [Hendrickx et al., SOIL 2025](https://doi.org/10.5194/soil-11-435-2025).

## 6. Crop-response validation

Refitted the transparent water-stress/seasonal grain model using consumed Colorado 2012/2013 observations. Parameters and coefficients were frozen before evaluating [the separate 2011 maize experiment](https://doi.org/10.15482/USDA.ADC/1254006). This is an earlier-year, same-farm transfer check; it is not prospective temporal validation or a new independent site.

Protocol wording clarification: the frozen protocol says “12 development treatment means”; the frozen executable actually uses 12 treatments in each development year, or 24 year-treatment means, derived from 94 complete plot harvests (48 in 2012 and 46 in 2013). This clarification was recorded after scoring. No code, fitted coefficient or test outcome was changed to address the wording discrepancy.

| Yield predictor | MAE, kg/ha at 15.5% moisture |
| --- | ---: |
| Revised crop-response model | 1904.8 |
| Development mean | 3476.3 |
| Water-input regression, added post-test | 1991.6 |

The model reduces yield MAE by 45.21% against the mean, but only 4.36% against the stronger water-input regression. The latter comparison was added after inspecting primary scores and is explicitly exploratory. The model's signed yield bias is 1868.1 kg/ha. Report all 24 plots and six treatments, not just the favorable aggregate.

Water-deficit MAE is 35.4 mm versus 21.7 mm for the assumed initial-state baseline. This fails water validation. No treatment has a fully numeric daily management sequence; blank event cells were conditionally interpreted as no logged event. The source definitions do not establish zero versus missing. The initial 45 mm depletion and observation timing are also assumptions.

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
