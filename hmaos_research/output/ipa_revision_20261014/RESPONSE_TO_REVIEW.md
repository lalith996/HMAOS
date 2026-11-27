# Response to review and research changes

We revised the work as an evaluation benchmark centred on evidence sufficiency and advice availability. The title and primary contribution no longer present the hierarchy as a demonstrated innovation. We retained the original equality result and negative component findings, added executable exploratory comparisons, and separated the main study from supplementary physical and retrieval diagnostics. The new results use previously inspected data and are not presented as independent confirmation or farm-outcome evidence.

## Main changes

The revised manuscript contains eight main figures and eight tables. A separate supplement retains eleven component figures and twelve tables, including the failed physical transfer, unscoreable profile tests and the limited BM25 result. The literature comparison verifies all fifteen DOI records in the review and relates each to the actual scope of the HMAOS evidence. Each numbered citation occurrence is mapped to its sentence or literature-table entry.

We added a shared selective-advice benchmark for persistence, trend and the original frozen ridge model. It evaluates freshness, empirical error-radius and decision-stability gates, a stronger soil-only persistence comparator, controlled recovery and fallback ablations. Common-input predictor comparisons remain separate from the soil-only eligibility comparison. Calibration uses the original 2022 calibration partition; the evaluated outcomes were already inspected before this revision.

The original seventy-two software tests and eight new tests passed together. Added tests cover interval boundaries, abstention without calibration, target invariance, past-only recovery, the no-recovery ablation and equal access for the age-only comparator. The analysis also checks calibration-only fitting and target invariance across the replay. These are implementation checks, not independent agricultural validation.

## Consequences of the added results

Persistence retains the nominal prediction advantage over ridge. A persistence stability gate has 37.01% all-date coverage and one disagreement among 581 scoreable recommendations under the illustrative 0.25 VWC policy, but misses 169 of 571 positive-reference opportunities. The lower selected disagreement cannot be called an unconditional improvement. A stronger soil-only ungated persistence pathway achieves 73.31% coverage compared with 63.41% under the common weather-dependent eligibility rule, exposing the cost of requiring weather inputs that persistence does not use. Only four of the 168 additional issued dates have measured targets; this availability gain is not validated advice-quality improvement.

Under three extra delay days, controlled persistence recovery raises coverage from 12.02% to 36.71% using 726 queries; 419 additional recommendations are issued after recovery. This assumes immediate access to valid past records. It is not evidence of measured telemetry recovery, farmer confirmation or sensor acquisition. Equal-access age-only and recovery/fallback-removed comparisons remain visible.

The original nominal 90% ridge interval has location coverage of 65.24%, 86.47%, 92.54% and 70.42%; the pooled 76.40% therefore hides location failures. New common empirical radii and their coverage are reported without replacing or claiming independent repair of that experiment. Cook Farm's extremely sparse conservative primary evaluation remains an unresolved operational limitation.

## Response by review point

[[REVIEW_MATRIX]]

## Changes by manuscript section

Title and abstract now centre evidence availability and explicitly identify the exploratory revision. The introduction compares fifteen current studies and states testable propositions. Methods describe ordinary software modules, shared comparators, predictor-specific input requirements, timing assumptions, point-depth support, calibration and the acquisition/fallback scenario. Results present equivalence, competitive prediction, location calibration, missed policy opportunities and query counts. The discussion explains how unnecessary inputs and selected denominators can change apparent reliability. Conclusions preserve the absence of hierarchy and farm-efficacy evidence. Nonessential physical and retrieval work is retained in a separate supplement.

## Work still required before stronger claims

A new independent site or archive is needed to confirm the revised policies. The current point-sensor threshold is an illustrative policy; independently justified crop-stage and root-zone targets remain necessary for agronomic decision-error claims. Real acquisition latency, reliability and cost are not measured. The repaired profile model still lacks an eligible independent accuracy result. Dense/hybrid retrieval, passage applicability and action influence are not evaluated. The public benchmark deposit has not been verified, and author approvals, correspondence and declarations remain to be confirmed.

The independent validation and release plan is included in the revision package. These requirements are not described as completed. The revision is more coherent and better evaluated, but does not establish Q1 acceptance or improved farm outcomes.
