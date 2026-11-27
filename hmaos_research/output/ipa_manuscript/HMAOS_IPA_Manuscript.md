# HMAOS: Auditable evidence handling and component evaluation for agricultural decision support

## Abstract

Agricultural decision support combines heterogeneous observations, predictive models and recommendation rules, yet evidence for one component can be mistaken for validation of the complete system. This study evaluates the Hierarchical Multi-Agent Agricultural Operating System (HMAOS) through separate input-contract, sensor-prediction, soil-water and citation-retrieval experiments. Public agricultural archives supply measured inputs and targets; no HMAOS recommendation was delivered to a farm. A dated evidence replay contained 7,360 cases, of which 1,453 satisfied the declared input contract. HMAOS issued advice on 19.74% of cases and exactly matched a simple rule supplied with the same gate. In Belgian sensor tests, a combined gate achieved 42.66% all-date coverage and 6.47% conditional error risk at a tolerance of 0.03 m³ m⁻³, while the underlying ridge predictor had higher mean absolute error than persistence. Conservative quality filtering at Cook Agronomy Farm left 173 targets across 17,976 evaluation dates; the online age-conditioned gate issued 31 recommendations with only 29 scoreable targets. A frozen soil-water model failed its declared comparator criterion in both Colorado years and performed worse than persistence after transfer to Texas. On an external agricultural question benchmark, BM25 increased author-reference-document Hit@1 from 26.53% to 44.90%, with a paired document-cluster interval of 4.50–33.67 percentage points for the difference. The result supports a retrieval-component improvement, while matched controls and transfer failures prevent claims of superior irrigation, yield or profit. The study provides an auditable evaluation case for distinguishing evidence availability, predictive validity and intervention outcomes.

Keywords: agricultural decision support; evidence sufficiency; selective prediction; soil-water modelling; information retrieval; reproducibility

## 1. Introduction

Agricultural decision systems must connect information produced at different places, depths and times. A soil sensor reading, a weather record and an extension document each provide a different kind of evidence. Combining these records in a software architecture does not establish that its recommendations improve farming outcomes. An assessment therefore needs to distinguish whether an input is admissible, whether a predicted state is accurate, whether a recommendation follows a resource constraint, and whether applying that recommendation changes an agricultural outcome.

A review of agricultural decision support describes varied uses of artificial intelligence across farming decisions [1]. Work on semantic web technology in agriculture examines the representation and integration of agricultural information [2]. These studies motivate explicit information interfaces, but they do not validate the interfaces or recommendations in HMAOS. The present study concerns the evidence needed to make those interfaces testable.

Digital-twin research provides another relevant context. Verdouw et al. describe digital twins in smart farming through a framework and agricultural use cases [3]. A later review discusses the orchestration and application of agricultural twins [4]. In HMAOS, the term digital twin refers to a research simulation and state-estimation pathway connected to historical data. There is no continuously monitored physical farm receiving its actions. This distinction matters because an internally consistent state update can still be inaccurate at a new site.

Existing irrigation research also places limits on the claims that an architecture alone can support. Conde et al. investigate an adaptive and predictive irrigation decision support system with people in the control loop [5]. Svensen et al. study chance-constrained stochastic model predictive control for greenhouse production under parametric uncertainty [6]. HMAOS does not introduce these control concepts or implement a validated greenhouse production model. Its resource coordinator is assessed as a software mechanism, and its irrigation requests remain illustrative recommendations.

Selective prediction allows a system to decline a prediction when it cannot meet an acceptance criterion; SelectiveNet is an established formulation of this approach [7]. Agricultural use adds practical complications: naturally absent targets, sensor calibration error, arrival delays and changes in measurement support. A low observed error rate among a few issued predictions can coexist with advice being unavailable on nearly every evaluation date. For this reason, this study reports coverage and conditional error risk together.

Retrieval introduces a separate question. A condition-aware agricultural retrieval system has been studied using crop, stage and environmental metadata [8]. AgriAdviceQA provides agricultural questions and an associated document corpus within research on trust indicators for retrieval-augmented advice [9]. These precedents establish that retrieval and context handling are existing areas of research. The HMAOS retrieval experiment assesses whether a conventional lexical method improves recovery of benchmark author-reference documents over the project's initial substring search. It does not assess generated answers or agricultural intervention quality.

The study asks three questions. RQ1: does HMAOS change evidence-supported issuance or resource compliance when a simple comparator receives the same evidence gate? RQ2: do dated predictive components remain useful under held-out years, locations, measurement conventions and source-quality restrictions? RQ3: does a separately frozen retrieval component improve recovery of author-reference documents on an external question set? The contribution is an integrated, reproducible case study of these questions, with equivalence, infeasibility and failed transfer retained in the research record. A claim of a new control law, a validated benefit from agent hierarchy, or measured farm improvement is outside the evidence collected here.

## 2. Materials and methods

### 2.1. Study design and experimental units

The study uses separate experiments rather than a pooled agricultural performance score. Contract replay assesses whether information satisfies declared software requirements. Selective prediction assesses errors against measured sensor-derived targets. Water-model tests assess conditional reconstruction of soil-water states. Citation retrieval assesses recovery of an author-linked document identifier. These outcomes have different denominators and cannot be combined into a single percentage improvement.

Table 1 lists the principal source archives and their measurement support. The Colorado maize archives contain water-productivity experiments from 2008–2011 and 2012–2013 [10][11]. The Colorado sunflower archive supplies further water-use records [12]. Bushland soil-water and sunflower water-balance archives supply the Texas inputs used in contract replay [13][14]. These are historical experimental records, not measurements of HMAOS interventions.

Belgian sensor evaluation uses the public Flanders archive [15]. Its associated measurement-error study examines calibration and sparse sensor measurements [16]. Cook Agronomy Farm is described in a published field-scale sensor-network study and its public data archive [17][18]. Multiple probes, dates or monitoring locations within these archives do not establish independent farms. A separate processing-tomato archive supplies an additional sensor diagnostic [19].

**Table 1. Public source archives and measurement support**

| Archive / identifier | Records used | Support and unit | Evaluation role |
| --- | --- | --- | --- |
| Colorado maize / 10.15482/USDA.ADC/1254006; 1439968 | 2009–2013 selected experiments | Treatment/plot; deficit mm, yield kg ha⁻¹ | Contract, conditional water/crop tests |
| Colorado sunflower / 10.15482/USDA.ADC/28586066.v2 | 2014–2016 | Treatment-series water balance; mm | Contract replay |
| Bushland / 10.15482/USDA.ADC/1526332; 1528081 | Sunflower 2009/2011; maize 2016/2018 | Lysimeter/tube; depth profiles, mm | Contract and failed legacy transfer |
| Flanders / 10.48804/FQAAAM | 2021–2023 | 15-cm daily VWC; m³ m⁻³ | Development, calibration and held-out prediction |
| Cook Farm / 10.15482/USDA.ADC/1349683 | 2014/2015; April–October | 30-cm channel; one farm, 42 locations | External online reliability |
| Processing tomato / 10.5281/zenodo.17598316 | 2023 | 20-cm sensors; seven points, one farm | Auxiliary predictive/allocation diagnostics |
| Corn CAP / 10.15482/USDA.ADC/1411953 | 2011–2015 source metadata | Plot-year soil hydraulics and support | Replacement eligibility; numeric targets unread |
| AgriAdviceQA / 10.3233/FAIA260518 | 100 questions; 98 eligible | Author-reference ID; chunk positions | External retrieval benchmark |

DOI suffixes in abbreviated cells share their printed DOI prefix. Public records do not constitute HMAOS intervention data.

![Figure 1](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_1.png)

**Figure 1.** Six-layer HMAOS research roster. Six operational flags and twelve unavailable roles are shown; configuration does not establish independent agent validation.

### 2.2. Architecture and scope of implementation

HMAOS retains a six-layer roster containing 18 named roles: sensing, field operation, core planning, supply, market and meta-level policy/audit. Six roles are configured as operational in the research roster: SoilSensor, WeatherSensor, CropMonitor, IrrigationScheduler, PolicyAgent and AuditAgent. The other roles require inputs or models that are unavailable for the evaluated pathway. Table 2 identifies each role and status. An operational configuration flag is not evidence that a role was independently validated or ran as an autonomous agent in every experiment.

The evaluated pathway accepts typed dated records, checks admissibility, obtains a prediction or a transparent request, applies a resource coordinator and writes a decision record. Each component can be run independently. Retrieval is evaluated as a separate service. In the existing engine, retrieval supplies citations after action approval and cannot change the approved irrigation action. The optional BM25 service has not been substituted for the default engine or integrated into a validated decision policy.

The coordinator checks finite, nonnegative requests and budgets, rejects duplicate spatial identifiers and applies proportional scaling when aggregate requests exceed the shared budget. For water requests rᵢ and budget B, the approved quantity is uᵢ = rᵢ min(1, B/Σrⱼ), with a zero-request convention. This establishes cap compliance by construction. It does not establish an optimal irrigation distribution or represent delivered volume without a validated area mapping. An amendment-name allowlist is a project rule; it does not establish organic certification.

**Table 2. Six-layer role roster and research status**

| Layer | Role | Configured status | Required evidence |
| --- | --- | --- | --- |
| sensing | SoilSensor | Operational flag | soil |
| sensing | WeatherSensor | Operational flag | weather |
| sensing | CropMonitor | Operational flag | crop |
| sensing | YieldPredictor | Unavailable | trained_yield_model |
| sensing | DeficiencyDetector | Unavailable | soil, local_thresholds |
| sensing | AnomalyDetector | Unavailable | sensor_time_series |
| field | IrrigationScheduler | Operational flag | soil, weather, irrigation_budget |
| field | NutrientAmender | Unavailable | soil, certified_inventory, local_calibration |
| core | CropRecommender | Unavailable | soil, local_crop_catalogue |
| core | HarvestPlanner | Unavailable | crop, maturity_observation |
| core | RotationOptimiser | Unavailable | crop_history, local_rotation_constraints |
| supply | InventoryAgent | Unavailable | inventory |
| supply | ColdChainAgent | Unavailable | storage_temperature, produce_batches |
| supply | LogisticsAgent | Unavailable | routes, orders |
| supply | QualityAgent | Unavailable | certification_records |
| market | DemandTranslator | Unavailable | orders |
| meta | PolicyAgent | Operational flag | policy_objectives, constraints |
| meta | AuditAgent | Operational flag | action_log, organic_allowlist |

Six configured roles; flags do not establish independent execution or validation. Required inputs are implementation contracts.

![Figure 2](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_2.png)

**Figure 2.** Evaluated information pathway and evidence boundaries. Retrieval supplies citations separately; recommendations are not delivered to a farm.

### 2.3. Time-aware evidence contracts

Each usable observation records a source identifier, variable, value, unit, spatial/profile support, observation time and arrival time. A decision at time t can use only a record observed before t and arrived no later than t. Arrival must follow observation. Contract replay additionally requires a unique record, a finite nonnegative value, correct source and units, compatible profile support and observation age no greater than one day. Soil deficit, previous-day rain and previous-day water demand are required. The demand variable is source-dependent: Colorado uses a reference-demand record, whereas the Texas replay includes previous measured lysimeter evapotranspiration. That Texas quantity is historical information, not an available forecast of future crop demand.

Historical ingestion logs are unavailable, so next-day arrival is an explicit assumption. Additional one- and three-day soil delays are controlled scenarios. They are not claimed to be measured communication failures. Naturally missing observations are retained. The observation, assumed arrival, issuance and later scoring events are separated in the trace, as illustrated in Figure 3. Missing targets remain missing; their absence cannot be interpreted as a correct prediction.

![Figure 3](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_3.png)

**Figure 3.** Time contract used for offline evidence and prediction tests. Historical delivery is assumed; added delays are controlled scenarios rather than observed delivery failures.

**Algorithm 1. Dated evidence gate and matched issuance**

```text
Input: decision time t, source contract K, dated records X, budget B.
1. Resolve the unique required record for each variable in K.
2. Check source ID, unit, finite value, range and profile support.
3. Require observed < t; observed < arrived ≤ t; age ≤ K.max_age.
4. If any check fails, log the reason and return ABSTAIN.
5. Compute request r = min(B, max(0, deficit − 40 − prior_rain)).
6. Run the shared coordinator; save source IDs, cutoff, request and approval.
7. Run the same rule and gate on the simple pathway; compare complete outputs.
Output: issued recommendation (including zero) or explicit abstention.
```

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

**Algorithm 2. Frozen selective prediction and calibration**

```text
Input: development D, calibration C, reserved tests T; tolerance τ=0.03.
1. Apply source QC and dated eligibility; retain naturally missing targets.
2. Fit development-only scaling and fixed ridge increment predictor (penalty 10).
3. Use early/late development splits to construct error-model residuals.
4. Fit fixed error-scale models; calibrate finite-sample 90% radii on C.
5. Screen 21 score cutoffs: risk ≤0.10 per calibration municipality,
   ≥20 scored issued cases per group, and half-width ≤τ.
6. Select the greatest permitted coverage; if none qualifies, always abstain.
7. Freeze parameters and thresholds before opening T; predict using past arrivals.
8. Score coverage on all dates and risk only on issued measured targets.
Output: immutable prediction, gate, controller and exclusion records.
```

### 2.6. External online reliability at Cook Agronomy Farm

After inspecting the Belgian results, those data become development evidence for revisions. The Cook Farm experiment uses a common persistence predictor and a fixed prequential calibration rule rather than transferring the Belgian regression coefficients. The source covers a single research farm, 42 monitoring locations and the 30-cm channel in April–October 2014 and 2015. Quality parsing is specified before examining prediction errors.

The primary rule conservatively excludes missing/range-invalid values, freezing conditions and source quality flags. A separately labelled advisory sensitivity retains flatness, spike and break warnings while excluding invalid and freezing observations. A flatness warning does not by itself prove a sensor failed. The sensitivity therefore exposes the consequence of a quality convention; it cannot replace the primary analysis after seeing favourable errors.

Online gates require at least 20 arrived forecast errors and use the latest 30. The error-only gate takes an empirical 90% absolute-error quantile. The age-conditioned gate normalises past errors by the square root of their recorded observation age and multiplies the quantile by the square root of current age. An age-binned comparator uses the same fixed age bins as above. Forecasts are saved even on abstaining dates so later calibration is not restricted to previously issued advice. No current or future target enters the current window. This is online adaptation on arrived external outcomes, rather than a model whose parameters remain fixed throughout testing.

Empirical quantile adaptation is related to the broader literature on inference under distribution shift, including adaptive conformal inference [20]. The age-normalisation rule used here is a heuristic with no proven coverage or farm-safety guarantee. All gates use the same 0.03 tolerance, maximum soil age of 30 days, illustrative controller and resource limits. Zero observed errors among a small number of scoreable recommendations is reported with that denominator.

**Algorithm 3. Prequential error and observation-age gate**

```text
Input: fixed persistence predictor, W=30 error window, warm-up=20, τ=0.03.
For each series and decision date t, in chronological order:
1. Insert only forecast errors whose target records have arrived by t.
2. Select the last arrived soil observation strictly dated before t.
3. If absent or older than 30 days, save exclusion and abstain.
4. Save the persistence forecast and its age a even if advice is withheld.
5. If fewer than 20 arrived errors exist, abstain (cold start).
6. Compute q = finite-sample 90% quantile of |past_error| / sqrt(past_age).
7. Set radius = q * sqrt(a); issue only when radius ≤τ.
8. Apply the common illustrative request and shared resource caps.
9. On later target arrival, score the saved forecast; never rewrite it.
Output: dated advice, empirical interval and future-leakage audit.
```

### 2.7. Soil-water model selection, conditional tests and transfer

The first repaired model uses a simplified water balance informed by established crop evapotranspiration and depletion concepts in FAO-56 [21]. It is not a complete FAO-56 implementation, AquaCrop or a new physical model. Development uses Colorado 2011–2013 records; earlier 2009 and 2010 experiments are reserved for scoring. Earlier-year testing is not prospective temporal validation.

For deficit D, capacity C, rain fraction f, irrigation efficiency η and supply S = fP + ηI, a bounded stress factor modifies potential demand. Actual evapotranspiration cannot exceed available water. Drainage is max(0, S − D − ET), and Dₜ₊₁ = Dₜ − S + ET + drainage. A depletion parameter p is clipped to 0.1–0.8 after adjustment for potential demand. The selected single-reservoir parameters are C = 150 mm, demand multiplier 0.8, f = 1 and η = 1. Default, dual-coefficient, fitted linear and persistence comparators receive the same available information.

Observed current-day weather drives conditional end-of-day reconstruction. These results are not morning forecasts based only on available weather predictions. State updates assume next-day arrival; delayed corrections replay the state without rewriting previously saved forecasts. Three-day delay and open-loop conditions expose sensitivity to observation updates. The nominal treatment of blank management cells assumes no logged event, but the source does not establish that every blank equals a measured zero. A strict numeric-management sensitivity is therefore reported.

The declared decision criterion requires at least 10% lower nominal MAE than every comparator and a positive lower paired calendar-block interval in both reserved years. It is an internal research threshold, not a journal acceptance requirement. The unchanged frozen model is then transferred to Bushland 2016 and 2018 maize data. The legacy transfer uses a 105-cm measurement operator and an imposed reference profile. Four lysimeters and multiple tubes at this location are subsamples of one external farm. Failed transfer is retained.

### 2.8. Profile-depth revision and reserved-data eligibility

After the failed Texas test, 2016 and 2018 outcomes are consumed development data. A revised model represents eight 20-cm cells over 0–160 cm, centred at the observed depths 10, 30, …, 150 cm. Point measurements are treated as cell means, so reconstructed storage is W = 200 Σθᵢ mm. Complete valid depth profiles are required; missing depths are not interpolated. Figure 5 and Appendix Table A1 distinguish measurement centres, cell support and published horizons.

Hydraulic estimates are taken from Table 2 of Anapalli et al. [22]. That study's profile combines nearby measurements, pedotransfer and inverse refinement; it does not provide independently measured hydraulic parameters for every later neutron tube. Rounded printed horizons are interpreted as contiguous boundaries at 0, 15, 41, 74, 112 and 189 cm. Thickness-weighted overlap supplies cell field capacity, wilting point and saturation. Integrated 160-cm values are 414.270, 275.400 and 646.380 mm, respectively. Saturation and field capacity must not be treated as measured targets at each current tube.

Rain enters the top cell; East subsurface drip enters the second cell, and West sprinkler irrigation enters the top. Above-saturation excess cascades downward. Water above field capacity is released at rate 1 − exp(−kΔt), constrained by receiving-cell space. Soil evaporation is limited by top-cell water above wilting point; transpiration is allocated by assumed rooting depth and stress. Root depth increases from 0.2 m by 0.02 m/day to at most 1.4 m. No lateral or upward flow, runoff, interception or hypoxia is modelled. Outflow at 1.6 m is a model boundary flux, not observed deep lysimeter drainage.

A development grid has four demand multipliers, four drainage rates and two root-weight profiles, giving 32 candidates. Selection uses equally weighted year-by-lysimeter storage MAE. The selected demand multiplier is 0.8, drainage rate 0.1 day⁻¹ and uniform root weights. Selection performance is development performance. Reserved 2013 evaluation fails the complete-forcing requirement because pressure is absent from the required weather input. A further 1994 reservation fails usable soil-clock requirements before numerical soil targets are examined. Neither run supplies a valid accuracy result.

Replacement-site screening uses the Sustainable Corn CAP archive and its source dictionary [23]. Measured field capacity at 33 kPa, wilting point at 1500 kPa and bulk density are grouped by site, plot and year. Saturation would be estimated from bulk density and an assumed particle density of 2.65 g cm⁻³; it is not a measured source variable. A 160-cm target requires compatible independent profile parameters and complete forcing/timing conventions. Numeric candidate sensor, evapotranspiration and harvest outcomes remain uninspected during this metadata screen. A shallower model would require a newly specified target and protocol, not an unnoticed substitution for the 160-cm test.

![Figure 4](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_4.png)

**Figure 4.** Evaluation and revision sequence. Repository freezes are internal traceability records; a revised model requires new reserved evidence.

![Figure 5](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_5.png)

**Figure 5.** Profile-depth measurement operator. Horizon properties are thickness-weighted into 20-cm cells; point-to-cell reconstruction and hydraulic estimates remain assumptions.

**Algorithm 4. Profile-matched water reconstruction and scoring eligibility**

```text
Input: complete eight-depth anchor, layer estimates, quarter-hour forcings.
1. Map depth-centre VWC to eight 200-mm cells; W_i=200*θ_i.
2. Project horizon FC/WP/saturation by thickness-weighted overlap.
3. Require valid source clocks and every forcing interval from anchor to issue.
4. If a required field/interval is missing, exclude all methods with the reason.
5. Add surface rain and depth-specific irrigation; cascade saturation overflow.
6. Move first-order gravitational release above FC into available lower space.
7. Remove bounded surface evaporation and stress-limited root-weighted uptake.
8. Log bottom outflow and verify each interval mass balance.
9. Save absolute storage prediction before accessing the target profile.
10. Score matched target support; retain delay/no-update and input failures.
Output: conserved simulated trajectory or explicit eligibility failure.
```

### 2.9. External retrieval experiment

The corpus and benchmark are pinned to AgriAdviceQA repository commit f1b9c91f21507918daa7949d0b15f14cbd41b30a. Its source study provides the benchmark context [9]. The implementation retains 3,385 documents and constructs 32,565 chunks of 250 words with 20-word overlap. The benchmark contains 100 questions. Two questions are excluded because their author-reference document identifiers are absent from the corpus; they are not relabelled to a convenient document. There are 98 eligible questions associated with 72 distinct reference-document groups, split equally between advice and information questions.

The initial HMAOS method lowercases text, extracts unique alphanumeric query terms longer than two characters and scores the presence of each term as a substring. A cached implementation preserves this scoring and lexical tie-breaking. The comparator uses conventional BM25, an established probabilistic relevance method [24]. Parameters are fixed at k₁ = 1.2 and b = 0.75. Unique alphanumeric query terms of all lengths are retained. Both methods index the same title and chunk text, rank only positive scores and break ties by chunk identifier. The comparison therefore assesses two complete frozen lexical pipelines, including their different token handling, rather than isolating only the scoring formula.

For document frequency df(t), corpus size N, term frequency tf(t,d), chunk length |d| and mean length L, the BM25 term contribution is log(1 + (N − df(t) + 0.5)/(df(t) + 0.5)) × tf(t,d)(k₁ + 1)/(tf(t,d) + k₁(1 − b + b|d|/L)). This is a standard comparator, not a new HMAOS retrieval algorithm. Model parameters are not tuned against question labels.

Only question text is available to ranking. Benchmark answers, contexts, titles and author-reference identifiers are masked until predictions are written and their code/source hashes are frozen. Ranking units are chunks. A hit occurs if any of the first k chunks has the benchmark's parent reference-document identifier. Repeated chunks from one document occupy repeated rank positions; results are not deduplicated document rankings. Hit@1, Hit@3, Hit@5 and reciprocal rank truncated at five are computed. The labels identify one author-reference document per question and are not exhaustive judgements of every relevant document. Figure 6 shows this separation.

![Figure 6](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_6.png)

**Figure 6.** External retrieval protocol. Reference IDs are unmasked only after predictions are frozen; parent-ID matches do not establish answer or action quality.

**Algorithm 5. Masked external retrieval and paired document-cluster audit**

```text
Input: pinned documents and question text; BM25 k1=1.2, b=0.75.
1. Create 250-word chunks with 20-word overlap and parent document IDs.
2. Hide benchmark answers, contexts and author-reference labels from ranking.
3. Rank shared title+chunk text with fixed substring and BM25 pipelines.
4. Save positive-score chunk rankings; lexically resolve tied chunk IDs.
5. Freeze predictions/code/source hashes, then unmask author-reference IDs.
6. Exclude only the two reference IDs absent from the pinned corpus.
7. Compute parent-ID Hit@1/3/5 and reciprocal rank truncated at 5.
8. Resample 72 reference-document groups together, paired across methods,
   2,000 draws with seed 20261003; record 95% percentile differences.
9. Recompute per-case metrics and verify the frozen hashes.
Output: scores and intervals; no answer-quality or farm-outcome label.
```

### 2.10. Statistics, reproducibility and reporting rules

Table 3 defines the measures. Advice coverage uses all evaluation dates; error risk uses issued predictions with measured targets. These denominators are reported separately. Risk is undefined if no issued prediction can be scored. A confidence interval across dates or probes does not establish a population of independent farms.

Contract coverage uses whole treatment-year or lysimeter-year series blocks. Belgian intervals use 1,000 municipality resamples with seed 20261002; four grouping units make them descriptive. Water-model comparisons use 2,000 paired seven-day calendar-block resamples, keeping treatments/tubes together, with seed 20261002. Retrieval uses 2,000 paired reference-document-cluster resamples with seed 20261003, keeping questions linked to the same document together. Retrieval intervals apply to this benchmark and clustering scheme, not to all possible agricultural questions. Metrics and operating points are frozen before scoring; descriptive sensitivities are not used to replace the primary decision criterion.

Protocols, commits, source checksums, fitted models, exclusion reasons and individual outputs form the reproducibility record. Internal Git freezes document order of execution; they are not external preregistration. Once an evaluation has been inspected, its outcomes cannot remain untouched evidence for a revised model. Table 4 records the principal freezes and consumption states. The manuscript tables and plotted values are generated from a separate verified-results snapshot derived from these records. Older unreproducible simulation claims are not carried forward.

**Table 3. Metric definitions and denominators**

| Measure | Definition | Denominator / unit | Interpretation limit |
| --- | --- | --- | --- |
| Advice coverage | Issued / all evaluation cases | All dates; fraction | Zero-water advice counts; abstention distinct |
| Contract-supported issuance | Issued and satisfies contract | Case count | Software admissibility, not agronomic correctness |
| Prediction risk | Count(|prediction−target| > 0.03) / scored issued | Issued with measured target; fraction | Undefined without scored issuance |
| MAE / RMSE | Mean absolute / root mean squared target error | Matched targets; VWC or mm | Conditional on source and measurement support |
| Empirical interval coverage | Measured target within forecast interval | Matched interval targets; fraction | No distribution-free guarantee claimed |
| Cap violations | Approved/requested quantity exceeds defined permission | Decision count | Permissions are not delivered-water savings |
| Author-document Hit@k | Reference parent ID appears in first k chunks | 98 eligible questions; fraction | Chunk ranks; one non-exhaustive source ID |
| Reciprocal rank @5 | 1/r for first reference-ID chunk r ≤ 5; else 0 | 98 eligible questions; mean | Not answer faithfulness or farm relevance |

Intervals use the dependence unit documented for each experiment.

**Table 4. Evaluation sequence and evidence consumption**

| Component | Fitting / selection | Evaluation | Current evidence status |
| --- | --- | --- | --- |
| Contract replay | Declared input rules | 52 source series / 7,360 cases | Inspected; conformance study |
| Belgian prediction | Non-Herent 2021; calibration 2022 | Non-Herent 2023; Herent 2021–2023 | Inspected; consumed for revisions |
| Cook online gates | Fixed rule; causal arrived errors | 2014/2015 external archive | Inspected; one farm, prequential adaptation |
| Single reservoir | Colorado 2011–2013 | Colorado 2009/2010 then Texas 2016/2018 | Inspected; transfer failure retained |
| 160-cm profile model | Consumed Texas 2016/2018 | 2013; 1994 preflight | No eligible accuracy; 1994 VWC uninspected |
| Replacement hydraulics | Source metadata only | Corn CAP depth/timing requirements | Numeric candidate outcomes uninspected |
| External retrieval | Fixed corpus, tokens and parameters | 98 author-linked questions | Frozen before labels; now consumed |

Internal repository freezes are traceability records, not external preregistration. Source/code SHA-256 values are included in the bundle.

## 3. Results

### 3.1. Evidence sufficiency and equal-gate comparison

The replay contained 7,360 cases across 52 series and two sites. There were 1,453 contract-sufficient cases and 5,907 insufficient cases. Coverage was 19.74%, with a series-block interval of 19.04–20.31%. HMAOS and the equally gated capped rule issued exactly the same advice and abstentions. Both had zero unsupported issuance, unwarranted abstentions and cap violations under the declared contract. Ungated pathways issued on all dates, including 5,907 dates that failed the contract. These numbers quantify contract adherence, not the correctness of agricultural treatment.

Coverage differed across crop-years, ranging from about 7–8% in Texas sunflower series to about 20% in the Colorado series. Tables 5 and 6 and Figures 7 and 8 retain all groups. HMAOS differed from the ungated capped rule on 3,304 actions; it did not differ from the same-gate rule. The six fault operators produced 8,718 invalid cases, all rejected by both gated pathways. Their common construction prevents interpreting rejection as independent validation. Changing caps did not change coverage, whereas added one- or three-day arrival delays eliminated sufficient cases under the one-day freshness requirement. Retrieval on/off caused zero action or abstention differences in the source-schema experiment.

**Table 5. Contract replay with matched resource permissions**

| Method | Issued / coverage % | Supported | Abstained | Unsupported | Cap violations |
| --- | --- | --- | --- | --- | --- |
| HMAOS | 1,453 / 19.74 | 1453 | 5907 | 0 | 0 |
| Same rule + same gate | 1,453 / 19.74 | 1453 | 5907 | 0 | 0 |
| Capped rule, no gate | 7,360 / 100.00 | 1453 | 0 | 5907 | 0 |
| Fixed schedule | 7,360 / 100.00 | 1453 | 0 | 5907 | 0 |

7,360 cases; 1,453 contract-sufficient and 5,907 insufficient. Both gated paths have zero unwarranted abstentions. HMAOS equals the equally gated rule.

**Table 6. Contract sufficiency by site, crop and year**

| Site / crop-year | Cases | Sufficient | Coverage % |
| --- | --- | --- | --- |
| bushland_texas / sunflower / 2009 | 174 | 14 | 8.05 |
| bushland_texas / sunflower / 2011 | 190 | 14 | 7.37 |
| colorado_lirf / maize / 2013 | 2112 | 438 | 20.74 |
| colorado_lirf / sunflower / 2014 | 1608 | 324 | 20.15 |
| colorado_lirf / sunflower / 2015 | 1692 | 340 | 20.09 |
| colorado_lirf / sunflower / 2016 | 1584 | 323 | 20.39 |

A source series is not an independent farm. Texas demand uses previous measured lysimeter ET.

![Figure 7](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_7.png)

**Figure 7.** Contract-sufficient coverage by site/crop-year. Every source group is retained; source series are not independent farms.

![Figure 8](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_8.png)

**Figure 8.** Matched contract replay. HMAOS and the equally gated rule are exactly equivalent; unsupported denotes contract failure rather than agronomic error.

### 3.2. Belgian selective prediction

The nominal test had 1,697 evaluation dates and 891 measured target dates. Common predictor eligibility produced 877 matched prediction targets. Ridge MAE was 0.01358 m³ m⁻³, compared with 0.00815 for persistence and 0.00995 for trend. Thus the learned predictor did not improve the nominal sensor-prediction task over persistence.

The combined gate issued 724 recommendations, 665 of which could be scored. All-date coverage was 42.66% and conditional error risk was 6.47%. The one-day age gate had 52.15% coverage and 8.02% risk, while the ungated eligible predictor had 63.41% coverage and 8.44% risk. The combined gate's lower observed risk accompanied lower coverage. The paired municipality risk interval against the one-day gate crossed zero. The combined interval covered only 76.40% of matched targets despite its nominal 90% level.

With three additional soil-delay days, combined coverage fell to 24.04% and risk rose to 11.48%. Neither the uncertainty-only nor calibrated-age gate qualified for issuance, so their risk is undefined. HMAOS exactly matched the simple controller receiving the same predictor and combined gate. Table 7 and Figure 9 show the frozen operating points, including the policies that abstained everywhere. All calculated recommendations were hypothetical; no change in delivered irrigation or crop outcome was measured.

**Table 7. Belgian nominal selective issuance on held-out partitions**

| Policy | Issued | Scored | All-date coverage % | Risk % | MAE VWC |
| --- | --- | --- | --- | --- | --- |
| Age ≤1 day | 885 | 860 | 52.15 | 8.02 | 0.01349 |
| Age ≤3 days | 924 | 870 | 54.45 | 8.16 | 0.01355 |
| Age ≤7 days | 965 | 874 | 56.87 | 8.35 | 0.01359 |
| Age-bin calibrated | 0 | 0 | 0.00 | Undefined | Undefined |
| Combined gate | 724 | 665 | 42.66 | 6.47 | 0.01314 |
| HMAOS combined | 724 | 665 | 42.66 | 6.47 | 0.01314 |
| No gate | 1076 | 877 | 63.41 | 8.44 | 0.01358 |
| Uncertainty only | 0 | 0 | 0.00 | Undefined | Undefined |

1,697 dates; 891 measured targets. Risk event >0.03 m³ m⁻³; policy errors have different selected denominators. Zero issuance has undefined risk. Ridge/persistence/trend comparison uses 877 matched targets.

![Figure 9](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_9.png)

**Figure 9.** Belgian frozen risk–coverage operating points. Risk uses scored issued targets. Zero-issuance gates have undefined risk and are omitted from the plotted plane, but retained in Table 7.

### 3.3. Cook Farm reliability and the quality denominator

Across 17,976 evaluation dates, the conservative quality convention retained only 173 measurable targets, or 0.96%. The nominal age-conditioned online gate issued 31 recommendations, giving 0.172% all-date coverage; 29 recommendations could be scored, with zero observed errors above the tolerance. The one-day age gate issued 172 recommendations with 66 scoreable targets and 3.03% risk. The eligible ungated policy issued 1,981 recommendations with 118 scoreable targets and 5.93% risk. These small, selected denominators prevent a reliable claim of transferable risk superiority.

The advisory sensitivity retained 15,150 target dates. Its age-conditioned gate had 77.10% all-date coverage and 0.19% conditional risk. This large difference from the conservative analysis is a consequence of target and input quality conventions, not evidence that the primary experiment improved after revision. Both are reported in Table 8 and Figure 10. The trace audit detected zero future-label leakage, and HMAOS again matched the simple policy given the same gate. Zero leakage tests temporal implementation; it does not establish validity of the source calibration or assumed arrivals.

**Table 8. Cook Farm nominal quality-rule sensitivity**

| Quality / policy | Issued | Scored | All-date coverage % | Risk % |
| --- | --- | --- | --- | --- |
| Primary / No gate | 1981 | 118 | 11.02 | 5.93 |
| Primary / Age ≤1 day | 172 | 66 | 0.96 | 3.03 |
| Primary / Online error | 31 | 29 | 0.17 | 0.00 |
| Primary / Online age | 31 | 29 | 0.17 | 0.00 |
| Primary / Online age-bin | 27 | 25 | 0.15 | 0.00 |
| Primary / HMAOS online age | 31 | 29 | 0.17 | 0.00 |
| Advisory / No gate | 15720 | 15137 | 87.45 | 0.22 |
| Advisory / Age ≤1 day | 15153 | 15109 | 84.30 | 0.22 |
| Advisory / Online error | 13871 | 13466 | 77.16 | 0.19 |
| Advisory / Online age | 13859 | 13466 | 77.10 | 0.19 |
| Advisory / Online age-bin | 13461 | 13438 | 74.88 | 0.19 |
| Advisory / HMAOS online age | 13859 | 13466 | 77.10 | 0.19 |

17,976 dates. Primary retains 173 targets; advisory retains 15,150. Both interpretations remain visible. Zero observed risk among 29 primary HMAOS targets is not population zero risk.

![Figure 10](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_10.png)

**Figure 10.** Cook Farm quality-denominator sensitivity. Primary and advisory analyses retain the same evaluation dates but differ sharply in usable measurements; the advisory result does not replace the primary.

### 3.4. Water-model performance and transfer failure

In the Colorado nominal tests, the selected single-reservoir model had MAE 6.955 mm on 168 targets in 2009 and 9.123 mm on 126 targets in 2010. It outperformed persistence, but its comparison with the dual-coefficient model did not meet the declared 10% criterion in either year. The paired intervals against the dual comparator included zero. The prespecified requirement against every comparator failed in both years; a favourable comparison with persistence cannot replace that requirement.

Open-loop sensitivity further limited interpretation. In 2010, selected-model MAE was 27.22 mm, compared with 21.56 mm for persistence. Strict numeric management left six nominal targets in 2009 and none in 2010. Consequently, much of the nominal reconstruction depends on the unconfirmed blank-event convention. Table 9 reports every nominal method, Table 10 gives paired comparisons, and Figure 11 retains both farms and years. Appendix Figure S3 shows the state-update sensitivity.

At Bushland, the unchanged legacy model had MAE 18.070 mm in 2016 and 13.484 mm in 2018, compared with 12.956 and 12.671 mm for persistence. It was worse in both years. Measurement-depth mismatch, assumed profile properties and different irrigation configurations are plausible concerns, but the experiment does not isolate which caused the error. The subsequent 160-cm layered revision cannot be claimed to resolve this failure: its reserved-year tests yielded no eligible accuracy estimates.

**Table 9. Nominal soil-water error for every comparator**

| Site / year | Method | Targets | MAE mm | RMSE mm | Bias mm |
| --- | --- | --- | --- | --- | --- |
| Colorado 2009 | Selected single | 168 | 6.955 | 9.582 | -0.940 |
| Colorado 2009 | Persistence | 168 | 11.938 | 15.216 | -2.442 |
| Colorado 2009 | Dual coefficient | 168 | 6.989 | 9.147 | 0.774 |
| Colorado 2009 | Fitted linear | 168 | 7.507 | 10.092 | 0.036 |
| Colorado 2009 | Default single | 168 | 8.576 | 10.835 | 3.732 |
| Colorado 2010 | Selected single | 126 | 9.123 | 11.328 | -0.386 |
| Colorado 2010 | Persistence | 126 | 19.925 | 23.292 | -2.122 |
| Colorado 2010 | Dual coefficient | 126 | 8.938 | 11.210 | 0.486 |
| Colorado 2010 | Fitted linear | 126 | 10.158 | 13.407 | 0.978 |
| Colorado 2010 | Default single | 126 | 10.705 | 14.450 | 5.353 |
| Texas legacy 2016 | Selected single | 110 | 18.070 | 21.106 | -5.201 |
| Texas legacy 2016 | Persistence | 110 | 12.956 | 16.120 | -3.047 |
| Texas legacy 2016 | Dual coefficient | 110 | 18.428 | 22.879 | 1.448 |
| Texas legacy 2016 | Fitted linear | 110 | 17.282 | 20.786 | -2.547 |
| Texas legacy 2016 | Default single | 110 | 17.512 | 22.147 | 2.987 |
| Texas legacy 2018 | Selected single | 100 | 13.484 | 16.388 | -9.198 |
| Texas legacy 2018 | Persistence | 100 | 12.671 | 15.805 | -1.814 |
| Texas legacy 2018 | Dual coefficient | 100 | 13.770 | 16.169 | -2.042 |
| Texas legacy 2018 | Fitted linear | 100 | 13.796 | 16.683 | -7.091 |
| Texas legacy 2018 | Default single | 100 | 12.408 | 15.403 | -1.931 |

Colorado conditional end-of-day reconstruction and Texas legacy 105-cm operator; no comparison to the new 160-cm model. Rows from the same farm are dependent.

**Table 10. Colorado paired nominal comparisons against selected model**

| Year / comparator | Relative MAE change % | Baseline−selected interval mm | Criterion met |
| --- | --- | --- | --- |
| 2009 / Dual coefficient | 0.48 | -0.711 to 1.416 | False |
| 2009 / Fitted linear | 7.36 | 0.198 to 1.058 | False |
| 2009 / Persistence | 41.74 | 2.093 to 8.217 | True |
| 2009 / Default single | 18.90 | 0.425 to 3.213 | True |
| 2010 / Dual coefficient | -2.07 | -0.440 to 0.717 | False |
| 2010 / Fitted linear | 10.19 | 0.043 to 1.370 | True |
| 2010 / Persistence | 54.21 | 7.243 to 14.204 | True |
| 2010 / Default single | 14.78 | -0.365 to 2.481 | False |

Positive change favours selected. Criterion requires ≥10% gain plus a positive lower paired 95% calendar-block bound against every comparator in both years; not achieved.

![Figure 11](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_11.png)

**Figure 11.** All nominal water-model comparators. The selected model fails the declared all-comparator requirement in Colorado and is worse than persistence in both Texas years. The Texas panel uses the legacy 105-cm operator.

### 3.5. External retrieval improvement

The external benchmark retained 98 questions after the two source-ID exclusions. The original substring method recovered the author-reference document at rank one for 26 questions; BM25 did so for 44. Hit@1 increased from 26.53% to 44.90%, a difference of 18.37 percentage points. The paired 95% reference-document-cluster interval was 4.50–33.67 percentage points. Hit@3, Hit@5 and truncated reciprocal rank also increased, with positive lower interval bounds under the declared cluster resampling.

Table 11 and Figure 12 present all four measures and their paired intervals. Information questions showed larger descriptive differences than advice questions; Appendix Table A2 and Figure S1 retain both groups. At Hit@5, BM25 recovered the reference document for 61.22% of questions, leaving a substantial unresolved fraction. A non-hit does not establish misinformation: an alternative relevant source may be unlabelled, while a hit does not establish that the retrieved passage is the correct evidential snippet. Appendix Figure S2 shows paired question outcomes without assigning such interpretations.

This is a component result against a weak but faithfully preserved project baseline. BM25 is an established method, and the benchmark was not constructed by HMAOS. The result supports adopting and further evaluating a stronger retriever. It provides no measured GenAI, irrigation, yield or profit effect. The retrieval labels are now consumed; further tuning against these labels requires new independent evaluation data.

**Table 11. External author-reference retrieval with paired cluster intervals**

| Measure | Substring | BM25 | Difference | 95% difference interval |
| --- | --- | --- | --- | --- |
| Hit@1 | 0.2653 | 0.4490 | 0.1837 | 0.0450 to 0.3367 |
| Hit@3 | 0.4082 | 0.5816 | 0.1735 | 0.0291 to 0.3333 |
| Hit@5 | 0.4286 | 0.6122 | 0.1837 | 0.0354 to 0.3441 |
| RR@5 | 0.3294 | 0.5162 | 0.1867 | 0.0505 to 0.3344 |

98 questions / 72 author-document clusters. Chunk ranks; single author-source labels; 2,000 paired cluster draws. Fractions and RR are unitless. No generated-answer or action evaluation.

![Figure 12](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_12.png)

**Figure 12.** External author-reference-document retrieval. Hit differences are percentage points; RR differences use score ×100. Intervals are paired across 72 reference-document clusters.

### 3.6. Eligibility limits and auxiliary diagnostics

The profile-matched 2013 test produced zero eligible predictions under its frozen forcing contract. The 1994 preflight found no usable soil clocks before inspecting numerical soil-water targets. Sustainable Corn CAP metadata supplied 30 site identifiers, none with a complete primary 160-cm hydraulic profile. Nine sites had at least one supported 0–60-cm plot-year hydraulic profile. This result identifies a possible shallower study, not a successful replacement-site validation. Table 12 and Appendix Figure S4 report eligibility rather than invented accuracy scores.

The auxiliary processing-tomato evaluation covers seven control points on one farm; its adaptive prediction component did not establish the primary advantage over persistence. A separate hypothetical allocation diagnostic changed allocations in 207 of 252 scenarios and improved its declared minimax objective in 207, with no cap violations. This tests a chosen mathematical objective rather than measured crop response. Appendix Figure S5 retains the scenario-level distribution.

A conditional crop-response diagnostic used 24 plots in the Colorado 2011 experiment. Plot yield MAE was 1,904.84 kg ha⁻¹, compared with 3,476.32 for a development-mean baseline, but water-state MAE was 35.38 mm versus 21.71 for persistence. Treatment-level errors were markedly unequal (Appendix Table A3 and Figure S6). No HMAOS action was applied, and improvement over a weak yield baseline cannot validate counterfactual intervention planning.

**Table 12. Profile and replacement-data eligibility outcomes**

| Candidate | Required support | Observed eligibility | Accuracy status |
| --- | --- | --- | --- |
| Bushland 2013 | Complete dated 160-cm profiles and full forcing | Pressure absent from required weather input; 0 predictions | No estimate |
| Bushland 1994 | Usable observation clock before target inspection | No usable soil-time values in preflight | Numeric VWC unread; no estimate |
| Corn CAP / 30 identifiers | Complete independent 0–160-cm hydraulics | 0 eligible site profiles | Metadata-only; numeric outcomes unread |
| Corn CAP shallow alternative | Complete 0–60-cm hydraulic plot-year group | 9 sites with ≥1 supported group | New target/protocol required |
| Bulindi alternative | Accessible source and verified support | Source access unavailable in screening | Not scored |

Failed source access does not imply poor data quality. Saturation inferred from bulk density is not measured saturation.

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

**Table A1. Published horizon estimates used for 160-cm geometry**

| Horizon cm | Field capacity VWC | Wilting point VWC | Saturation VWC |
| --- | --- | --- | --- |
| 0–15 | 0.28 | 0.185 | 0.442 |
| 15–41 | 0.28 | 0.185 | 0.442 |
| 41–74 | 0.267 | 0.181 | 0.396 |
| 74–112 | 0.248 | 0.157 | 0.404 |
| 112–189 | 0.244 | 0.167 | 0.377 |

Anapalli et al. (2016), Table 2. Printed ranges made contiguous by stated rounded-boundary convention. Integrated to 160 cm: FC 414.270 mm; WP 275.400 mm; saturation 646.380 mm.

### A.2. Retrieval subgroups and paired outcomes

Table A2 separates advice and information questions, with 49 questions per group. These subgroup values are descriptive; no subgroup tuning or independent subgroup superiority claim is made. Figures S1 and S2 report both groups and the paired Hit@1/Hit@5 outcomes.

**Table A2. External retrieval by benchmark question type**

| Type / method | Questions | Hit@1 | Hit@3 | Hit@5 | RR@5 |
| --- | --- | --- | --- | --- | --- |
| advice / bm25 | 49 | 0.3673 | 0.4286 | 0.4694 | 0.4048 |
| advice / hmaos_substring | 49 | 0.2041 | 0.3878 | 0.4082 | 0.2840 |
| information / bm25 | 49 | 0.5306 | 0.7347 | 0.7551 | 0.6276 |
| information / hmaos_substring | 49 | 0.3265 | 0.4286 | 0.4490 | 0.3748 |

Descriptive subgroups; no subgroup-tuned parameters.

![Figure S1](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_S1.png)

**Figure S1.** Descriptive external retrieval subgroups. Advice and information each have 49 questions; no subgroup-specific tuning was performed.

![Figure S2](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_S2.png)

**Figure S2.** Paired question outcomes for reference-ID recovery. Neither-hit cases are unlabelled failures to recover the author source, not established misinformation.

### A.3. Water-state updates and replacement support

Figure S3 reports the selected water model and persistence under nominal and open-loop conditions. Figure S4 reports available hydraulic support for the replacement-site metadata audit. A supported shallow profile is not labelled an eligible 160-cm validation site.

![Figure S3](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_S3.png)

**Figure S3.** Colorado observation-update sensitivity. Removing updates reverses the selected model versus persistence comparison in 2010.

![Figure S4](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_S4.png)

**Figure S4.** Replacement-site hydraulic metadata support. Counts are plot-year groups within source sites, not validated sensor outcomes or farm interventions.

### A.4. Auxiliary allocation and conditional crop diagnostics

Figure S5 reports the hypothetical allocation objective under shared resource caps. Table A3 and Figure S6 show conditional crop-model errors by treatment and water-state error. None of these diagnostics measures an HMAOS intervention. The supplementary evidence is retained to prevent favourable yield-baseline performance from obscuring failed water-state prediction.

![Figure S5](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_S5.png)

**Figure S5.** Hypothetical allocation diagnostic on 252 scenarios. A positive difference improves the selected minimax objective; no yield, delivery or economic effect is measured.

**Table A3. Conditional crop model errors by treatment**

| Treatment | Plot count | Yield MAE kg ha⁻¹ |
| --- | --- | --- |
| 1 | 4 | 389.50 |
| 2 | 4 | 460.25 |
| 3 | 4 | 1,526.27 |
| 4 | 4 | 1,258.94 |
| 5 | 4 | 2,815.99 |
| 6 | 4 | 4,978.11 |

24 plots, one Colorado farm, 2011 held-out experiment. Water MAE 35.381 mm vs persistence 21.707. No HMAOS treatment was applied.

![Figure S6](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_manuscript/figures/Figure_S6.png)

**Figure S6.** Conditional Colorado crop-response diagnostic. Yield error varies by treatment, while the water-state model is worse than persistence. This is not an HMAOS intervention comparison.

## References

[1] Zhai Z, Martínez JF, Beltran V, Martínez NL. Decision support systems for agriculture 4.0: Survey and challenges. Computers and Electronics in Agriculture. 2020;170:105256. https://doi.org/10.1016/j.compag.2020.105256

[2] Drury B, Fernandes R, Moura MF, de Andrade Lopes A. A survey of semantic web technology for agriculture. Information Processing in Agriculture. 2019;6(4):487-501. https://doi.org/10.1016/j.inpa.2019.02.001

[3] Verdouw C, Tekinerdogan B, Beulens A, Wolfert S. Digital twins in smart farming. Agricultural Systems. 2021;189:103046. https://doi.org/10.1016/j.agsy.2020.103046

[4] Escribà-Gelonch M, Liang S, van Schalkwyk P, Fisk I, Long NVD, Hessel V. Digital Twins in Agriculture: Orchestration and Applications. Journal of Agricultural and Food Chemistry. 2024;72(19):10737-10752. https://doi.org/10.1021/acs.jafc.4c01934

[5] Conde G, Guzmán SM, Athelly A. Adaptive and predictive decision support system for irrigation scheduling: An approach integrating humans in the control loop. Computers and Electronics in Agriculture. 2024;217:108640. https://doi.org/10.1016/j.compag.2024.108640

[6] Svensen JL, Cheng X, Boersma S, Sun C. Chance-constrained stochastic MPC of greenhouse production systems with parametric uncertainty. Computers and Electronics in Agriculture. 2024;217:108578. https://doi.org/10.1016/j.compag.2023.108578

[7] Geifman Y, El-Yaniv R. SelectiveNet: A deep neural network with an integrated reject option. Proceedings of Machine Learning Research. 2019;97:2151–2159. https://proceedings.mlr.press/v97/geifman19a.html

[8] Wang Y, Zhao K, Li H, Wang R, Chen W. A condition-aware retrieval-augmented decision support framework for tomato cultivation management. Frontiers in Plant Science. 2026;17:1802748. https://doi.org/10.3389/fpls.2026.1802748

[9] di Scala DL, de Boer MHT. Harvesting Trust Indicators: A Method for Evaluating Trustworthiness of RAG-Driven Advice. Frontiers in Artificial Intelligence and Applications. 2026. https://doi.org/10.3233/FAIA260518

[10] Trout T. USDA-ARS Colorado Maize Water Productivity Dataset 2008-2011. Ag Data Commons. 2016. [Dataset]. https://doi.org/10.15482/USDA.ADC/1254006

[11] Comas L, Trout T, Banks G, DeJonge K, Zhang H, Gleason S. USDA-ARS Colorado Maize Water Productivity Dataset 2012-2013. Ag Data Commons. 2018. [Dataset]. https://doi.org/10.15482/USDA.ADC/1439968

[12] Trout T, Comas L, DeJonge K, Zhang H. USDA-ARS Colorado Sunflower Water Use and Productivity Dataset. Ag Data Commons. 2025. [Dataset]. https://doi.org/10.15482/USDA.ADC/28586066.v2

[13] Evett S, Marek G, Copeland K, Howell TAS, Colaizzi P, Brauer D, et al. Soil Water Content Data for The Bushland, Texas Large Weighing Lysimeter Experiments. Ag Data Commons. 2022. [Dataset]. https://doi.org/10.15482/USDA.ADC/1526332

[14] Evett S, Marek G, Copeland K, Howell TAS, Colaizzi P, Brauer D, et al. Evapotranspiration, Irrigation, Dew/frost - Water Balance Data for The Bushland, Texas Sunflower Datasets. Ag Data Commons. 2022. [Dataset]. https://doi.org/10.15482/USDA.ADC/1528081

[15] Hendrickx M, Diels J, Vanderborght J, Bombeke S, Matthyssen E, Waverijn A, et al. Soil moisture measurements and field data from agricultural fields in Flanders (2021–2023). KU Leuven RDR. 2025. [Dataset]. https://doi.org/10.48804/FQAAAM

[16] Hendrickx MGA, Vanderborght J, Janssens P, Bombeke S, Matthyssen E, Waverijn A, et al. Pooled error variance and covariance estimation of sparse in situ soil moisture sensor measurements in agricultural fields in Flanders. SOIL. 2025;11(1):435-456. https://doi.org/10.5194/soil-11-435-2025

[17] Gasch CK, Brown DJ, Campbell CS, Cobos DR, Brooks ES, Chahal M, et al. A Field‐Scale Sensor Network Data Set for Monitoring and Modeling the Spatial and Temporal Variation of Soil Water Content in a Dryland Agricultural Field. Water Resources Research. 2017;53(12):10878-10887. https://doi.org/10.1002/2017WR021307

[18] Gasch C, Brown D. Data from: A field-scale sensor network data set for monitoring and modeling the spatial and temporal variation of soil moisture in a dryland agricultural field. Ag Data Commons. 2017. [Dataset]. https://doi.org/10.15482/USDA.ADC/1349683

[19] Campillo Torres C, Millán Arias S, MONTESINOS BARRIOS C. Data from "Use of a digital twin for water efficient management in a processing tomato commercial farm" from ET4DROUGHT (PID2021- 127345OR-C33) and DigiSPAC (TED2021-131237B-C22) Projects. Zenodo. 2025. [Dataset]. https://doi.org/10.5281/zenodo.17598316

[20] Gibbs I, Candès E. Adaptive conformal inference under distribution shift. Advances in Neural Information Processing Systems. 2021;34. https://papers.neurips.cc/paper_files/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html

[21] Allen RG, Pereira LS, Raes D, Smith M. Crop evapotranspiration: Guidelines for computing crop water requirements. FAO Irrigation and Drainage Paper 56. Rome: Food and Agriculture Organization. 1998. https://www.fao.org/4/x0490e/x0490e00.htm

[22] Anapalli SS, Ahuja LR, Gowda PH, Ma L, Marek G, Evett SR, et al. Simulation of crop evapotranspiration and crop coefficients with data in weighing lysimeters. Agricultural Water Management. 2016;177:274-283. https://doi.org/10.1016/j.agwat.2016.08.009

[23] Abendroth LJ, Herzmann DE, Chighladze G, Kladivko EJ, Helmers MJ, Bowling L, et al. Sustainable Corn CAP Research Data (USDA-NIFA Award No. 2011-68002-30190). National Agricultural Library - ARS - USDA. 2016. [Dataset]. https://doi.org/10.15482/USDA.ADC/1411953

[24] Robertson S, Zaragoza H. The Probabilistic Relevance Framework: BM25 and Beyond. Foundations and Trends® in Information Retrieval. 2009;3(4):333–389. https://doi.org/10.1561/1500000019
