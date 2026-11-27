# Evidence sufficiency and advisory availability in agricultural decision support

## Abstract

Agricultural advice can be withheld because observations are missing, delayed or uncertain, but lower error among issued predictions can conceal a large loss of advice availability. We evaluate this trade-off using HMAOS as a reproducible software case study. The benchmark separates source admissibility, prediction error, agreement with an illustrative point-sensor policy and measured farm outcomes. A dated contract replay contained 7,360 cases across two sites; 1,453 satisfied the contract, and HMAOS exactly matched a simple rule given the same gate. Public Belgian sensor records provided 1,697 test dates, including 891 measured targets. An exploratory revision applies common gates to persistence, trend and the original frozen ridge predictor, adds matched-coverage diagnostics and tests controlled recovery of delayed past records. Nominal persistence MAE was 0.00815 m³ m⁻³ versus 0.01358 for ridge on 877 matched targets. Persistence decision stability issued 628 recommendations with 37.01% all-date coverage and 0.17% disagreement on 581 scoreable recommendations, while missing 169 of 571 positive-reference opportunities. Under three additional delay days, idealised record recovery increased persistence coverage from 12.02% to 36.71% using 726 queries. Conservative Cook Farm quality filtering retained only 173 targets across 17,976 dates. The results identify predictor choice, quality conventions and information access as determinants of availability; they demonstrate no hierarchy advantage. New comparisons use previously inspected targets and require independent confirmation. The illustrative policy and recovery assumptions do not establish safe irrigation, crop-stress reduction or improved yield.

Keywords: agricultural decision support; evidence sufficiency; selective advice; observation delay; policy agreement; reproducible benchmark

## Introduction

Agricultural decision support must decide both what advice to issue and whether the available information is sufficient to issue it. Missing observations, delayed delivery and incompatible measurement depths can make advice unavailable even when the software itself works correctly. Conversely, issuing advice on all dates does not establish that the underlying prediction or agricultural treatment is correct. These distinctions are essential when evaluating a system that combines sensing, prediction, retrieval and resource coordination.

Recent systems already integrate layered agents and agricultural evidence. Pardo-Pina et al. describe an agent-based greenhouse service architecture with telemetry analysis, retrieval-grounded dialogue and bounded interventions [1]. Park et al. integrate growth-stage recognition and retrieval-based guidance for strawberry greenhouse control [2]. A white-radish study combines large language models and quantitative models for consistency across planting and harvesting operations [3]. Thus agent roles, model integration and retrieval cannot by themselves establish a distinctive HMAOS contribution.

Decision and control studies also connect models to explicit agricultural objectives. Li et al. combine agro-hydrological modelling and multicriteria evaluation in a two-layer irrigation and fertilisation framework [4]. Mukti et al. combine sequence-to-sequence moisture prediction and reinforcement-learning irrigation decisions [5]. The POWEIr study reports controller assessment under real operating conditions, including water, energy and yield measures [6]. Chamara et al. examine human-assisted generative-AI decisions in a row-crop production setting [7]. Our offline benchmark supplies a different level of evidence: predictions and software recommendations are saved, but no HMAOS recommendation changes a farm's subsequent trajectory.

Reliable uncertainty assessment requires competitive prediction and appropriate evaluation support. Tefera et al. evaluate sensor-based soil-moisture prediction using several machine-learning methods [8]. CropFusionNet studies uncertainty-aware yield forecasting and lead-time performance across Germany [9]. These are related methodological precedents, not implementations reproduced in HMAOS. Their published results cannot be transferred to the current point-sensor task, source partitions or advisory policy.

Table 1 positions all fifteen 2026 papers identified in the review. Knowledge-graph construction, plant-biosecurity risk management and physical-model transfer address further evidence-processing tasks [10][11][12]. A vineyard study evaluates a people-led digital-twin design framework [13]. Reviews of agricultural twins and agricultural AI discuss interoperability and external-validation limitations [14][15]. Comparisons here rely on verified metadata and accessible primary abstracts, with no inference that a particular feature is absent from an inaccessible full paper. This is a targeted technical comparison rather than a systematic novelty review. Established digital-twin research supplies frameworks and orchestration concepts for connected agricultural systems [16][17]. Naming an archival model a twin does not validate its physical response.

**Table 1 Targeted comparison with the fifteen papers identified in the review**

| Study | Verified subject | Implication for this benchmark |
| --- | --- | --- |
| A two-layer intelligent decision-making framework for optimizing irrigation and fertilization scheduling in irrigated farmland systems [4] | Agro-hydrological model plus multicriteria irrigation/fertilisation decisions. | An explicit agricultural objective is needed for hierarchy claims. |
| Optimizing irrigation decisions with Seq2Seq modeling and deep reinforcement learning [5] | Sequence-to-sequence moisture prediction combined with reinforcement-learning decisions. | Predictor improvement must be distinguished from policy improvement. |
| Integrating machine learning models with ground sensors to enhance soil moisture prediction in agroecosystems of Texas [8] | Sensor-based moisture prediction with several learned models and uncertainty assessment. | Comparable prediction tasks and validation partitions are necessary. |
| Autonomous construction of crop pest and disease knowledge graphs at scale via LLM-driven expert modeling [10] | CropKG knowledge construction and evidence-linked extraction. | Role names do not substitute for measured component contribution. |
| A human-centric framework for enhancing usability in a vineyard digital twin system [13] | People-led design and usability framework for a vineyard twin. | A methods framework needs an evaluated benefit. |
| An agent-Based service architecture for smart greenhouses: Telemetry analytics and decision support with RAG-grounded LLM agents [1] | Layered greenhouse agents, telemetry, retrieval and bounded interventions. | Architecture and RAG overlap directly with broad HMAOS claims. |
| Hybrid Large Language Model-quantitative model fusion framework for consistency tuning of open-field white radish planting-to-harvesting [3] | Quantitative models and language models for radish operation consistency. | Model fusion alone is not a distinctive contribution. |
| An integrated computer vision and RAG-based decision support system for stage-specific environmental control in strawberry greenhouses [2] | Growth-stage recognition linked to retrieval-based greenhouse guidance. | Passage retrieval is narrower than context-to-control evaluation. |
| Technical validation of the Predictive Optimal Water and Energy Irrigation (POWEIr) controller for solar-powered drip irrigation [6] | Operating irrigation controller evaluated for water, energy and yield. | Archive recommendations are not operating intervention measurements. |
| Digital twins in agriculture: A systematic literature review on modeling, semantics, and interoperability [14] | Review of twin modelling, semantics and interoperability. | Data support and source interfaces belong in the evaluation. |
| Can generative AI make farming decisions? Current status and future pathways – A case study in row crop production with ChatGPT [7] | Human-assisted generative-AI decisions in row-crop production. | Offline software evidence is narrower than applied farm decisions. |
| Integrating machine learning and large language models to enhance risk assessment and priority management for plant biosecurity [11] | Biosecurity risk workflow integrating ecological models, network analysis and retrieval. | Each component should serve the same risk question. |
| CropFusionNet: an interpretable deep learning framework for uncertainty-aware crop yield forecasting across Germany [9] | Uncertainty-aware interpretable yield forecasts with lead-time analysis. | Calibration, lead time and strong baselines matter. |
| Optimized modular transfer learning framework integrating PROSAIL and UAV-based hyperspectral reconstruction for cotton canopy water and nitrogen content retrieval [12] | Physical-model and transfer-learning estimation of cotton canopy status. | Documented physical constraints do not certify transfer. |
| Artificial intelligence in modern agriculture: recent advances, challenges, and future directions: a systematic review [15] | Review of agricultural AI and external-validation/deployment gaps. | Contextual review cannot replace direct matched comparison. |

Primary abstracts and metadata support bounded comparisons. No inaccessible full-text feature is asserted absent; these are not head-to-head implementations.

The question is whether selective evidence handling produces useful advice availability after controlling for predictor choice, admissible inputs and dependence among observations. We examine three propositions: first, equal gates and predictors may eliminate an apparent architecture benefit; second, predictor error and interval calibration must be compared at common operating coverage; third, obtaining a delayed past record may restore advice, but the resulting coverage and query cost depend on the decision rule. The benchmark makes these propositions testable while retaining failures. It does not propose a new control law or claim independently validated benefit from agent hierarchy.

## Materials and methods

### Benchmark design and source support

The original contract replay and sensor experiments retain their existing protocols, outputs and source pins. New analyses are explicitly exploratory because the Belgian test outcomes and Cook Farm results were inspected before this revision. Original development, calibration and test partitions are preserved to prevent new test-label fitting, but this does not restore independent confirmatory status. The supplementary document retains the original physical-transfer and retrieval experiments, including unsuccessful and unscoreable tests.

The Colorado maize and sunflower archives and Bushland records provide dated inputs for contract replay [18][19][20][21][22]. Public Flanders records supply daily sensor moisture, management and weather information [23]. The associated calibration study explains uncertainty in sparse in-situ measurements [24]. Cook Farm provides a separate sensor-network archive from a single research farm [25][26]. Table 2 states what each measurement can support. Dates, probes, treatment series and monitoring locations are not treated as independent farms.

**Table 2 Source measurement support and permitted interpretation**

| Source | Measurement / grouping | What is evaluated | What remains unsupported |
| --- | --- | --- | --- |
| Colorado / Bushland | Deficit and historical water records; 52 series, two sites | Declared input-contract sufficiency | Agronomic correctness of the one-day contract |
| Flanders | 15-cm daily VWC; four municipality proxies | Prediction and illustrative policy agreement | Root-zone storage, crop stress and application depth |
| Cook Farm | 30-cm channel; 42 locations, one farm | Prequential reliability under source-quality conventions | Farm-population reliability and intervention effect |

Archived observed data with assumed delivery times. Sensor targets are not error-free field truth.

### Executable pathway and architecture comparator

The research implementation uses ordinary software modules for dated data selection, prediction, gating, recommendation and audit. It retains a six-layer, 18-role configuration roster, with six operational flags. These names do not identify eighteen independently executing autonomous agents. The hierarchy is background context rather than the primary technical contribution. Figure 1 shows the evaluated pathway and its measurement-support boundary.

The original coordinator rejects nonfinite or negative requests and budgets, duplicate cell identifiers and amendments absent from a project allowlist. It proportionally scales aggregate resource requests to the shared cap. The matched simple comparator receives the same predictor, gate, source records and permissions. Exact equality checks whether orchestration changes the outputs of an otherwise identical policy. No necessity or superiority of hierarchy is assumed.

The new point-sensor benchmark predicts whether an illustrative rule would request water, not a validated application depth. Its recommendation is binary: request-positive when predicted VWC is below threshold τ, otherwise request-zero. The primary τ is 0.25 m³ m⁻³, with descriptive 0.20 and 0.30 sensitivities. These are engineering scenarios. A daily sensor mean at 15 cm is not interpreted as root-zone storage, and the earlier 150-mm conversion is not used to justify a water quantity in this benchmark. An issued request-zero remains advice; abstention is distinct.

![Figure 1](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_1.png)

Figure 1. Evaluated software pathway. Module names do not imply independently executing agents. Recovery is a controlled access assumption; no HMAOS action is delivered to a farm.

### Observation timing and evidence contracts

For a decision at the start of date t, only observations measured before t and arrived by t are usable. Original ingestion logs are absent. Next-morning arrival and additional soil delays of zero, one or three days are stated assumptions. Current-day moisture, delivered irrigation and weather are unavailable to the prospective sensor predictor. The original soil-water reconstruction experiments have different timing and remain separately labelled conditional reconstructions in the supplement.

Contract replay requires source identity, units, finite nonnegative values, unique records, compatible profile support and age no greater than one day for deficit, historical rain and historical demand. These requirements are software assumptions awaiting independent agronomic justification. A fixed schedule need not require daily adaptive observations; calling its records contract-insufficient therefore does not establish that the schedule is unsafe. Neither the simple rule nor the fixed schedule is labelled standard farmer practice without documentation.

The replay compares HMAOS, the same capped rule with the same gate, the capped rule without a gate and a fixed schedule. Every pathway has the same permission budget. The illustrative capped request is min(B, max(0, D − 40 − P)), where D is deficit and P previous rain in millimetres. The threshold of 40 mm is not a validated crop-specific optimum. Six constructed faults provide software-conformance checks because their labels derive from the same contract. Naturally missing source observations remain a separate evaluation layer.

![Figure 2](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_2.png)

Figure 2. Observation, assumed arrival, decision and later scoring are distinct. Added delays are constructed scenarios; future records never enter recommendations.

### Predictors and shared selective gates

Flanders development uses non-Herent 2021 records; calibration uses non-Herent 2022; chronological testing uses non-Herent 2023; location testing uses Herent 2021–2023. The three development/calibration municipalities are Kinrooi, Kruisem and Sint-Katelijne-Waver. Modules and municipalities are grouping proxies rather than verified independent farms.

A target is the mean of valid generic-calibration VWC readings at 15 cm, requiring at least twelve timestamps and two valid probes per timestamp. Values outside 0.01–1 m³ m⁻³ and conflicting duplicate timestamps are excluded. Planting-based windows end at the next planting or 180 days; these are evaluation windows rather than confirmed harvest periods. Missing targets are not interpolated. Manual samples with 0–30-cm support are not interchangeable with the sensor target, and source calibration derived from the full archive is not applied to the reserved partitions.

Persistence uses the last arrived observation. Trend uses the last three available observations with a bounded extrapolation. The original frozen ridge predictor estimates a moisture increment using fourteen dated features and penalty ten. Development-only scaling, historical rain/irrigation/reference evapotranspiration summaries, observation age and cyclic season features are unchanged. Adding a larger learned model is not justified solely by its size; persistence and trend are credible baselines for this task.

Every predictor receives no gate, age limits of one, three and seven days, a common error-radius gate, and a decision-stability gate. The matched analysis deliberately shares the full historical-input requirement. A separately labelled stronger persistence pathway needs only a valid arrived soil record and age at most thirty days, with its own 2022 calibration cases and the same quantile rule. It is not required to supply weather that its predictor does not use. This tests eligibility as a separate factor rather than silently changing the common-input comparison. Selective prediction has established formulations that explicitly permit rejection [27]. We also retain the original ridge error-model and combined-gate results rather than replacing their unsuccessful calibration evidence with the revised baseline.

For predictor p and delay d, calibration residuals are computed only on the corresponding 2022 calibration records. A pooled empirical 90% radius uses the finite order statistic at rank min(n, ceil(0.9(n+1))). A second radius normalises residuals by √age. Each calibration municipality must supply at least twenty cases; the largest municipality-specific normalised 90% quantile q is used, and current radius is q√age. If group support is unavailable, the radius is undefined and interval gates abstain. This is a conservative common baseline rather than a novel calibration method.

The error-radius gate requires radius ≤0.03 m³ m⁻³. Decision stability instead requires that the clipped interval [max(0.01, ŷ−r), min(1, ŷ+r)] lies entirely below τ or entirely at/above τ. An interval touching τ from below remains ambiguous. This gate can issue a stable binary recommendation despite an interval wider than the prediction-error tolerance. Stability is conditional on the empirical interval being adequate; it is not an agronomic safety guarantee.

### Controlled recovery and fallback

The recovery experiment uses public observed values but a constructed access mechanism. After abstention, the workflow can query at most one newer valid past soil record that would have arrived under the nominal next-morning convention but is withheld by the extra-delay scenario. Current-day or future records cannot be obtained, natural missing observations cannot be invented, and missing weather cannot be repaired. Availability and immediate retrieval are idealised assumptions; no sensor measurement, network latency or farmer confirmation was actually collected.

Comparators include persistence decision stability with and without recovery, persistence age-one gating with the same recovery permission, ridge decision stability with recovery, and ridge with a persistence fallback. A fallback uses the same admissible inputs and separately calibrated persistence interval. Acquisition-removed and fallback-removed versions remain explicit. We record attempted queries, recovered-issued recommendations and fallback issuance separately to avoid attributing fallback gains to queries. Query count is the cost unit; monetary costs, delivery reliability and real acquisition latency remain unknown.

Matched predictor comparisons share the full input contract; the soil-only pathway uses its separately stated minimal contract. Both retain the same observation and arrival cutoffs. Recovery changes available records under the constructed scenario but never accesses the target being scored. The implementation verifies that altering current test targets changes neither recommendations nor query choices and that changing test labels cannot alter calibration. Figure 7 and Algorithm 1 separate this scenario from measured operational recovery.

Algorithm 1. Shared gating with controlled recovery and fallback

```text
Input: dated packet, frozen predictor, calibration-only radii, τ=0.25.
1. Apply the declared predictor-specific dated-input requirement.
2. Predict point-depth VWC; form the clipped empirical prediction interval.
3. Apply the selected age, radius or decision-stability gate.
4. If advice is issued, save prediction, source date and binary recommendation.
5. After abstention, check for a newer valid record observed before the decision.
6. If recovery is enabled and that delayed record exists, make at most one query.
7. Re-evaluate with the recovered record; record recovery issuance separately.
8. If still abstaining and fallback enabled, apply calibrated persistence stability.
9. Save fallback issuance or remaining abstention with its reason.
10. Score only when the measured target is available; never alter earlier advice.
Output: immutable advice/abstention, source cutoff and query/fallback accounting.
```

### Error measures and abstention consequences

All-date coverage is issued advice divided by every evaluation date. Prediction risk is |ŷ−y|>0.03 among issued cases with measured targets. The tolerance is an engineering assumption, not a crop-stress boundary. Policy disagreement is whether issued binary advice differs from the declared threshold rule applied to the measured sensor target. It tests agreement with that rule rather than independently established irrigation correctness.

A positive-reference opportunity is a measured target below τ. A missed opportunity includes both abstention and an issued request-zero on such a date. False positives are request-positive recommendations when the measured target is at/above τ. Reporting these counts exposes the cost of withholding advice within the illustrative policy. It does not measure missed irrigation during a crop-sensitive stage, yield loss or water-stress exposure. Those consequences require crop-stage information and independently justified root-zone decision targets.

Predictor MAE is evaluated on exactly matched measured eligible cases. For matched-coverage diagnostics, those cases are ranked by observation age or calibrated radius with ties resolved by series and date. Errors are compared at 25%, 50%, 75% and 100% of this common subset. This retrospective ranking diagnostic is distinct from operational all-date coverage. Maximum observed coverage at a ten-percent error limit is a post-test frontier, not a deployment threshold or guaranteed risk control.

### Location quality and dependence diagnostics

Original interval coverage and revised empirical-radius coverage are reported by municipality and delay. Quarter-level summaries retain each available season segment and both test partitions. Four municipality groups give limited independent replication; neither their bootstrap intervals nor hundreds of dates establish farm-population reliability. New analyses remain descriptive and do not claim a prespecified confirmatory significance result.

Cook Farm evaluation covers the 30-cm channel, forty-two monitoring locations and April–October 2014/2015. Conservative filtering excludes range-invalid, missing, freezing and source-flagged observations. The advisory sensitivity retains flatness, spike and break warnings as uncertain rather than proven invalid readings. A common persistence predictor and fixed rolling quantile policy use only arrived forecast errors. Adaptive conformal inference supplies relevant context for sequential uncertainty under shift [28], but no theorem is transferred to the HMAOS heuristic.

The software audit checks causal input cutoffs, calibration-only fitting, past-only recovery and unchanged original input hashes. Full source, individual decisions, calibration values, group summaries and all ranking points are retained. Existing freezes remain internal traceability records rather than external preregistration. New independent sensor/profile validation and public archival release are separate requirements.

## Results

### Equal gates remove the observed architecture difference

The contract replay contained 7,360 cases in fifty-two source series from two sites. Only 1,453 cases satisfied the declared contract, giving 19.74% coverage. HMAOS and the simple rule with the same gate produced identical decisions and abstentions; both had zero contract-unsupported issuance and cap violations. Ungated pathways issued on all dates, including 5,907 that failed the adaptive contract. These are software-admissibility results. The equality result is retained rather than presenting gate enforcement as an architectural advantage.

Coverage varied from 7.37–8.05% in the Texas sunflower groups to 20.09–20.74% in the Colorado groups. Additional delays eliminated sufficient cases under the one-day freshness assumption. Constructed faults generated 8,718 rejected cases, which confirm conformance to the same rules used to label them. Table 3 and Figure 3 show the availability cost; the original sensitivity and source-series counts remain in the supplement.

**Table 3 Original matched contract replay**

| Method | Issued / coverage % | Supported | Abstained | Unsupported | Cap violations |
| --- | --- | --- | --- | --- | --- |
| HMAOS | 1,453 / 19.74 | 1453 | 5907 | 0 | 0 |
| Same rule + same gate | 1,453 / 19.74 | 1453 | 5907 | 0 | 0 |
| Capped rule, no gate | 7,360 / 100.00 | 1453 | 0 | 5907 | 0 |
| Fixed schedule | 7,360 / 100.00 | 1453 | 0 | 5907 | 0 |

7,360 cases; 1,453 contract-sufficient and 5,907 insufficient. Both gated paths have zero unwarranted abstentions. HMAOS equals the equally gated rule.

![Figure 3](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_3.png)

Figure 3. Contract-sufficient coverage by source site and crop-year. All groups remain visible; treatment series and dates are not independent farms.

### Persistence remains the primary prediction comparator

Nominal sensor testing contained 1,697 dates, 891 measured targets and 877 common eligible measured cases. Persistence MAE was 0.00815 m³ m⁻³, trend MAE 0.00995 and ridge MAE 0.01358. Thus the added gate comparison does not repair the original predictor's disadvantage. The soil-only ungated persistence pathway issued 1,244 recommendations, giving 73.31% all-date coverage compared with 63.41% under common weather-dependent eligibility. Its additional advice does not demonstrate hierarchy benefit; it exposes the availability cost of requiring an input that persistence does not need. Of the 168 extra issued dates, only four had a measured target; the remainder are unscoreable and cannot be treated as validated advice. Table 4 gives prediction risk and policy disagreement on common targets. Figure 4 reports matched-coverage comparisons under every delay, including descriptive reversals. The common radius is proportional to the square root of age, so age and radius rankings coincide within each predictor and delay. They provide no distinct ranking benefit. Coverage at an observed risk threshold is not presented as a prospective guarantee.

**Table 4 Predictor comparison on the common nominal measured subset**

| Predictor | Matched targets | MAE VWC | Error risk % | Policy disagreement % |
| --- | --- | --- | --- | --- |
| persistence | 877 | 0.00815 | 3.88 | 4.79 |
| trend | 877 | 0.00995 | 6.27 | 6.61 |
| ridge | 877 | 0.01358 | 8.44 | 11.52 |

Error threshold 0.03 m³ m⁻³; policy threshold 0.25. Same measured cases for all predictors. New comparisons are exploratory.

**Table 5 Nominal prediction error at matched measured-subset coverage**

| Predictor / ranking | 25% risk | 50% risk | 75% risk | 100% risk |
| --- | --- | --- | --- | --- |
| persistence age | 4.09 | 5.01 | 4.26 | 3.88 |
| persistence radius | 4.09 | 5.01 | 4.26 | 3.88 |
| ridge age | 6.82 | 9.34 | 8.97 | 8.44 |
| ridge radius | 6.82 | 9.34 | 8.97 | 8.44 |
| trend age | 4.55 | 7.29 | 6.53 | 6.27 |
| trend radius | 4.55 | 7.29 | 6.53 | 6.27 |

Common measured eligible subset n=877. Rankings do not use errors; evaluation-subset selection uses target availability. This is a diagnostic, not an all-date issuance threshold. Age and radius ranks coincide.

![Figure 4](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_4.png)

Figure 4. Matched-coverage ranking diagnostics on measured eligible cases. Same predictor and age/radius ranks coincide. The ten-percent line is a descriptive reference, not a guarantee.

### Interval calibration varies by location

The original combined ridge interval had 76.40% pooled coverage despite its nominal 90% level. Location-specific nominal coverage was 65.24% in Herent, 86.47% in Kinrooi, 92.54% in Kruisem and 70.42% in Sint-Katelijne-Waver. Pooling therefore obscured substantial undercoverage at two locations. Table 6 and Figure 5 show the original and common-calibration diagnostics. Larger conservative radii can improve empirical coverage while withholding more advice; improved coverage alone is not evidence of a better decision system.

The common radii are calibration-only baselines tested retrospectively on already inspected partitions. They are not independently validated repairs, and no radius is tuned to remove an observed location failure. Full location-by-delay and quarter summaries accompany the results. Undefined radius or zero issuance remains visible rather than being scored as zero risk.

**Table 6 Nominal interval calibration and location support**

| Municipality | Targets | Original ridge % | Persistence age % | Ridge age % | Trend age % |
| --- | --- | --- | --- | --- | --- |
| Herent | 374 | 65.24 | 97.86 | 94.65 | 97.33 |
| Kinrooi | 133 | 86.47 | 89.47 | 88.72 | 90.23 |
| Kruisem | 228 | 92.54 | 96.93 | 97.37 | 97.37 |
| Sint-Katelijne-Waver | 142 | 70.42 | 93.66 | 90.14 | 95.07 |

Nominal level 90%. Age radii use calibration-only worst-municipality quantiles; evaluation is retrospective on consumed targets. Percentages are empirical coverage, not guarantees.

![Figure 5](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_5.png)

Figure 5. Location-specific interval coverage. Conservative common calibration remains a retrospective baseline and is not an independently validated repair.

### Stable advice has an availability cost

At τ=0.25, persistence decision stability issued 628 recommendations, of which 581 could be scored. Coverage was 37.01% and policy disagreement 0.17%, representing one disagreement on the scored subset. However, it missed 169 of 571 positive-reference opportunities. The age-one persistence policy had 52.15% coverage, 4.65% disagreement and forty-two missed positive-reference opportunities. These differing selected cases prevent interpreting the lower disagreement as uniformly better advice.

Under three additional delay days, persistence stability issued 204 recommendations and missed 417 positive-reference opportunities. Ridge stability issued 436 recommendations but retained the weaker nominal predictor and missed 275 opportunities. A ridge-to-persistence fallback raised nominal issuance to 678, including 134 fallback-issued cases, while still missing 146 positive-reference opportunities. Table 7 and Figure 6 present both error and withheld-request measures. The threshold sensitivities at 0.20 and 0.30 remain descriptive engineering scenarios.

**Table 7 Availability and declared-policy agreement without recovery**

| Delay / policy | Issued / scored | Coverage % | Policy error % | Missed positives |
| --- | --- | --- | --- | --- |
| 0 / persistence age one | 885 / 860 | 52.15 | 4.65 | 42 |
| 0 / persistence decision stable | 628 / 581 | 37.01 | 0.17 | 169 |
| 0 / ridge decision stable | 544 / 477 | 32.06 | 0.21 | 167 |
| 0 / ridge fallback no recovery | 678 / 604 | 39.95 | 0.17 | 146 |
| 0 / persistence soil only no gate | 1244 / 881 | 73.31 | 4.77 | 28 |
| 0 / persistence soil only decision stable | 634 / 583 | 37.36 | 0.17 | 167 |
| 1 / persistence age one | 0 / 0 | 0.00 | Undefined | 571 |
| 1 / persistence decision stable | 379 / 353 | 22.33 | 0.00 | 306 |
| 1 / ridge decision stable | 469 / 395 | 27.64 | 0.25 | 229 |
| 1 / ridge fallback no recovery | 534 / 457 | 31.47 | 0.22 | 212 |
| 1 / persistence soil only no gate | 1234 / 871 | 72.72 | 7.81 | 48 |
| 1 / persistence soil only decision stable | 500 / 455 | 29.46 | 0.22 | 241 |
| 3 / persistence age one | 0 / 0 | 0.00 | Undefined | 571 |
| 3 / persistence decision stable | 204 / 187 | 12.02 | 1.60 | 417 |
| 3 / ridge decision stable | 436 / 337 | 25.69 | 0.59 | 275 |
| 3 / ridge fallback no recovery | 460 / 356 | 27.11 | 0.84 | 267 |
| 3 / persistence soil only no gate | 1214 / 852 | 71.54 | 11.03 | 72 |
| 3 / persistence soil only decision stable | 204 / 187 | 12.02 | 1.60 | 417 |

1,697 dates and 571 positive-reference targets per delay. Missed includes abstention or request-zero on positive targets. Error uses only scoreable issued cases; not crop-safety labels.

![Figure 6](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_6.png)

Figure 6. Nominal availability and abstention consequences for the illustrative threshold rule. Missed requests are policy proxies, not measured crop-stress or yield effects.

### Recovery gains depend on assumed access and comparator

Under three extra delay days, persistence stability coverage increased from 12.02% without recovery to 36.71% with idealised access to pending past records. It attempted 726 queries and recovered 419 additional issued recommendations, or 0.577 per query. Its scored policy disagreement was 0.69%, while missed positive-reference opportunities fell to 169. There were no recovery queries in the nominal condition because its valid past records were already available under the assumed arrival rule.

The age-one persistence comparator receiving the same recovery permission issued 885 recommendations under the three-day delay, but needed 924 queries and had higher scored disagreement. Ridge recovery with fallback issued 716 recommendations using 564 queries; 151 recommendations were issued after recovery and 129 through fallback. This shows a cost–availability trade-off among declared workflows rather than a demonstrated hierarchical or generative-AI effect. Table 8 separates recovery and fallback effects. The soil-only persistence stability/recovery pathway issued 626 recommendations in the three-day-delay scenario using 738 queries, with 422 issued after recovery; its distinct input contract and calibration are labelled separately. Query-count accounting cannot establish the value or feasibility of a real acquisition service.

**Table 8 Controlled recovery and fallback accounting**

| Delay / workflow | Coverage % | Policy error % | Queries | Recovery issued | Fallback issued |
| --- | --- | --- | --- | --- | --- |
| 0 / persistence recovery | 37.01 | 0.17 | 0 | 0 | 0 |
| 0 / persistence age one recovery | 52.15 | 4.65 | 0 | 0 | 0 |
| 0 / ridge recovery no fallback | 32.06 | 0.21 | 0 | 0 | 0 |
| 0 / ridge recovery with fallback | 39.95 | 0.17 | 0 | 0 | 134 |
| 0 / persistence soil only recovery | 37.36 | 0.17 | 0 | 0 | 0 |
| 1 / persistence recovery | 36.54 | 0.17 | 528 | 241 | 0 |
| 1 / persistence age one recovery | 52.15 | 4.65 | 885 | 885 | 0 |
| 1 / ridge recovery no fallback | 33.06 | 0.21 | 483 | 92 | 0 |
| 1 / ridge recovery with fallback | 40.54 | 0.16 | 483 | 92 | 127 |
| 1 / persistence soil only recovery | 38.07 | 0.17 | 431 | 146 | 0 |
| 3 / persistence recovery | 36.71 | 0.69 | 726 | 419 | 0 |
| 3 / persistence age one recovery | 52.15 | 4.65 | 924 | 885 | 0 |
| 3 / ridge recovery no fallback | 34.59 | 0.62 | 564 | 151 | 0 |
| 3 / ridge recovery with fallback | 42.19 | 0.50 | 564 | 151 | 129 |
| 3 / persistence soil only recovery | 36.89 | 0.68 | 738 | 422 | 0 |

Query exposes at most one valid past delayed record under ideal immediate-access assumptions. Recovery and fallback contributions are counted separately. No measured latency or monetary cost is available.

![Figure 7](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_7.png)

Figure 7. Controlled recovery cost–availability comparison. All recovery-capable comparators receive the same permission. Instant access to pending past observations is assumed; no operating acquisition cost is measured.

### Quality conventions can dominate external availability

Cook Farm's primary quality rule left 173 target dates out of 17,976 evaluation dates. The age-conditioned online gate issued thirty-one recommendations, twenty-nine of which could be scored, with zero observed errors above 0.03. The resulting 0.172% all-date availability prevents a reliable usefulness or zero-risk claim. The one-day age comparator issued 172 recommendations with sixty-six scoreable cases.

The separately labelled advisory sensitivity retained 15,150 targets and yielded 77.10% all-date coverage for the same online age policy. Its favourable conditional error estimate does not invalidate the primary failure or prove the warning-flagged readings are accurate. Figure 8 and the supplement retain both interpretations. The result identifies target quality and availability as part of the evaluation design rather than interchangeable preprocessing choices.

![Figure 8](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_8.png)

Figure 8. Cook Farm quality sensitivity. The conservative primary analysis and advisory sensitivity have different usable measurements but the same evaluation dates; neither is silently replaced.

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

Recent agent and retrieval systems establish technical overlap with the broad original HMAOS architecture [1][2]. Quantitative-model and decision-policy studies connect their components to explicit agricultural objectives [4][5]. The present study contributes a bounded evaluation protocol and evidence-handling case, while operational controller and farm-decision studies demonstrate a level of outcome assessment that this work does not provide [6][7]. It does not assert that competing systems lack evidence checks, abstention or recovery unless their accessible text establishes that fact.

Dense/hybrid retrieval and passage-applicability annotation would be needed if retrieval became the principal contribution. Here it is supplementary because the existing retriever cannot change approved actions. Expanding the roster or substituting a larger language model would not establish the missing intervention or independent novelty evidence. A focused new study should first establish compatible measurement support, useful coverage at a declared policy-error constraint and realistic information-access costs.

## Conclusions

Advice availability depends on information access, source quality, predictor choice and the criterion used to abstain. HMAOS offered no observed decision advantage over the simple pathway receiving the same gate and predictor. Persistence remained a strong baseline; low disagreement from decision stability accompanied substantial missed reference-policy opportunities. Idealised recovery restored some advice under constructed delays, but its access and cost assumptions require independent operational validation. The benchmark and individual traces provide a reproducible basis for that assessment. The results establish neither safe field irrigation nor gains in yield, delivered water or profit.

## Data and software availability

Source archives and the versioned local research bundle are identified by persistent identifiers and checksums. The revision package contains protocols, evaluated code, calibration values, individual decisions, all subgroup and sensitivity outputs, citation audits and figure/table builders. Large raw public archives remain at their source repositories under their licences. A publicly accessible archival release of the HMAOS benchmark has not been verified. Public deposit and access checking remain prerequisites before submission; the local package is not described as already published.

## References

[1] Pardo-Pina S, Germer J, Suay-Cortés R, Platero-Horcajadas M, Ferrández-Pastor FJ. An agent-Based service architecture for smart greenhouses: Telemetry analytics and decision support with RAG-grounded LLM agents. Smart Agricultural Technology. 2026;13:101872. https://doi.org/10.1016/j.atech.2026.101872

[2] Park SJ, Choi CW, Jeon YJ, Lee H, Park YJ, Kim MW, et al. An integrated computer vision and RAG-based decision support system for stage-specific environmental control in strawberry greenhouses. Smart Agricultural Technology. 2026;14:102400. https://doi.org/10.1016/j.atech.2026.102400

[3] Li Y, Chu H, Li T, Wu H, Zhu H. Hybrid Large Language Model-quantitative model fusion framework for consistency tuning of open-field white radish planting-to-harvesting. Smart Agricultural Technology. 2026;14:102209. https://doi.org/10.1016/j.atech.2026.102209

[4] Li Y, Hu M, Chen Z, Han Y, Ren D, Xu X, et al. A two-layer intelligent decision-making framework for optimizing irrigation and fertilization scheduling in irrigated farmland systems. Computers and Electronics in Agriculture. 2026;247:111721. https://doi.org/10.1016/j.compag.2026.111721

[5] Mukti AJTW, Ertal C, Delibasi A. Optimizing irrigation decisions with Seq2Seq modeling and deep reinforcement learning. Computers and Electronics in Agriculture. 2026;245:111448. https://doi.org/10.1016/j.compag.2026.111448

[6] Sheline C, Grant F, van de Zande G, Pratt S, Talozi S, Namarneh A, et al. Technical validation of the Predictive Optimal Water and Energy Irrigation (POWEIr) controller for solar-powered drip irrigation. Smart Agricultural Technology. 2026;14:102147. https://doi.org/10.1016/j.atech.2026.102147

[7] Chamara N, Pan Y, Taghvaeian S, Walters C, Proctor C, Rudnick D, et al. Can generative AI make farming decisions? Current status and future pathways – A case study in row crop production with ChatGPT. Artificial Intelligence in Agriculture. 2026;16(2):837-853. https://doi.org/10.1016/j.aiia.2026.03.008

[8] Tefera GW, Ray RL, Jackson R, Deegala B, Akenzua O. Integrating machine learning models with ground sensors to enhance soil moisture prediction in agroecosystems of Texas. Computers and Electronics in Agriculture. 2026;242:111358. https://doi.org/10.1016/j.compag.2025.111358

[9] Srivastava AK, Halder K, Lopez G, Muduchuru K, Barbosa LAP, Rahaman KJ, et al. CropFusionNet: an interpretable deep learning framework for uncertainty-aware crop yield forecasting across Germany. Artificial Intelligence in Agriculture. 2026. https://doi.org/10.1016/j.aiia.2026.08.016

[10] Wu H, Xie N, Fan J, Wang X, Liu H, Zheng H, et al. Autonomous construction of crop pest and disease knowledge graphs at scale via LLM-driven expert modeling. Computers and Electronics in Agriculture. 2026;250:111970. https://doi.org/10.1016/j.compag.2026.111970

[11] Zhao H, Yi S, Sheppard A, van Klinken R, Yang N, Wang J, et al. Integrating machine learning and large language models to enhance risk assessment and priority management for plant biosecurity. Artificial Intelligence in Agriculture. 2026. https://doi.org/10.1016/j.aiia.2026.07.004

[12] Yang W, Fu H, Xu W, Wu J, Liu S, Tan J, et al. Optimized modular transfer learning framework integrating PROSAIL and UAV-based hyperspectral reconstruction for cotton canopy water and nitrogen content retrieval. Artificial Intelligence in Agriculture. 2026;16(2):764-787. https://doi.org/10.1016/j.aiia.2026.03.004

[13] Zareiee M, Zhao B, Palmer C, Mehrad M, Goh YM, Grant R, et al. A human-centric framework for enhancing usability in a vineyard digital twin system. Computers and Electronics in Agriculture. 2026;244:111490. https://doi.org/10.1016/j.compag.2026.111490

[14] Morgan Pereira PH, Costa Piazza G, Usman K, Santos Comelli da Silveira L, Cella Ceriotti V, de Souza Pazin Y, et al. Digital twins in agriculture: A systematic literature review on modeling, semantics, and interoperability. Smart Agricultural Technology. 2026;14:102283. https://doi.org/10.1016/j.atech.2026.102283

[15] Ibnat N, Azad MAK, Chowdhury SS, Giordano JO, Adetunji AO, Islam S. Artificial intelligence in modern agriculture: recent advances, challenges, and future directions: a systematic review. Artificial Intelligence in Agriculture. 2026. https://doi.org/10.1016/j.aiia.2026.08.005

[16] Verdouw C, Tekinerdogan B, Beulens A, Wolfert S. Digital twins in smart farming. Agricultural Systems. 2021;189:103046. https://doi.org/10.1016/j.agsy.2020.103046

[17] Escribà-Gelonch M, Liang S, van Schalkwyk P, Fisk I, Long NVD, Hessel V. Digital Twins in Agriculture: Orchestration and Applications. Journal of Agricultural and Food Chemistry. 2024;72(19):10737-10752. https://doi.org/10.1021/acs.jafc.4c01934

[18] Trout T. USDA-ARS Colorado Maize Water Productivity Dataset 2008-2011. Ag Data Commons. 2016. https://doi.org/10.15482/USDA.ADC/1254006

[19] Comas L, Trout T, Banks G, DeJonge K, Zhang H, Gleason S. USDA-ARS Colorado Maize Water Productivity Dataset 2012-2013. Ag Data Commons. 2018. https://doi.org/10.15482/USDA.ADC/1439968

[20] Trout T, Comas L, DeJonge K, Zhang H. USDA-ARS Colorado Sunflower Water Use and Productivity Dataset. Ag Data Commons. 2025. https://doi.org/10.15482/USDA.ADC/28586066.v2

[21] Evett S, Marek G, Copeland K, Howell TAS, Colaizzi P, Brauer D, et al. Soil Water Content Data for The Bushland, Texas Large Weighing Lysimeter Experiments. Ag Data Commons. 2022. https://doi.org/10.15482/USDA.ADC/1526332

[22] Evett S, Marek G, Copeland K, Howell TAS, Colaizzi P, Brauer D, et al. Evapotranspiration, Irrigation, Dew/frost - Water Balance Data for The Bushland, Texas Sunflower Datasets. Ag Data Commons. 2022. https://doi.org/10.15482/USDA.ADC/1528081

[23] Hendrickx M, Diels J, Vanderborght J, Bombeke S, Matthyssen E, Waverijn A, et al. Soil moisture measurements and field data from agricultural fields in Flanders (2021–2023). KU Leuven RDR. 2025. https://doi.org/10.48804/FQAAAM

[24] Hendrickx MGA, Vanderborght J, Janssens P, Bombeke S, Matthyssen E, Waverijn A, et al. Pooled error variance and covariance estimation of sparse in situ soil moisture sensor measurements in agricultural fields in Flanders. SOIL. 2025;11(1):435-456. https://doi.org/10.5194/soil-11-435-2025

[25] Gasch CK, Brown DJ, Campbell CS, Cobos DR, Brooks ES, Chahal M, et al. A Field‐Scale Sensor Network Data Set for Monitoring and Modeling the Spatial and Temporal Variation of Soil Water Content in a Dryland Agricultural Field. Water Resources Research. 2017;53(12):10878-10887. https://doi.org/10.1002/2017WR021307

[26] Gasch C, Brown D. Data from: A field-scale sensor network data set for monitoring and modeling the spatial and temporal variation of soil moisture in a dryland agricultural field. Ag Data Commons. 2017. https://doi.org/10.15482/USDA.ADC/1349683

[27] Geifman Y, El-Yaniv R. SelectiveNet: A deep neural network with an integrated reject option. Proceedings of Machine Learning Research. 2019;97:2151–2159. https://proceedings.mlr.press/v97/geifman19a.html

[28] Gibbs I, Candès E. Adaptive conformal inference under distribution shift. Advances in Neural Information Processing Systems. 2021;34. https://papers.neurips.cc/paper_files/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html
