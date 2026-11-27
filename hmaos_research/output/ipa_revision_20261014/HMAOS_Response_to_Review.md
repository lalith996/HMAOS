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

| Review point | Change | Disposition |
| --- | --- | --- |
| Coherent contribution | Title abstract introduction results and conclusions rewritten around advisory availability | Addressed in framing; novel method not claimed |
| Current literature | Fifteen verified 2026 studies compared; foundations retained | Addressed within accessible primary-source scope |
| Hierarchy and agents | Ordinary modules identified; original equal-gate result preserved | Hierarchy benefit remains unestablished |
| Shared predictor and gates | Persistence trend and frozen ridge receive common gates | Implemented exploratory comparison |
| Competitive minimal inputs | Soil-only persistence separately compared with common weather-dependent eligibility | Implemented stronger baseline |
| Undercalibrated intervals | Original 76.40% retained; all municipalities delays and empirical baselines reported | Diagnosed; independent repair not established |
| Matched coverage and risk | Fixed-subset coverage diagnostics and descriptive observed-risk frontiers saved | Implemented diagnostics; no risk guarantee |
| Limited replication | Location delay quarter and measured/issued denominators shown | Addressed reporting; new farms still needed |
| Abstention consequences | Missed positive-reference opportunities and false positive advice counted | Partial; illustrative policy not crop risk |
| Measurement support | 15-cm target retained; root-zone and 150-mm application claims removed | Partial; independent agronomic target still needed |
| Contract justification | Age and admissibility assumptions made explicit; availability costs retained | Agronomic justification remains required |
| Constructed faults | Fault cases labelled software verification; natural gaps kept distinct | Addressed; no independent truth claim |
| Active evidence acquisition | Past-record query operator and query accounting implemented | Partial; ideal access not measured acquisition |
| Fallback ablation | Recovery and fallback removals evaluated separately | Implemented exploratory workflow |
| Central coordination | Original same-gate simple comparison retained; no need for hierarchy asserted | No new hierarchy advantage established |
| Physical transfer and repairs | Original losses and unscoreable reserved tests retained in supplement | Independent support-matched validation still required |
| Retrieval and passage support | BM25 result moved to supplement; not linked to action improvements | Dense hybrid passage/action evaluation not completed |
| Manuscript organisation | Main benchmark separated from physical retrieval and auxiliary diagnostics | Addressed with standalone supplement |
| Public availability | Versioned local revision package and release plan prepared | Public deposit and access not verified |
| Submission and efficacy | Unsupported outcomes and acceptance claims excluded | Author declarations and independent validation remain |

## Changes by manuscript section

Title and abstract now centre evidence availability and explicitly identify the exploratory revision. The introduction compares fifteen current studies and states testable propositions. Methods describe ordinary software modules, shared comparators, predictor-specific input requirements, timing assumptions, point-depth support, calibration and the acquisition/fallback scenario. Results present equivalence, competitive prediction, location calibration, missed policy opportunities and query counts. The discussion explains how unnecessary inputs and selected denominators can change apparent reliability. Conclusions preserve the absence of hierarchy and farm-efficacy evidence. Nonessential physical and retrieval work is retained in a separate supplement.

## Work still required before stronger claims

A new independent site or archive is needed to confirm the revised policies. The current point-sensor threshold is an illustrative policy; independently justified crop-stage and root-zone targets remain necessary for agronomic decision-error claims. Real acquisition latency, reliability and cost are not measured. The repaired profile model still lacks an eligible independent accuracy result. Dense/hybrid retrieval, passage applicability and action influence are not evaluated. The public benchmark deposit has not been verified, and author approvals, correspondence and declarations remain to be confirmed.

The independent validation and release plan is included in the revision package. These requirements are not described as completed. The revision is more coherent and better evaluated, but does not establish Q1 acceptance or improved farm outcomes.
