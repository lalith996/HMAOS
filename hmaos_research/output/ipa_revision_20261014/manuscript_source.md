# Evidence sufficiency and advisory availability in agricultural decision support

## Abstract

Agricultural advice can be withheld because observations are missing, delayed or uncertain, but lower error among issued predictions can conceal a large loss of advice availability. We evaluate this trade-off using HMAOS as a reproducible software case study. The benchmark separates source admissibility, prediction error, agreement with an illustrative point-sensor policy and measured farm outcomes. A dated contract replay contained 7,360 cases across two sites; 1,453 satisfied the contract, and HMAOS exactly matched a simple rule given the same gate. Public Belgian sensor records provided 1,697 test dates, including 891 measured targets. An exploratory revision applies common gates to persistence, trend and the original frozen ridge predictor, adds matched-coverage diagnostics and tests controlled recovery of delayed past records. Nominal persistence MAE was {{persistence_mae}} m³ m⁻³ versus {{ridge_mae}} for ridge on 877 matched targets. Persistence decision stability issued {{stable_n}} recommendations with {{stable_coverage}}% all-date coverage and {{stable_disagreement}}% disagreement on {{stable_scored}} scoreable recommendations, while missing {{stable_missed}} of 571 positive-reference opportunities. Under three additional delay days, idealised record recovery increased persistence coverage from {{delay3_before}}% to {{delay3_after}}% using {{delay3_queries}} queries. Conservative Cook Farm quality filtering retained only 173 targets across 17,976 dates. The results identify predictor choice, quality conventions and information access as determinants of availability; they demonstrate no hierarchy advantage. New comparisons use previously inspected targets and require independent confirmation. The illustrative policy and recovery assumptions do not establish safe irrigation, crop-stress reduction or improved yield.

Keywords: agricultural decision support; evidence sufficiency; selective advice; observation delay; policy agreement; reproducible benchmark

## Introduction

Agricultural decision support must decide both what advice to issue and whether the available information is sufficient to issue it. Missing observations, delayed delivery and incompatible measurement depths can make advice unavailable even when the software itself works correctly. Conversely, issuing advice on all dates does not establish that the underlying prediction or agricultural treatment is correct. These distinctions are essential when evaluating a system that combines sensing, prediction, retrieval and resource coordination.

Recent systems already integrate layered agents and agricultural evidence. Pardo-Pina et al. describe an agent-based greenhouse service architecture with telemetry analysis, retrieval-grounded dialogue and bounded interventions [cite:new6]. Park et al. integrate growth-stage recognition and retrieval-based guidance for strawberry greenhouse control [cite:new8]. A white-radish study combines large language models and quantitative models for consistency across planting and harvesting operations [cite:new7]. Thus agent roles, model integration and retrieval cannot by themselves establish a distinctive HMAOS contribution.

Decision and control studies also connect models to explicit agricultural objectives. Li et al. combine agro-hydrological modelling and multicriteria evaluation in a two-layer irrigation and fertilisation framework [cite:new1]. Mukti et al. combine sequence-to-sequence moisture prediction and reinforcement-learning irrigation decisions [cite:new2]. The POWEIr study reports controller assessment under real operating conditions, including water, energy and yield measures [cite:new9]. Chamara et al. examine human-assisted generative-AI decisions in a row-crop production setting [cite:new11]. Our offline benchmark supplies a different level of evidence: predictions and software recommendations are saved, but no HMAOS recommendation changes a farm's subsequent trajectory.

Reliable uncertainty assessment requires competitive prediction and appropriate evaluation support. Tefera et al. evaluate sensor-based soil-moisture prediction using several machine-learning methods [cite:new3]. CropFusionNet studies uncertainty-aware yield forecasting and lead-time performance across Germany [cite:new13]. These are related methodological precedents, not implementations reproduced in HMAOS. Their published results cannot be transferred to the current point-sensor task, source partitions or advisory policy.

Table 1 positions all fifteen 2026 papers identified in the review. Knowledge-graph construction, plant-biosecurity risk management and physical-model transfer address further evidence-processing tasks [cite:new4][cite:new12][cite:new14]. A vineyard study evaluates a people-led digital-twin design framework [cite:new5]. Reviews of agricultural twins and agricultural AI discuss interoperability and external-validation limitations [cite:new10][cite:new15]. Comparisons here rely on verified metadata and accessible primary abstracts, with no inference that a particular feature is absent from an inaccessible full paper. This is a targeted technical comparison rather than a systematic novelty review. Established digital-twin research supplies frameworks and orchestration concepts for connected agricultural systems [cite:verdouw][cite:orchestration]. Naming an archival model a twin does not validate its physical response.

[[TABLE:1]]

The question is whether selective evidence handling produces useful advice availability after controlling for predictor choice, admissible inputs and dependence among observations. We examine three propositions: first, equal gates and predictors may eliminate an apparent architecture benefit; second, predictor error and interval calibration must be compared at common operating coverage; third, obtaining a delayed past record may restore advice, but the resulting coverage and query cost depend on the decision rule. The benchmark makes these propositions testable while retaining failures. It does not propose a new control law or claim independently validated benefit from agent hierarchy.

## Materials and methods

### Benchmark design and source support

The original contract replay and sensor experiments retain their existing protocols, outputs and source pins. New analyses are explicitly exploratory because the Belgian test outcomes and Cook Farm results were inspected before this revision. Original development, calibration and test partitions are preserved to prevent new test-label fitting, but this does not restore independent confirmatory status. The supplementary document retains the original physical-transfer and retrieval experiments, including unsuccessful and unscoreable tests.

The Colorado maize and sunflower archives and Bushland records provide dated inputs for contract replay [cite:lirf2008][cite:lirf2012][cite:sunflower][cite:bush_soil][cite:bush_balance]. Public Flanders records supply daily sensor moisture, management and weather information [cite:flanders]. The associated calibration study explains uncertainty in sparse in-situ measurements [cite:hendrickx]. Cook Farm provides a separate sensor-network archive from a single research farm [cite:cook_paper][cite:cook_data]. Table 2 states what each measurement can support. Dates, probes, treatment series and monitoring locations are not treated as independent farms.

[[TABLE:2]]

### Executable pathway and architecture comparator

The research implementation uses ordinary software modules for dated data selection, prediction, gating, recommendation and audit. It retains a six-layer, 18-role configuration roster, with six operational flags. These names do not identify eighteen independently executing autonomous agents. The hierarchy is background context rather than the primary technical contribution. Figure 1 shows the evaluated pathway and its measurement-support boundary.

The original coordinator rejects nonfinite or negative requests and budgets, duplicate cell identifiers and amendments absent from a project allowlist. It proportionally scales aggregate resource requests to the shared cap. The matched simple comparator receives the same predictor, gate, source records and permissions. Exact equality checks whether orchestration changes the outputs of an otherwise identical policy. No necessity or superiority of hierarchy is assumed.

The new point-sensor benchmark predicts whether an illustrative rule would request water, not a validated application depth. Its recommendation is binary: request-positive when predicted VWC is below threshold τ, otherwise request-zero. The primary τ is 0.25 m³ m⁻³, with descriptive 0.20 and 0.30 sensitivities. These are engineering scenarios. A daily sensor mean at 15 cm is not interpreted as root-zone storage, and the earlier 150-mm conversion is not used to justify a water quantity in this benchmark. An issued request-zero remains advice; abstention is distinct.

[[FIG:1]]

### Observation timing and evidence contracts

For a decision at the start of date t, only observations measured before t and arrived by t are usable. Original ingestion logs are absent. Next-morning arrival and additional soil delays of zero, one or three days are stated assumptions. Current-day moisture, delivered irrigation and weather are unavailable to the prospective sensor predictor. The original soil-water reconstruction experiments have different timing and remain separately labelled conditional reconstructions in the supplement.

Contract replay requires source identity, units, finite nonnegative values, unique records, compatible profile support and age no greater than one day for deficit, historical rain and historical demand. These requirements are software assumptions awaiting independent agronomic justification. A fixed schedule need not require daily adaptive observations; calling its records contract-insufficient therefore does not establish that the schedule is unsafe. Neither the simple rule nor the fixed schedule is labelled standard farmer practice without documentation.

The replay compares HMAOS, the same capped rule with the same gate, the capped rule without a gate and a fixed schedule. Every pathway has the same permission budget. The illustrative capped request is min(B, max(0, D − 40 − P)), where D is deficit and P previous rain in millimetres. The threshold of 40 mm is not a validated crop-specific optimum. Six constructed faults provide software-conformance checks because their labels derive from the same contract. Naturally missing source observations remain a separate evaluation layer.

[[FIG:2]]

### Predictors and shared selective gates

Flanders development uses non-Herent 2021 records; calibration uses non-Herent 2022; chronological testing uses non-Herent 2023; location testing uses Herent 2021–2023. The three development/calibration municipalities are Kinrooi, Kruisem and Sint-Katelijne-Waver. Modules and municipalities are grouping proxies rather than verified independent farms.

A target is the mean of valid generic-calibration VWC readings at 15 cm, requiring at least twelve timestamps and two valid probes per timestamp. Values outside 0.01–1 m³ m⁻³ and conflicting duplicate timestamps are excluded. Planting-based windows end at the next planting or 180 days; these are evaluation windows rather than confirmed harvest periods. Missing targets are not interpolated. Manual samples with 0–30-cm support are not interchangeable with the sensor target, and source calibration derived from the full archive is not applied to the reserved partitions.

Persistence uses the last arrived observation. Trend uses the last three available observations with a bounded extrapolation. The original frozen ridge predictor estimates a moisture increment using fourteen dated features and penalty ten. Development-only scaling, historical rain/irrigation/reference evapotranspiration summaries, observation age and cyclic season features are unchanged. Adding a larger learned model is not justified solely by its size; persistence and trend are credible baselines for this task.

Every predictor receives no gate, age limits of one, three and seven days, a common error-radius gate, and a decision-stability gate. The matched analysis deliberately shares the full historical-input requirement. A separately labelled stronger persistence pathway needs only a valid arrived soil record and age at most thirty days, with its own 2022 calibration cases and the same quantile rule. It is not required to supply weather that its predictor does not use. This tests eligibility as a separate factor rather than silently changing the common-input comparison. Selective prediction has established formulations that explicitly permit rejection [cite:selectivenet]. We also retain the original ridge error-model and combined-gate results rather than replacing their unsuccessful calibration evidence with the revised baseline.

For predictor p and delay d, calibration residuals are computed only on the corresponding 2022 calibration records. A pooled empirical 90% radius uses the finite order statistic at rank min(n, ceil(0.9(n+1))). A second radius normalises residuals by √age. Each calibration municipality must supply at least twenty cases; the largest municipality-specific normalised 90% quantile q is used, and current radius is q√age. If group support is unavailable, the radius is undefined and interval gates abstain. This is a conservative common baseline rather than a novel calibration method.

The error-radius gate requires radius ≤0.03 m³ m⁻³. Decision stability instead requires that the clipped interval [max(0.01, ŷ−r), min(1, ŷ+r)] lies entirely below τ or entirely at/above τ. An interval touching τ from below remains ambiguous. This gate can issue a stable binary recommendation despite an interval wider than the prediction-error tolerance. Stability is conditional on the empirical interval being adequate; it is not an agronomic safety guarantee.

### Controlled recovery and fallback

The recovery experiment uses public observed values but a constructed access mechanism. After abstention, the workflow can query at most one newer valid past soil record that would have arrived under the nominal next-morning convention but is withheld by the extra-delay scenario. Current-day or future records cannot be obtained, natural missing observations cannot be invented, and missing weather cannot be repaired. Availability and immediate retrieval are idealised assumptions; no sensor measurement, network latency or farmer confirmation was actually collected.

Comparators include persistence decision stability with and without recovery, persistence age-one gating with the same recovery permission, ridge decision stability with recovery, and ridge with a persistence fallback. A fallback uses the same admissible inputs and separately calibrated persistence interval. Acquisition-removed and fallback-removed versions remain explicit. We record attempted queries, recovered-issued recommendations and fallback issuance separately to avoid attributing fallback gains to queries. Query count is the cost unit; monetary costs, delivery reliability and real acquisition latency remain unknown.

Matched predictor comparisons share the full input contract; the soil-only pathway uses its separately stated minimal contract. Both retain the same observation and arrival cutoffs. Recovery changes available records under the constructed scenario but never accesses the target being scored. The implementation verifies that altering current test targets changes neither recommendations nor query choices and that changing test labels cannot alter calibration. Figure 7 and Algorithm 1 separate this scenario from measured operational recovery.

[[ALG:1]]

### Error measures and abstention consequences

All-date coverage is issued advice divided by every evaluation date. Prediction risk is |ŷ−y|>0.03 among issued cases with measured targets. The tolerance is an engineering assumption, not a crop-stress boundary. Policy disagreement is whether issued binary advice differs from the declared threshold rule applied to the measured sensor target. It tests agreement with that rule rather than independently established irrigation correctness.

A positive-reference opportunity is a measured target below τ. A missed opportunity includes both abstention and an issued request-zero on such a date. False positives are request-positive recommendations when the measured target is at/above τ. Reporting these counts exposes the cost of withholding advice within the illustrative policy. It does not measure missed irrigation during a crop-sensitive stage, yield loss or water-stress exposure. Those consequences require crop-stage information and independently justified root-zone decision targets.

Predictor MAE is evaluated on exactly matched measured eligible cases. For matched-coverage diagnostics, those cases are ranked by observation age or calibrated radius with ties resolved by series and date. Errors are compared at 25%, 50%, 75% and 100% of this common subset. This retrospective ranking diagnostic is distinct from operational all-date coverage. Maximum observed coverage at a ten-percent error limit is a post-test frontier, not a deployment threshold or guaranteed risk control.

### Location quality and dependence diagnostics

Original interval coverage and revised empirical-radius coverage are reported by municipality and delay. Quarter-level summaries retain each available season segment and both test partitions. Four municipality groups give limited independent replication; neither their bootstrap intervals nor hundreds of dates establish farm-population reliability. New analyses remain descriptive and do not claim a prespecified confirmatory significance result.

Cook Farm evaluation covers the 30-cm channel, forty-two monitoring locations and April–October 2014/2015. Conservative filtering excludes range-invalid, missing, freezing and source-flagged observations. The advisory sensitivity retains flatness, spike and break warnings as uncertain rather than proven invalid readings. A common persistence predictor and fixed rolling quantile policy use only arrived forecast errors. Adaptive conformal inference supplies relevant context for sequential uncertainty under shift [cite:aci], but no theorem is transferred to the HMAOS heuristic.

The software audit checks causal input cutoffs, calibration-only fitting, past-only recovery and unchanged original input hashes. Full source, individual decisions, calibration values, group summaries and all ranking points are retained. Existing freezes remain internal traceability records rather than external preregistration. New independent sensor/profile validation and public archival release are separate requirements.

## Results

### Equal gates remove the observed architecture difference

The contract replay contained 7,360 cases in fifty-two source series from two sites. Only 1,453 cases satisfied the declared contract, giving 19.74% coverage. HMAOS and the simple rule with the same gate produced identical decisions and abstentions; both had zero contract-unsupported issuance and cap violations. Ungated pathways issued on all dates, including 5,907 that failed the adaptive contract. These are software-admissibility results. The equality result is retained rather than presenting gate enforcement as an architectural advantage.

Coverage varied from 7.37–8.05% in the Texas sunflower groups to 20.09–20.74% in the Colorado groups. Additional delays eliminated sufficient cases under the one-day freshness assumption. Constructed faults generated 8,718 rejected cases, which confirm conformance to the same rules used to label them. Table 3 and Figure 3 show the availability cost; the original sensitivity and source-series counts remain in the supplement.

[[TABLE:3]]
[[FIG:3]]

### Persistence remains the primary prediction comparator

Nominal sensor testing contained 1,697 dates, 891 measured targets and 877 common eligible measured cases. Persistence MAE was {{persistence_mae}} m³ m⁻³, trend MAE {{trend_mae}} and ridge MAE {{ridge_mae}}. Thus the added gate comparison does not repair the original predictor's disadvantage. The soil-only ungated persistence pathway issued 1,244 recommendations, giving 73.31% all-date coverage compared with 63.41% under common weather-dependent eligibility. Its additional advice does not demonstrate hierarchy benefit; it exposes the availability cost of requiring an input that persistence does not need. Of the 168 extra issued dates, only four had a measured target; the remainder are unscoreable and cannot be treated as validated advice. Table 4 gives prediction risk and policy disagreement on common targets. Figure 4 reports matched-coverage comparisons under every delay, including descriptive reversals. The common radius is proportional to the square root of age, so age and radius rankings coincide within each predictor and delay. They provide no distinct ranking benefit. Coverage at an observed risk threshold is not presented as a prospective guarantee.

[[TABLE:4]]
[[TABLE:8]]
[[FIG:4]]

### Interval calibration varies by location

The original combined ridge interval had 76.40% pooled coverage despite its nominal 90% level. Location-specific nominal coverage was 65.24% in Herent, 86.47% in Kinrooi, 92.54% in Kruisem and 70.42% in Sint-Katelijne-Waver. Pooling therefore obscured substantial undercoverage at two locations. Table 6 and Figure 5 show the original and common-calibration diagnostics. Larger conservative radii can improve empirical coverage while withholding more advice; improved coverage alone is not evidence of a better decision system.

The common radii are calibration-only baselines tested retrospectively on already inspected partitions. They are not independently validated repairs, and no radius is tuned to remove an observed location failure. Full location-by-delay and quarter summaries accompany the results. Undefined radius or zero issuance remains visible rather than being scored as zero risk.

[[TABLE:6]]
[[FIG:5]]

### Stable advice has an availability cost

At τ=0.25, persistence decision stability issued {{stable_n}} recommendations, of which {{stable_scored}} could be scored. Coverage was {{stable_coverage}}% and policy disagreement {{stable_disagreement}}%, representing one disagreement on the scored subset. However, it missed {{stable_missed}} of 571 positive-reference opportunities. The age-one persistence policy had 52.15% coverage, 4.65% disagreement and forty-two missed positive-reference opportunities. These differing selected cases prevent interpreting the lower disagreement as uniformly better advice.

Under three additional delay days, persistence stability issued 204 recommendations and missed 417 positive-reference opportunities. Ridge stability issued 436 recommendations but retained the weaker nominal predictor and missed 275 opportunities. A ridge-to-persistence fallback raised nominal issuance to 678, including 134 fallback-issued cases, while still missing 146 positive-reference opportunities. Table 5 and Figure 6 present both error and withheld-request measures. The threshold sensitivities at 0.20 and 0.30 remain descriptive engineering scenarios.

[[TABLE:5]]
[[FIG:6]]

### Recovery gains depend on assumed access and comparator

Under three extra delay days, persistence stability coverage increased from {{delay3_before}}% without recovery to {{delay3_after}}% with idealised access to pending past records. It attempted {{delay3_queries}} queries and recovered {{delay3_gained}} additional issued recommendations, or {{delay3_per_query}} per query. Its scored policy disagreement was {{delay3_recovery_disagreement}}%, while missed positive-reference opportunities fell to 169. There were no recovery queries in the nominal condition because its valid past records were already available under the assumed arrival rule.

The age-one persistence comparator receiving the same recovery permission issued 885 recommendations under the three-day delay, but needed 924 queries and had higher scored disagreement. Ridge recovery with fallback issued 716 recommendations using 564 queries; 151 recommendations were issued after recovery and 129 through fallback. This shows a cost–availability trade-off among declared workflows rather than a demonstrated hierarchical or generative-AI effect. Table 7 separates recovery and fallback effects. The soil-only persistence stability/recovery pathway issued 626 recommendations in the three-day-delay scenario using 738 queries, with 422 issued after recovery; its distinct input contract and calibration are labelled separately. Query-count accounting cannot establish the value or feasibility of a real acquisition service.

[[TABLE:7]]
[[FIG:7]]

### Quality conventions can dominate external availability

Cook Farm's primary quality rule left 173 target dates out of 17,976 evaluation dates. The age-conditioned online gate issued thirty-one recommendations, twenty-nine of which could be scored, with zero observed errors above 0.03. The resulting 0.172% all-date availability prevents a reliable usefulness or zero-risk claim. The one-day age comparator issued 172 recommendations with sixty-six scoreable cases.

The separately labelled advisory sensitivity retained 15,150 targets and yielded 77.10% all-date coverage for the same online age policy. Its favourable conditional error estimate does not invalidate the primary failure or prove the warning-flagged readings are accurate. Figure 8 and the supplement retain both interpretations. The result identifies target quality and availability as part of the evaluation design rather than interchangeable preprocessing choices.

[[FIG:8]]

## Discussion

### Scientific contribution and practical interpretation

The supported contribution is a reproducible case study linking source admissibility, selective coverage, predictive calibration and disagreement with a stated policy. Shared-gate controls locate the cause of an apparent architecture benefit. Matched predictor comparisons establish that a learned component can be inferior to persistence. Location and quality diagnostics show how pooled error rates can conceal scarce or uneven evidence. These findings provide testable evaluation guidance without claiming a new retrieval or irrigation algorithm.

The revision gives abstention a measurable consequence within a declared policy: missed positive-reference opportunities. This is more informative than conditional prediction risk alone, but it remains an intermediate evaluation target. The low disagreement of a stability gate is achieved partly by declining ambiguous dates, so missed opportunities and all-date availability must accompany it. A future agronomic study would need to decide whether these dates occur during sensitive crop stages and whether sufficient root-zone water was available.

### Evidence recovery and fallback as hypotheses

The recovery workflow makes missing information and its source date explicit and permits targeted access before abstention. The comparison with an age-only policy given the same retrieval opportunity prevents attributing access itself to the proposed gate. Removing recovery and fallback separately identifies their contributions to the controlled scenario. The software components are executable, but their acquisition assumptions are not measured operational properties.

Actual evidence acquisition needs recorded latency, cost, reliability and a defensible evidence source. A delayed telemetry packet, a new calibrated sensor reading and farmer confirmation are different operations. The idealised archive operator only recovers a valid past record; it does not perform those other operations. Its current results motivate a prospective acquisition study rather than establish successful deployment. No claim is made that a multi-agent hierarchy is necessary to implement the same sequence.

### Measurement support and independent evaluation

Point-depth VWC can support a point-sensor agreement benchmark, but cannot independently justify root-zone irrigation. Profile geometry, calibration uncertainty, rooting depth and soil hydraulic parameters must be supported separately. The earlier Colorado water models, failed Texas transfer, unsuccessful reserved 160-cm tests and disconnected citation retrieval remain in the supplement. Their failures prevent combining the current coverage results with predicted yield or water savings.

The new policy and calibration comparisons were selected after inspecting the original outcomes. Maintaining calibration-only fitting avoids a particular form of leakage, but does not make these consumed targets an untouched test of the revised research direction. New site-year outcomes must be reserved before further policy selection. Dates and probes within one farm or municipality are dependent, and field-intervention efficacy remains unmeasured.

### Relation to current agricultural systems

Recent agent and retrieval systems establish technical overlap with the broad original HMAOS architecture [cite:new6][cite:new8]. Quantitative-model and decision-policy studies connect their components to explicit agricultural objectives [cite:new1][cite:new2]. The present study contributes a bounded evaluation protocol and evidence-handling case, while operational controller and farm-decision studies demonstrate a level of outcome assessment that this work does not provide [cite:new9][cite:new11]. It does not assert that competing systems lack evidence checks, abstention or recovery unless their accessible text establishes that fact.

Dense/hybrid retrieval and passage-applicability annotation would be needed if retrieval became the principal contribution. Here it is supplementary because the existing retriever cannot change approved actions. Expanding the roster or substituting a larger language model would not establish the missing intervention or independent novelty evidence. A focused new study should first establish compatible measurement support, useful coverage at a declared policy-error constraint and realistic information-access costs.

## Conclusions

Advice availability depends on information access, source quality, predictor choice and the criterion used to abstain. HMAOS offered no observed decision advantage over the simple pathway receiving the same gate and predictor. Persistence remained a strong baseline; low disagreement from decision stability accompanied substantial missed reference-policy opportunities. Idealised recovery restored some advice under constructed delays, but its access and cost assumptions require independent operational validation. The benchmark and individual traces provide a reproducible basis for that assessment. The results establish neither safe field irrigation nor gains in yield, delivered water or profit.

## Data and software availability

Source archives and the versioned local research bundle are identified by persistent identifiers and checksums. The revision package contains protocols, evaluated code, calibration values, individual decisions, all subgroup and sensitivity outputs, citation audits and figure/table builders. Large raw public archives remain at their source repositories under their licences. A publicly accessible archival release of the HMAOS benchmark has not been verified. Public deposit and access checking remain prerequisites before submission; the local package is not described as already published.

## References

[[REFERENCES]]
