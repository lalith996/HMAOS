# HMAOS: Auditable evidence handling and component evaluation for agricultural decision support

## Abstract

Agricultural decision support combines heterogeneous observations, predictive models and recommendation rules, yet evidence for one component can be mistaken for validation of the complete system. This study evaluates the Hierarchical Multi-Agent Agricultural Operating System (HMAOS) through separate input-contract, sensor-prediction, soil-water and citation-retrieval experiments. Public agricultural archives supply measured inputs and targets; no HMAOS recommendation was delivered to a farm. A dated evidence replay contained {{evidence_n}} cases, of which {{evidence_sufficient}} satisfied the declared input contract. HMAOS issued advice on {{evidence_coverage}}% of cases and exactly matched a simple rule supplied with the same gate. In Belgian sensor tests, a combined gate achieved {{belgium_coverage}}% all-date coverage and {{belgium_risk}}% conditional error risk at a tolerance of 0.03 m³ m⁻³, while the underlying ridge predictor had higher mean absolute error than persistence. Conservative quality filtering at Cook Agronomy Farm left {{cook_targets}} targets across {{cook_dates}} evaluation dates; the online age-conditioned gate issued {{cook_issued}} recommendations with only {{cook_scored}} scoreable targets. A frozen soil-water model failed its declared comparator criterion in both Colorado years and performed worse than persistence after transfer to Texas. On an external agricultural question benchmark, BM25 increased author-reference-document Hit@1 from {{retrieval_old_hit1}}% to {{retrieval_new_hit1}}%, with a paired document-cluster interval of {{retrieval_ci_hit1}} percentage points for the difference. The result supports a retrieval-component improvement, while matched controls and transfer failures prevent claims of superior irrigation, yield or profit. The study provides an auditable evaluation case for distinguishing evidence availability, predictive validity and intervention outcomes.

Keywords: agricultural decision support; evidence sufficiency; selective prediction; soil-water modelling; information retrieval; reproducibility

## 1. Introduction

Agricultural decision systems must connect information produced at different places, depths and times. A soil sensor reading, a weather record and an extension document each provide a different kind of evidence. Combining these records in a software architecture does not establish that its recommendations improve farming outcomes. An assessment therefore needs to distinguish whether an input is admissible, whether a predicted state is accurate, whether a recommendation follows a resource constraint, and whether applying that recommendation changes an agricultural outcome.

A review of agricultural decision support describes varied uses of artificial intelligence across farming decisions [cite:zhai]. Work on semantic web technology in agriculture examines the representation and integration of agricultural information [cite:drury]. These studies motivate explicit information interfaces, but they do not validate the interfaces or recommendations in HMAOS. The present study concerns the evidence needed to make those interfaces testable.

Digital-twin research provides another relevant context. Verdouw et al. describe digital twins in smart farming through a framework and agricultural use cases [cite:verdouw]. A later review discusses the orchestration and application of agricultural twins [cite:orchestration]. In HMAOS, the term digital twin refers to a research simulation and state-estimation pathway connected to historical data. There is no continuously monitored physical farm receiving its actions. This distinction matters because an internally consistent state update can still be inaccurate at a new site.

Existing irrigation research also places limits on the claims that an architecture alone can support. Conde et al. investigate an adaptive and predictive irrigation decision support system with people in the control loop [cite:conde]. Svensen et al. study chance-constrained stochastic model predictive control for greenhouse production under parametric uncertainty [cite:svensen]. HMAOS does not introduce these control concepts or implement a validated greenhouse production model. Its resource coordinator is assessed as a software mechanism, and its irrigation requests remain illustrative recommendations.

Selective prediction allows a system to decline a prediction when it cannot meet an acceptance criterion; SelectiveNet is an established formulation of this approach [cite:selectivenet]. Agricultural use adds practical complications: naturally absent targets, sensor calibration error, arrival delays and changes in measurement support. A low observed error rate among a few issued predictions can coexist with advice being unavailable on nearly every evaluation date. For this reason, this study reports coverage and conditional error risk together.

Retrieval introduces a separate question. A condition-aware agricultural retrieval system has been studied using crop, stage and environmental metadata [cite:wang]. AgriAdviceQA provides agricultural questions and an associated document corpus within research on trust indicators for retrieval-augmented advice [cite:agriadvice]. These precedents establish that retrieval and context handling are existing areas of research. The HMAOS retrieval experiment assesses whether a conventional lexical method improves recovery of benchmark author-reference documents over the project's initial substring search. It does not assess generated answers or agricultural intervention quality.

The study asks three questions. RQ1: does HMAOS change evidence-supported issuance or resource compliance when a simple comparator receives the same evidence gate? RQ2: do dated predictive components remain useful under held-out years, locations, measurement conventions and source-quality restrictions? RQ3: does a separately frozen retrieval component improve recovery of author-reference documents on an external question set? The contribution is an integrated, reproducible case study of these questions, with equivalence, infeasibility and failed transfer retained in the research record. A claim of a new control law, a validated benefit from agent hierarchy, or measured farm improvement is outside the evidence collected here.

## 2. Materials and methods

### 2.1. Study design and experimental units

The study uses separate experiments rather than a pooled agricultural performance score. Contract replay assesses whether information satisfies declared software requirements. Selective prediction assesses errors against measured sensor-derived targets. Water-model tests assess conditional reconstruction of soil-water states. Citation retrieval assesses recovery of an author-linked document identifier. These outcomes have different denominators and cannot be combined into a single percentage improvement.

Table 1 lists the principal source archives and their measurement support. The Colorado maize archives contain water-productivity experiments from 2008–2011 and 2012–2013 [cite:lirf2008][cite:lirf2012]. The Colorado sunflower archive supplies further water-use records [cite:sunflower]. Bushland soil-water and sunflower water-balance archives supply the Texas inputs used in contract replay [cite:bush_soil][cite:bush_balance]. These are historical experimental records, not measurements of HMAOS interventions.

Belgian sensor evaluation uses the public Flanders archive [cite:flanders]. Its associated measurement-error study examines calibration and sparse sensor measurements [cite:hendrickx]. Cook Agronomy Farm is described in a published field-scale sensor-network study and its public data archive [cite:cook_paper][cite:cook_data]. Multiple probes, dates or monitoring locations within these archives do not establish independent farms. A separate processing-tomato archive supplies an additional sensor diagnostic [cite:tomato].

[[TABLE:1]]
[[FIG:1]]

### 2.2. Architecture and scope of implementation

HMAOS retains a six-layer roster containing 18 named roles: sensing, field operation, core planning, supply, market and meta-level policy/audit. Six roles are configured as operational in the research roster: SoilSensor, WeatherSensor, CropMonitor, IrrigationScheduler, PolicyAgent and AuditAgent. The other roles require inputs or models that are unavailable for the evaluated pathway. Table 2 identifies each role and status. An operational configuration flag is not evidence that a role was independently validated or ran as an autonomous agent in every experiment.

The evaluated pathway accepts typed dated records, checks admissibility, obtains a prediction or a transparent request, applies a resource coordinator and writes a decision record. Each component can be run independently. Retrieval is evaluated as a separate service. In the existing engine, retrieval supplies citations after action approval and cannot change the approved irrigation action. The optional BM25 service has not been substituted for the default engine or integrated into a validated decision policy.

The coordinator checks finite, nonnegative requests and budgets, rejects duplicate spatial identifiers and applies proportional scaling when aggregate requests exceed the shared budget. For water requests rᵢ and budget B, the approved quantity is uᵢ = rᵢ min(1, B/Σrⱼ), with a zero-request convention. This establishes cap compliance by construction. It does not establish an optimal irrigation distribution or represent delivered volume without a validated area mapping. An amendment-name allowlist is a project rule; it does not establish organic certification.

[[TABLE:2]]
[[FIG:2]]

### 2.3. Time-aware evidence contracts

Each usable observation records a source identifier, variable, value, unit, spatial/profile support, observation time and arrival time. A decision at time t can use only a record observed before t and arrived no later than t. Arrival must follow observation. Contract replay additionally requires a unique record, a finite nonnegative value, correct source and units, compatible profile support and observation age no greater than one day. Soil deficit, previous-day rain and previous-day water demand are required. The demand variable is source-dependent: Colorado uses a reference-demand record, whereas the Texas replay includes previous measured lysimeter evapotranspiration. That Texas quantity is historical information, not an available forecast of future crop demand.

Historical ingestion logs are unavailable, so next-day arrival is an explicit assumption. Additional one- and three-day soil delays are controlled scenarios. They are not claimed to be measured communication failures. Naturally missing observations are retained. The observation, assumed arrival, issuance and later scoring events are separated in the trace, as illustrated in Figure 3. Missing targets remain missing; their absence cannot be interpreted as a correct prediction.

[[FIG:3]]
[[ALG:1]]

### 2.4. Matched contract-replay comparators

Four pathways receive identical source records and daily permission budgets: HMAOS; a simple capped rule with the same evidence gate; the capped rule without the gate; and a fixed schedule. The transparent capped request is min(B, max(0, D − 40 − P)), where D is the admissible deficit in millimetres and P is previous rain. The 40-mm threshold is an experimental assumption. Neither comparator is called standard farmer practice because no evidence establishes its use by farmers at these sites.

An issued zero-water recommendation counts as advice; abstention is a distinct recorded decision. Thus fixed-schedule days with zero requested water remain issued recommendations. Primary measures are all-date advice coverage, supported issuance, correct contract abstentions, unwarranted abstentions, unsupported issuance, cap violations and exact action differences. Here, “correct” refers to agreement with the specified input contract, not to an independently established agronomic decision.

Six constructed faults are applied to contract-sufficient cases. Their labels are derived from the same contract requirements, although the checking implementation is separate. These cases test software conformance. They must not be counted as independent real-world validation. Sensitivities use daily caps of 0, 4 and 16 mm and additional delays. Schema retrieval on/off and shuffled-schema controls assess the availability of source interpretation, not a generative-model effect.

### 2.5. Belgian sensor prediction and selective issuance

The Flanders archive is partitioned before scoring: non-Herent 2021 records support development, non-Herent 2022 records support calibration, non-Herent 2023 records form a chronological test, and all Herent records from 2021–2023 form a held-out location test. The development and calibration municipalities are Kinrooi, Kruisem and Sint-Katelijne-Waver. Municipalities provide grouping proxies; the source does not supply enough identifiers to establish independent farm replication.

The primary target is daily mean published generic-calibration volumetric water content at 15 cm. A day requires at least 12 distinct timestamps and two valid probes per timestamp. Values outside 0.01–1 m³ m⁻³ and conflicting duplicate timestamps are excluded. Windows start at recorded planting and end at the next planting or 180 days, whichever occurs first. This is an evaluation window rather than a verified harvest interval. Manual samples with 0–30-cm support are not substituted for point-depth sensor targets. Source-derived calibration using the full archive is not applied to the held-out values.

Persistence, a last-three-observation trend and a ridge increment predictor are compared on matched targets. Ridge penalty is fixed at 10. Development-only standardisation supplies 14 features: last water content, observation age, prior slope and variability, cumulative arrived rain/irrigation/reference evapotranspiration, preceding weather summaries and cyclic season indicators. The current day's weather, irrigation and soil moisture are withheld. Predictions are clipped to the accepted water-content range.

Early 60% and later 40% development subsets generate out-of-sample development residuals for error-model fitting. Fixed ridge models predict log absolute error. The combined model adds observation age and development-support distance to uncertainty features. Error scales are clamped to 0.001–0.5; calibration normalised residuals supply finite-sample empirical 90% interval radii. This construction is not a distribution-free coverage guarantee under location shift and temporal dependence.

Candidate gates are selected from 21 calibration score quantiles. Issuance is maximised subject to empirical error risk ≤0.10 in each calibration municipality, at least 20 scored issued records per group and interval half-width ≤0.03 m³ m⁻³. If no threshold qualifies, the gate abstains everywhere. A pre-score amendment added age-bin calibration using bins 1, 2, 3, 4–7 and 8–30 days to strengthen the simple comparison. All thresholds are frozen before the two test partitions are scored.

The event |ŷ − y| > 0.03 defines prediction error risk. This is an engineering tolerance, not a validated crop-safety boundary. Every issuing policy shares an illustrative request max(0, (0.25 − ŷ) × 150), capped at 8 mm/day and 350 mm per module-year. The 0.25 target and 150-mm conversion are declared assumptions. Historical delivered irrigation remains an input to prediction; recommendations do not change the historical trajectory. Requested-water totals therefore cannot establish water savings.

[[ALG:2]]

### 2.6. External online reliability at Cook Agronomy Farm

After inspecting the Belgian results, those data become development evidence for revisions. The Cook Farm experiment uses a common persistence predictor and a fixed prequential calibration rule rather than transferring the Belgian regression coefficients. The source covers a single research farm, 42 monitoring locations and the 30-cm channel in April–October 2014 and 2015. Quality parsing is specified before examining prediction errors.

The primary rule conservatively excludes missing/range-invalid values, freezing conditions and source quality flags. A separately labelled advisory sensitivity retains flatness, spike and break warnings while excluding invalid and freezing observations. A flatness warning does not by itself prove a sensor failed. The sensitivity therefore exposes the consequence of a quality convention; it cannot replace the primary analysis after seeing favourable errors.

Online gates require at least 20 arrived forecast errors and use the latest 30. The error-only gate takes an empirical 90% absolute-error quantile. The age-conditioned gate normalises past errors by the square root of their recorded observation age and multiplies the quantile by the square root of current age. An age-binned comparator uses the same fixed age bins as above. Forecasts are saved even on abstaining dates so later calibration is not restricted to previously issued advice. No current or future target enters the current window. This is online adaptation on arrived external outcomes, rather than a model whose parameters remain fixed throughout testing.

Empirical quantile adaptation is related to the broader literature on inference under distribution shift, including adaptive conformal inference [cite:aci]. The age-normalisation rule used here is a heuristic with no proven coverage or farm-safety guarantee. All gates use the same 0.03 tolerance, maximum soil age of 30 days, illustrative controller and resource limits. Zero observed errors among a small number of scoreable recommendations is reported with that denominator.

[[ALG:3]]

### 2.7. Soil-water model selection, conditional tests and transfer

The first repaired model uses a simplified water balance informed by established crop evapotranspiration and depletion concepts in FAO-56 [cite:fao56]. It is not a complete FAO-56 implementation, AquaCrop or a new physical model. Development uses Colorado 2011–2013 records; earlier 2009 and 2010 experiments are reserved for scoring. Earlier-year testing is not prospective temporal validation.

For deficit D, capacity C, rain fraction f, irrigation efficiency η and supply S = fP + ηI, a bounded stress factor modifies potential demand. Actual evapotranspiration cannot exceed available water. Drainage is max(0, S − D − ET), and Dₜ₊₁ = Dₜ − S + ET + drainage. A depletion parameter p is clipped to 0.1–0.8 after adjustment for potential demand. The selected single-reservoir parameters are C = 150 mm, demand multiplier 0.8, f = 1 and η = 1. Default, dual-coefficient, fitted linear and persistence comparators receive the same available information.

Observed current-day weather drives conditional end-of-day reconstruction. These results are not morning forecasts based only on available weather predictions. State updates assume next-day arrival; delayed corrections replay the state without rewriting previously saved forecasts. Three-day delay and open-loop conditions expose sensitivity to observation updates. The nominal treatment of blank management cells assumes no logged event, but the source does not establish that every blank equals a measured zero. A strict numeric-management sensitivity is therefore reported.

The declared decision criterion requires at least 10% lower nominal MAE than every comparator and a positive lower paired calendar-block interval in both reserved years. It is an internal research threshold, not a journal acceptance requirement. The unchanged frozen model is then transferred to Bushland 2016 and 2018 maize data. The legacy transfer uses a 105-cm measurement operator and an imposed reference profile. Four lysimeters and multiple tubes at this location are subsamples of one external farm. Failed transfer is retained.

### 2.8. Profile-depth revision and reserved-data eligibility

After the failed Texas test, 2016 and 2018 outcomes are consumed development data. A revised model represents eight 20-cm cells over 0–160 cm, centred at the observed depths 10, 30, …, 150 cm. Point measurements are treated as cell means, so reconstructed storage is W = 200 Σθᵢ mm. Complete valid depth profiles are required; missing depths are not interpolated. Figure 5 and Appendix Table A1 distinguish measurement centres, cell support and published horizons.

Hydraulic estimates are taken from Table 2 of Anapalli et al. [cite:anapalli]. That study's profile combines nearby measurements, pedotransfer and inverse refinement; it does not provide independently measured hydraulic parameters for every later neutron tube. Rounded printed horizons are interpreted as contiguous boundaries at 0, 15, 41, 74, 112 and 189 cm. Thickness-weighted overlap supplies cell field capacity, wilting point and saturation. Integrated 160-cm values are 414.270, 275.400 and 646.380 mm, respectively. Saturation and field capacity must not be treated as measured targets at each current tube.

Rain enters the top cell; East subsurface drip enters the second cell, and West sprinkler irrigation enters the top. Above-saturation excess cascades downward. Water above field capacity is released at rate 1 − exp(−kΔt), constrained by receiving-cell space. Soil evaporation is limited by top-cell water above wilting point; transpiration is allocated by assumed rooting depth and stress. Root depth increases from 0.2 m by 0.02 m/day to at most 1.4 m. No lateral or upward flow, runoff, interception or hypoxia is modelled. Outflow at 1.6 m is a model boundary flux, not observed deep lysimeter drainage.

A development grid has four demand multipliers, four drainage rates and two root-weight profiles, giving 32 candidates. Selection uses equally weighted year-by-lysimeter storage MAE. The selected demand multiplier is 0.8, drainage rate 0.1 day⁻¹ and uniform root weights. Selection performance is development performance. Reserved 2013 evaluation fails the complete-forcing requirement because pressure is absent from the required weather input. A further 1994 reservation fails usable soil-clock requirements before numerical soil targets are examined. Neither run supplies a valid accuracy result.

Replacement-site screening uses the Sustainable Corn CAP archive and its source dictionary [cite:corncap]. Measured field capacity at 33 kPa, wilting point at 1500 kPa and bulk density are grouped by site, plot and year. Saturation would be estimated from bulk density and an assumed particle density of 2.65 g cm⁻³; it is not a measured source variable. A 160-cm target requires compatible independent profile parameters and complete forcing/timing conventions. Numeric candidate sensor, evapotranspiration and harvest outcomes remain uninspected during this metadata screen. A shallower model would require a newly specified target and protocol, not an unnoticed substitution for the 160-cm test.

[[FIG:4]]
[[FIG:5]]
[[ALG:4]]

### 2.9. External retrieval experiment

The corpus and benchmark are pinned to AgriAdviceQA repository commit f1b9c91f21507918daa7949d0b15f14cbd41b30a. Its source study provides the benchmark context [cite:agriadvice]. The implementation retains 3,385 documents and constructs 32,565 chunks of 250 words with 20-word overlap. The benchmark contains 100 questions. Two questions are excluded because their author-reference document identifiers are absent from the corpus; they are not relabelled to a convenient document. There are 98 eligible questions associated with 72 distinct reference-document groups, split equally between advice and information questions.

The initial HMAOS method lowercases text, extracts unique alphanumeric query terms longer than two characters and scores the presence of each term as a substring. A cached implementation preserves this scoring and lexical tie-breaking. The comparator uses conventional BM25, an established probabilistic relevance method [cite:bm25]. Parameters are fixed at k₁ = 1.2 and b = 0.75. Unique alphanumeric query terms of all lengths are retained. Both methods index the same title and chunk text, rank only positive scores and break ties by chunk identifier. The comparison therefore assesses two complete frozen lexical pipelines, including their different token handling, rather than isolating only the scoring formula.

For document frequency df(t), corpus size N, term frequency tf(t,d), chunk length |d| and mean length L, the BM25 term contribution is log(1 + (N − df(t) + 0.5)/(df(t) + 0.5)) × tf(t,d)(k₁ + 1)/(tf(t,d) + k₁(1 − b + b|d|/L)). This is a standard comparator, not a new HMAOS retrieval algorithm. Model parameters are not tuned against question labels.

Only question text is available to ranking. Benchmark answers, contexts, titles and author-reference identifiers are masked until predictions are written and their code/source hashes are frozen. Ranking units are chunks. A hit occurs if any of the first k chunks has the benchmark's parent reference-document identifier. Repeated chunks from one document occupy repeated rank positions; results are not deduplicated document rankings. Hit@1, Hit@3, Hit@5 and reciprocal rank truncated at five are computed. The labels identify one author-reference document per question and are not exhaustive judgements of every relevant document. Figure 6 shows this separation.

[[FIG:6]]
[[ALG:5]]

### 2.10. Statistics, reproducibility and reporting rules

Table 3 defines the measures. Advice coverage uses all evaluation dates; error risk uses issued predictions with measured targets. These denominators are reported separately. Risk is undefined if no issued prediction can be scored. A confidence interval across dates or probes does not establish a population of independent farms.

Contract coverage uses whole treatment-year or lysimeter-year series blocks. Belgian intervals use 1,000 municipality resamples with seed 20261002; four grouping units make them descriptive. Water-model comparisons use 2,000 paired seven-day calendar-block resamples, keeping treatments/tubes together, with seed 20261002. Retrieval uses 2,000 paired reference-document-cluster resamples with seed 20261003, keeping questions linked to the same document together. Retrieval intervals apply to this benchmark and clustering scheme, not to all possible agricultural questions. Metrics and operating points are frozen before scoring; descriptive sensitivities are not used to replace the primary decision criterion.

Protocols, commits, source checksums, fitted models, exclusion reasons and individual outputs form the reproducibility record. Internal Git freezes document order of execution; they are not external preregistration. Once an evaluation has been inspected, its outcomes cannot remain untouched evidence for a revised model. Table 4 records the principal freezes and consumption states. The manuscript tables and plotted values are generated from a separate verified-results snapshot derived from these records. Older unreproducible simulation claims are not carried forward.

[[TABLE:3]]
[[TABLE:4]]

## 3. Results

### 3.1. Evidence sufficiency and equal-gate comparison

The replay contained {{evidence_n}} cases across 52 series and two sites. There were {{evidence_sufficient}} contract-sufficient cases and {{evidence_insufficient}} insufficient cases. Coverage was {{evidence_coverage}}%, with a series-block interval of {{evidence_ci}}%. HMAOS and the equally gated capped rule issued exactly the same advice and abstentions. Both had zero unsupported issuance, unwarranted abstentions and cap violations under the declared contract. Ungated pathways issued on all dates, including {{evidence_insufficient}} dates that failed the contract. These numbers quantify contract adherence, not the correctness of agricultural treatment.

Coverage differed across crop-years, ranging from about 7–8% in Texas sunflower series to about 20% in the Colorado series. Tables 5 and 6 and Figures 7 and 8 retain all groups. HMAOS differed from the ungated capped rule on 3,304 actions; it did not differ from the same-gate rule. The six fault operators produced 8,718 invalid cases, all rejected by both gated pathways. Their common construction prevents interpreting rejection as independent validation. Changing caps did not change coverage, whereas added one- or three-day arrival delays eliminated sufficient cases under the one-day freshness requirement. Retrieval on/off caused zero action or abstention differences in the source-schema experiment.

[[TABLE:5]]
[[TABLE:6]]
[[FIG:7]]
[[FIG:8]]

### 3.2. Belgian selective prediction

The nominal test had 1,697 evaluation dates and 891 measured target dates. Common predictor eligibility produced 877 matched prediction targets. Ridge MAE was {{belgium_ridge_mae}} m³ m⁻³, compared with {{belgium_persistence_mae}} for persistence and {{belgium_trend_mae}} for trend. Thus the learned predictor did not improve the nominal sensor-prediction task over persistence.

The combined gate issued {{belgium_issued}} recommendations, {{belgium_scored}} of which could be scored. All-date coverage was {{belgium_coverage}}% and conditional error risk was {{belgium_risk}}%. The one-day age gate had 52.15% coverage and 8.02% risk, while the ungated eligible predictor had 63.41% coverage and 8.44% risk. The combined gate's lower observed risk accompanied lower coverage. The paired municipality risk interval against the one-day gate crossed zero. The combined interval covered only {{belgium_interval}}% of matched targets despite its nominal 90% level.

With three additional soil-delay days, combined coverage fell to 24.04% and risk rose to 11.48%. Neither the uncertainty-only nor calibrated-age gate qualified for issuance, so their risk is undefined. HMAOS exactly matched the simple controller receiving the same predictor and combined gate. Table 7 and Figure 9 show the frozen operating points, including the policies that abstained everywhere. All calculated recommendations were hypothetical; no change in delivered irrigation or crop outcome was measured.

[[TABLE:7]]
[[FIG:9]]

### 3.3. Cook Farm reliability and the quality denominator

Across {{cook_dates}} evaluation dates, the conservative quality convention retained only {{cook_targets}} measurable targets, or 0.96%. The nominal age-conditioned online gate issued {{cook_issued}} recommendations, giving {{cook_coverage}}% all-date coverage; {{cook_scored}} recommendations could be scored, with zero observed errors above the tolerance. The one-day age gate issued 172 recommendations with 66 scoreable targets and 3.03% risk. The eligible ungated policy issued 1,981 recommendations with 118 scoreable targets and 5.93% risk. These small, selected denominators prevent a reliable claim of transferable risk superiority.

The advisory sensitivity retained 15,150 target dates. Its age-conditioned gate had 77.10% all-date coverage and 0.19% conditional risk. This large difference from the conservative analysis is a consequence of target and input quality conventions, not evidence that the primary experiment improved after revision. Both are reported in Table 8 and Figure 10. The trace audit detected zero future-label leakage, and HMAOS again matched the simple policy given the same gate. Zero leakage tests temporal implementation; it does not establish validity of the source calibration or assumed arrivals.

[[TABLE:8]]
[[FIG:10]]

### 3.4. Water-model performance and transfer failure

In the Colorado nominal tests, the selected single-reservoir model had MAE {{colorado_2009_mae}} mm on 168 targets in 2009 and {{colorado_2010_mae}} mm on 126 targets in 2010. It outperformed persistence, but its comparison with the dual-coefficient model did not meet the declared 10% criterion in either year. The paired intervals against the dual comparator included zero. The prespecified requirement against every comparator failed in both years; a favourable comparison with persistence cannot replace that requirement.

Open-loop sensitivity further limited interpretation. In 2010, selected-model MAE was 27.22 mm, compared with 21.56 mm for persistence. Strict numeric management left six nominal targets in 2009 and none in 2010. Consequently, much of the nominal reconstruction depends on the unconfirmed blank-event convention. Table 9 reports every nominal method, Table 10 gives paired comparisons, and Figure 11 retains both farms and years. Appendix Figure S3 shows the state-update sensitivity.

At Bushland, the unchanged legacy model had MAE {{texas_2016_mae}} mm in 2016 and {{texas_2018_mae}} mm in 2018, compared with {{texas_2016_persistence}} and {{texas_2018_persistence}} mm for persistence. It was worse in both years. Measurement-depth mismatch, assumed profile properties and different irrigation configurations are plausible concerns, but the experiment does not isolate which caused the error. The subsequent 160-cm layered revision cannot be claimed to resolve this failure: its reserved-year tests yielded no eligible accuracy estimates.

[[TABLE:9]]
[[TABLE:10]]
[[FIG:11]]

### 3.5. External retrieval improvement

The external benchmark retained 98 questions after the two source-ID exclusions. The original substring method recovered the author-reference document at rank one for 26 questions; BM25 did so for 44. Hit@1 increased from {{retrieval_old_hit1}}% to {{retrieval_new_hit1}}%, a difference of {{retrieval_delta_hit1}} percentage points. The paired 95% reference-document-cluster interval was {{retrieval_ci_hit1}} percentage points. Hit@3, Hit@5 and truncated reciprocal rank also increased, with positive lower interval bounds under the declared cluster resampling.

Table 11 and Figure 12 present all four measures and their paired intervals. Information questions showed larger descriptive differences than advice questions; Appendix Table A2 and Figure S1 retain both groups. At Hit@5, BM25 recovered the reference document for 61.22% of questions, leaving a substantial unresolved fraction. A non-hit does not establish misinformation: an alternative relevant source may be unlabelled, while a hit does not establish that the retrieved passage is the correct evidential snippet. Appendix Figure S2 shows paired question outcomes without assigning such interpretations.

This is a component result against a weak but faithfully preserved project baseline. BM25 is an established method, and the benchmark was not constructed by HMAOS. The result supports adopting and further evaluating a stronger retriever. It provides no measured GenAI, irrigation, yield or profit effect. The retrieval labels are now consumed; further tuning against these labels requires new independent evaluation data.

[[TABLE:11]]
[[FIG:12]]

### 3.6. Eligibility limits and auxiliary diagnostics

The profile-matched 2013 test produced zero eligible predictions under its frozen forcing contract. The 1994 preflight found no usable soil clocks before inspecting numerical soil-water targets. Sustainable Corn CAP metadata supplied 30 site identifiers, none with a complete primary 160-cm hydraulic profile. Nine sites had at least one supported 0–60-cm plot-year hydraulic profile. This result identifies a possible shallower study, not a successful replacement-site validation. Table 12 and Appendix Figure S4 report eligibility rather than invented accuracy scores.

The auxiliary processing-tomato evaluation covers seven control points on one farm; its adaptive prediction component did not establish the primary advantage over persistence. A separate hypothetical allocation diagnostic changed allocations in 207 of 252 scenarios and improved its declared minimax objective in 207, with no cap violations. This tests a chosen mathematical objective rather than measured crop response. Appendix Figure S5 retains the scenario-level distribution.

A conditional crop-response diagnostic used 24 plots in the Colorado 2011 experiment. Plot yield MAE was 1,904.84 kg ha⁻¹, compared with 3,476.32 for a development-mean baseline, but water-state MAE was 35.38 mm versus 21.71 for persistence. Treatment-level errors were markedly unequal (Appendix Table A3 and Figure S6). No HMAOS action was applied, and improvement over a weak yield baseline cannot validate counterfactual intervention planning.

[[TABLE:12]]

## 4. Discussion

### 4.1. What the study adds

The study supplies an auditable evaluation case that connects source contracts, conditional sensor accuracy, physical-state reconstruction and document retrieval without treating one as validation of another. The matched-gate comparison is central. Giving HMAOS an evidence gate while giving its comparator no gate would attribute contract enforcement to the architecture. Once the gate and predictor are shared, the observed decisions are identical. This equivalence limits the contribution that can be assigned to the six-layer hierarchy.

The case also makes unsuccessful development visible. A regression predictor fails to beat nominal persistence; a selective gate trades coverage for lower observed risk; a conservative quality interpretation makes online calibration mostly unavailable; a water model fails a strong same-site criterion and transfers poorly; a profile revision cannot be scored under its reserved-data contract. Reporting these outcomes alongside a favourable retrieval result provides a more faithful account than aggregating unrelated improvements.

This contribution is methodological and empirical. It does not establish first use of digital twins, hierarchical agents, uncertainty gating, lexical retrieval or constrained allocation in agriculture. The related studies cited in the Introduction provide context for these established approaches. A broader systematic novelty claim would require a documented comprehensive literature search and comparisons with more competitive implementations. The present experiments support the specific comparisons they actually run.

### 4.2. Evidence availability is not agricultural validity

Contract-sufficient records satisfy a software specification. The freshness threshold, deficit threshold, accepted units and profile constraints are choices that can be reviewed and tested. They do not determine whether an irrigation amount is agronomically beneficial. Similarly, rejecting deliberately malformed records is a useful software property but shares its definition of correctness with the fault generator.

Selective prediction moves closer to independent assessment because measured target errors are not defined by the gate. Its interpretation still depends on sensor calibration, target support and missingness. A 15-cm daily sensor mean cannot silently become a validated root-zone water store. Advice on dates without targets remains unscoreable, and lower conditional error among selected dates does not establish lower risk over the entire agricultural season. The Cook Farm quality sensitivity shows how strongly conclusions can depend on an apparently routine processing decision.

### 4.3. Why physical transfer remains unresolved

The water-model evidence supports conditional reconstruction in some settings, with a clear failure to meet the stronger comparator criterion. Current-day observed forcing and historical management are useful for diagnosing state dynamics, but they exceed the information available to an operational morning planner. State corrections can reduce error even when the underlying open-loop dynamics are inadequate. This is why the no-update test and the event-log sensitivity remain material.

Profile geometry is also part of the model. Integrating eight depth observations over 160 cm is a declared approximation; it is not interchangeable with an earlier 105-cm deficit operator. Published hydraulic estimates provide independent documentation, but inverse-refined historical parameters are not new measurements of each tube. The layered model's conservation checks establish numerical accounting, while missing forcing and clocks prevent its reserved tests from establishing physical accuracy. A revised shallow-profile study could use compatible source support, but its protocol and target would need to be defined before examining new outcomes.

### 4.4. Retrieval value and the missing decision link

The retrieval improvement is the clearest favourable component result. It remains bounded by the benchmark: one author-reference identifier, chunk-position ranking, a limited question sample and lexical baselines. Stronger comparators should include deduplicated document ranking and, when resources permit, dense and hybrid retrieval with explicit condition filtering. Any such comparison should reserve new labels before tuning. Answer faithfulness, source applicability and action validity need separate annotations and outcome measures.

An irrigation ablation cannot isolate retrieval when citations are appended only after approval. A future decision-affecting retrieval policy would need to make retrieved evidence an explicit input before recommendation selection, with auditable rules for acceptance and disagreement. A factorial experiment could then hold the planner fixed while switching retrieval on/off, and hold retrieval fixed while switching the planner. Until such a policy is implemented and independently tested, the paper's retrieval result should remain a document-recovery result.

### 4.5. Practical and statistical limitations

The experiments use archival observed data, assumed delivery times and controlled delays. They are reproducible offline tests rather than real-time field deployment. Group counts are small for farm-level generalisation, and spatially correlated probes do not provide independent farm replication. Several archives are retrospectively calibrated. The retrieved reference document may not contain the appropriate snippet or apply to the farm condition. The internal freezes strengthen traceability but do not replace independent preregistration, independent expert labels or new measured hydraulic inputs.

The work has no controlled intervention trial. Neither a harvest equation nor a prediction improvement identifies the effect of an HMAOS-selected action. Claims about delivered water, yield, water-use efficiency, profit, labour savings or certified organic outcomes would require a suitable response model validated for policy evaluation, or preferably a controlled physical intervention with measured treatment delivery and outcomes. The current research package cannot provide these measurements.

### 4.6. Research priorities

A focused next study should choose one primary target and compatible source support. For water-state prediction, it needs independently supported soil parameters, complete forcing/event conventions and usable measurement clocks at a new site before labels are examined. For evidence-aware advice, it needs independent case judgements or measured error criteria, competitive simple gates and coverage-aware comparisons. For retrieval, it needs independent relevance/applicability annotations, stronger retrievers and a prespecified decision interface. These are prospective study requirements, not additional results of this manuscript.

## 5. Conclusions

HMAOS was evaluated as a research information-processing system through separate evidence, prediction, water-model and retrieval components. Matched comparisons found no decision advantage over simple pathways receiving the same gate and predictor. Prediction, quality-denominator and physical-transfer failures limited the scope of reliable agricultural advice. Standard BM25 improved author-reference-document recovery over the initial substring retriever on an external benchmark, with positive paired cluster intervals for the declared measures. This result supports a retrieval-component improvement and further independent evaluation. The evidence does not establish improved farm outcomes or autonomous farming readiness. The reproducible protocols and retained failures provide a case study for evaluating agricultural decision systems with claims matched to their evidence.

## Data and code availability

The source archives are identified by their persistent identifiers in Table 1 and the reference list. The accompanying reproducibility bundle contains protocol documents, evaluated code/configurations, report snapshots, source pins, selected individual outputs and the manuscript figure/table builder. Large raw archives remain at their source repositories and are subject to their stated licences. The external question corpus is pinned to the AgriAdviceQA commit reported in Section 2.9. A public archival identifier for the HMAOS bundle has not yet been assigned; deposit and accessibility verification are required before submission. The supplied package records the local research version and checksums without claiming that it has already been publicly released.

## Appendix A. Additional results and source-support detail

### A.1. Hydraulic properties and reference support

Table A1 records the literature-horizon values projected into the layered model. These values are supporting estimates, not observed outcomes. Profile depth and point-to-cell reconstruction assumptions remain part of the measurement operator.

[[TABLE:A1]]

### A.2. Retrieval subgroups and paired outcomes

Table A2 separates advice and information questions, with 49 questions per group. These subgroup values are descriptive; no subgroup tuning or independent subgroup superiority claim is made. Figures S1 and S2 report both groups and the paired Hit@1/Hit@5 outcomes.

[[TABLE:A2]]
[[FIG:S1]]
[[FIG:S2]]

### A.3. Water-state updates and replacement support

Figure S3 reports the selected water model and persistence under nominal and open-loop conditions. Figure S4 reports available hydraulic support for the replacement-site metadata audit. A supported shallow profile is not labelled an eligible 160-cm validation site.

[[FIG:S3]]
[[FIG:S4]]

### A.4. Auxiliary allocation and conditional crop diagnostics

Figure S5 reports the hypothetical allocation objective under shared resource caps. Table A3 and Figure S6 show conditional crop-model errors by treatment and water-state error. None of these diagnostics measures an HMAOS intervention. The supplementary evidence is retained to prevent favourable yield-baseline performance from obscuring failed water-state prediction.

[[FIG:S5]]
[[TABLE:A3]]
[[FIG:S6]]

## References

[[REFERENCES]]
