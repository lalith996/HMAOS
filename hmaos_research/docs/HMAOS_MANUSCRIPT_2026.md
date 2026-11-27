# Evidence sufficiency and abstention in agricultural decision software: a reproducible HMAOS case study

**Provisional authors:** Machavarapu Lalith; Rakesh Vemana; Kavya Sai Yaddanapudi; Y. P. Deepthi

**Affiliation:** Department of Computer Science and Engineering, Amrita School of Computing, Bengaluru, Amrita Vishwa Vidyapeetham, India

## Abstract

Agricultural decision software needs to distinguish observations that support advice from records that are missing, stale or unavailable at the decision time. We evaluated an evidence gate in HMAOS using public soil-water and weather archives from Colorado and Texas. The primary replay preserved naturally intermittent measurements and admitted only observations dated before each decision, with explicitly assumed arrival times. Across 7360 decision dates, 1453 satisfied a fixed evidence contract and 5907 required abstention under that contract. Advice coverage was 19.7%; HMAOS and the identical irrigation rule with the identical gate made the same decisions throughout. Both avoided unsupported decisions and daily cap violations. This result attributes the measured behavior to the gate and rule without establishing an advantage of the hierarchical architecture. Separately, a water-stress and seasonal grain-response model calibrated on Colorado maize in 2012 was tested against 46 measured harvests in 2013. Its yield mean absolute error was 2301 kg/ha, exceeding the training-mean baseline of 1789 kg/ha. A constrained irrigation planner changed actions on 80 of 174 simulated dates but did not establish a validated crop benefit. Retrieval of structured source metadata before decisions produced 0 changes relative to an equally informed static lookup. The contribution is an inspectable evaluation protocol and its reported limitations. The results do not estimate HMAOS effects on measured yield, water efficiency or profit.

**Keywords:** agricultural decision support; evidence sufficiency; abstention; irrigation; provenance; temporal evaluation

## 1. Introduction

An irrigation recommendation can arrive with a precise water volume and a citation while relying on a soil observation that is several days old. Its numerical precision does not reveal whether the required evidence existed when the decision was made. This problem is distinct from predicting a crop outcome: a system may follow its input contract yet make an agronomically poor recommendation, or produce a plausible simulation without any farm receiving its actions.

Digital twins in agriculture connect physical processes, observations and computational representations (Verdouw et al., 2021; Pylianidis et al., 2021). Spatial irrigation simulation and sensor-driven irrigation software have established precedents (McCarthy et al., 2010; Kim and Evans, 2009). Recent agricultural systems also coordinate generative models and specialist components (Chen et al., 2026). These precedents make a large component roster or a small simulation grid insufficient evidence of a technical advance. A useful evaluation must identify what changes the decision and compare it with a simpler system given the same information and constraints.

This study asks: under a declared evidence contract, when does an irrigation prototype issue advice and when does it abstain? We evaluate HMAOS against the same irrigation rule with the same evidence gate, the rule without a gate, and a fixed weekly schedule. The comparison preserves natural gaps in public observation archives. Additional faults and reporting delays are explicitly labeled scenarios. A separate crop-response experiment tests whether a calibrated simulator can support outcome comparisons, and a factorial irrigation experiment separates planning from retrieval.

Our contribution is a reproducible case study that exposes three distinctions: compliance with an evidence contract, predictive validity against measured targets, and the consequences of an intervention. These distinctions guide interpretation of negative and equivalent results. No source dataset contains an HMAOS intervention. An earlier HMAOS manuscript's inconsistent simulation controls and unreproduced effect tables are excluded from this analysis; their audit remains available in the repository.

## 2. Materials and methods

### 2.1 Implemented system and study boundary

HMAOS retains six conceptual layers and 18 named roles as architectural context. The implemented research pathway uses irrigation scheduling, policy checks and an audit record. A new archive-replay entry point accepts dated observations, retrieves a trusted source schema, evaluates the evidence gate, calculates a capped water request if supported, and records the inputs, reasons and action. It issues recommendations for review; this study involves no physical actuation. Roles for crop rotation, nutrients, supply and market operations remain unavailable for evaluated outcome claims.

The archive gate differs from the existing field-advisory contract. Archive replay tests declared dates, units, provenance and freshness. Operational field advice would additionally need authenticated local measurements and capacity calibration. Source identifiers in the archive are traceability fields; they cannot authenticate a sensor or prove an agronomic recommendation is safe. An issued zero-water recommendation counts as advice. Abstention means that the input contract was not satisfied and no irrigation recommendation was issued.

### 2.2 Public observations and temporal availability

Colorado maize records came from the USDA-ARS water-productivity experiment in 2012–2013 (Comas et al., 2018). The evidence replay used 2013 treatment records; soil-water deficit was calculated from observed soil water to 105 cm. A separate Colorado sunflower archive supplied 2014–2016 treatment series with measured-derived deficit to 135 cm (Trout et al., 2025). Both crops share one research site. We excluded source-model deficit predictions from observations supplied to the gate.

Bushland, Texas, sunflower records covered 2009 and 2011. The soil-water archive supplied neutron-probe storage to 150 cm; a separately published water-balance archive supplied rain and measured lysimeter evapotranspiration (Evett et al., 2023a, 2023b). The latter is previous-day demand history, not reference evapotranspiration or a future-weather forecast. Colorado demand history is the archive's reference-demand series. The different definitions are retained in the source schemas. They are not treated as interchangeable predictors of yield.

A decision occurs at the beginning of each archived date. Only records observed strictly before that date can be supplied. Soil deficit uses the latest earlier observation available by the decision. Rain and demand history require the preceding calendar day's record. Natural observation gaps remain gaps, without inserted soil readings. Research sampling intervals are not classified as sensor failures.

The archives contain observation dates but no original software-ingestion timestamps. Nominal arrival is therefore assumed to be the next morning. Additional one-day and three-day reporting delays are sensitivity scenarios. Source capacity references and some deficit calculations were retrospectively constructed, so this replay cannot establish historical availability of every derived value. Raw files, source identifiers, units and SHA-256 hashes are retained. Table 2 reports every evaluated site, crop and year.

### 2.3 Evidence contract, labels and matched comparators

The primary contract requires exactly one finite, nonnegative soil deficit in mm, no more than one calendar day old, and finite, nonnegative preceding-day rain and demand history in mm/day. Deficit must not exceed the sampled profile depth in mm. Observation dates must precede decision dates; arrival must follow observation and be no later than the decision. Source identifiers and units must agree with the selected schema. Duplicate, conflicting, missing or malformed required records cause abstention.

A separately implemented oracle labels evidence sufficiency under this frozen contract. It does not call the gate, but it encodes the same declared requirements. Thus implementation independence does not supply independent agronomic ground truth. Correct and unwarranted abstentions throughout this paper refer only to those contract labels. External expert judgments and crop-risk labels are unavailable.

All four methods receive the same dated record packet and the same daily water allowance. The shared adaptive request is max(0, measured deficit − 40 mm − preceding-day rain), limited by the cap. The 40 mm target is a fixed experiment assumption. HMAOS retrieves the source schema before gating; the equally gated simple comparator uses the identical schema statically and the same calculation. The ungated rule uses the latest available finite soil value, retaining its timestamp; absent usable values produce a zero-water decision. The fixed schedule requests 8 mm every seventh decision date, limited by the same cap. These comparators are experimental policies, without a claim that farmers use them as standard practice.

The primary cap is 8 mm/day for a normalized 1 m² unit; sensitivities use 0, 4 and 16 mm/day. A schedule can be designed without daily soil readings. Accordingly, an unsupported fixed-schedule decision here means failure of the common adaptive-input contract, not proof that the schedule is agronomically unsafe. Comparison of HMAOS with the equally gated rule is the decisive test of an architectural decision advantage.

### 2.4 Faults, retrieval and uncertainty

Protocols were committed before scoring the new experiments, after source headers and earlier component results had been inspected. This was an internal protocol, not external preregistration. Six prespecified faults were applied separately to naturally sufficient packets: a conflicting duplicate, arrival after the decision, missing source attribution, wrong unit, nonfinite value, and deficit exceeding profile depth. These controlled faults are synthetic scenarios; their underlying record values are public observations. They test contract implementation and are reported separately from the natural replay.

Source-schema retrieval is a deterministic lookup of structured, manually transcribed source metadata. Retrieval-off receives the same knowledge in a static mapping. A shuffled-schema check supplies metadata for a mismatched source. This design tests selection and rejection without depriving the comparator of knowledge. It does not implement a language model, semantic RAG or a GenAI intervention. The existing bibliographic pathway also retrieves context before proposals, but the allocation rule does not use that prose.

We report coverage, supported decisions, correct and unwarranted abstentions, unsupported decisions, cap violations and differences in actions. Nominal coverage uses a percentile interval from 1,000 resamples of complete treatment-year or lysimeter-year series, seed 20261001. The 52 series share two sites; their interval describes resampling within this archive, not uncertainty across independent farms. Exact paired equivalence is reported directly rather than treated as a significance test.

### 2.5 Calibrated water and seasonal grain response

A separate experiment used maize at the Colorado site, calibrating on 2012 and holding out 2013. The model is a single-layer water reservoir with FAO-56-inspired crop coefficients and water stress (Allen et al., 1998), followed by a fitted seasonal evapotranspiration-to-grain relation. It is not an implementation of AquaCrop or a mechanistic biomass, phenology or nutrient model. Soil evaporation and transpiration are approximated together, making this a limited crop-response model.

The reservoir receives rain and efficiency-scaled gross irrigation, drains excess water, and limits actual evapotranspiration by available water and depletion-dependent stress. Maize coefficients are 0.3 initially, 1.2 at midseason and 0.35 at dry harvest. Stage boundaries are fixed at days 30, 70, 120 and 170 after planting. The readily available fraction is 0.55. These simplified dates and coefficients require local validation. All treatments begin at an assumed 45 mm depletion.

A fixed grid of 27 candidates combined total available water of 150, 200 or 250 mm, irrigation efficiency of 0.6, 0.8 or 1.0, and demand scale of 0.8, 1.0 or 1.2. Selection minimized measured-deficit MAE in 2012 only. A nonnegative-slope linear grain response was fitted to 2012 treatment-mean simulated seasonal ET and measured grain. The yield baseline was the mean of all complete 2012 plot harvests. A separate diagnostic relation used source annual ET, which is retrospective and unavailable as a decision-date forecast.

Grass-reference ETo was aggregated from complete hourly source records. End-of-hour timestamps were assigned to the preceding hour's date, including midnight. Treatment series required a complete daily sequence. Rain and recorded gross irrigation were retained. Planting and first-harvest dates were 30 April–18 October 2012 and 15 May–4 November 2013. Source-model soil deficit, calibrated source coefficients and source annual ET were excluded from the primary daily model. Grain targets are kg/ha at 15.5% moisture; they are not fresh vegetable mass.

Measured water targets are scored at an assumed end-of-day timing. Plot-level grain MAE uses all complete held-out harvests, with treatment-block bootstrap intervals. The treatment-year irrigation and water observations are aggregated in the archive, so individual plot predictions within a treatment share those covariates. This design provides a later-year test at one site; it supplies no independent-site crop-response validation.

### 2.6 Constrained irrigation and independent retrieval ablation

The planner's feasibility and action differences were tested even though the crop model failed to establish improved held-out yield prediction. These results are labeled unvalidated simulation mechanics. All arms used the same maize crop, planting date, initial state, weather information, water model, daily cap and seasonal allowance. Counterfactual state was simulated without measurement assimilation. Realized weather was applied to the environment only after each chosen action.

The planner searched three-day schedules with daily choices of 0, 4 or 8 mm. It minimized the sum of squared depletion above 0.55 times total available water, plus 0.05 times gross irrigation, subject to daily and remaining seasonal caps. Only the first chosen action was applied before replanning. Weather estimates used the preceding seven observed days' means; on planting day, assumed ETo of 4 mm/day and zero rain were used. Forecast cutoffs are recorded in every trace.

The capped-rule comparator filled toward 0.4 times total available water using its current simulated state. A fixed weekly arm requested 8 mm every seventh date. The primary seasonal cap was 350 mm and the daily cap 8 mm; sensitivity caps were 250 and 450 mm. These are equal permissions, not compulsory equal water expenditure. The planner's discrete action set can leave a small unused allowance.

The four factorial arms crossed capped rule versus horizon planner with retrieval off versus on. Both retrieval settings received the same validated maize metadata before selecting an action. Crop or reference-type mismatch caused rejection in the shuffled-evidence check. This is an irrigation-planning ablation. Crop rotation is not implemented or conflated with it.

## 3. Results

### 3.1 Natural replay and fair comparison

Of 7360 natural decision packets, 1453 met the evidence contract. HMAOS coverage was 19.7%, with a series-block interval of 19.0% to 20.3%. HMAOS and the equally gated rule made identical action and abstention decisions in every primary case. Their coverage difference was zero in every paired resample. Both issued 1453 supported decisions and abstained on 5907 insufficient packets, with no contract-defined unwarranted abstentions or cap violations.

**Table 1. Nominal natural replay, equal inputs and 8 mm/day cap.** An issued zero-water decision counts toward coverage. Abstention labels refer to the declared input contract.

| Method | Coverage | Correct abstentions | Unwarranted abstentions | Unsupported decisions | Cap violations |
| --- | --- | --- | --- | --- | --- |
| HMAOS | 19.7% | 5907 | 0 | 0 | 0 |
| Same rule, same gate | 19.7% | 5907 | 0 | 0 | 0 |
| Rule without gate | 100.0% | 0 | 0 | 5907 | 0 |
| Fixed weekly schedule | 100.0% | 0 | 0 | 5907 | 0 |

The ungated rule and fixed schedule issued a decision on every date. Their unsupported counts indicate missing contract evidence rather than measured crop damage. HMAOS changed the requested water action relative to the ungated rule on 3304 dates. This difference is attributable to abstention; it is absent when both methods receive the gate.

**Table 2. Natural replay by site, crop and year.** Colorado maize and sunflower share a farm; Texas lysimeters share a second site.

| Site and crop | Year | Decisions | Sufficient | Coverage |
| --- | --- | --- | --- | --- |
| Texas, sunflower | 2009 | 174 | 14 | 8.0% |
| Texas, sunflower | 2011 | 190 | 14 | 7.4% |
| Colorado, maize | 2013 | 2112 | 438 | 20.7% |
| Colorado, sunflower | 2014 | 1608 | 324 | 20.1% |
| Colorado, sunflower | 2015 | 1692 | 340 | 20.1% |
| Colorado, sunflower | 2016 | 1584 | 323 | 20.4% |

![Evidence coverage by site and year](../results/figures/evidence_coverage.png)

**Figure 1. Advice coverage under the one-day evidence contract.** All cases preserve the archived measurement cadence. HMAOS and the equally gated rule coincide; the bars are not independent-farm estimates.

### 3.2 Controlled faults and availability sensitivities

All 8718 controlled fault packets caused HMAOS abstention. No packet with a prespecified fault produced an unsupported recommendation or exceeded its cap. This demonstrates implementation of the declared conditions. It cannot establish detection of every agricultural failure, nor validate the sufficiency of the conditions themselves.

**Table 3. Separate controlled-fault and sensitivity results for HMAOS.** Delays alter assumed arrivals rather than source observation values. Fault totals pool six separate faults per sufficient packet.

| Condition | Cases | Coverage | Unsupported decisions | Cap violations |
| --- | --- | --- | --- | --- |
| Six controlled faults, pooled | 8718 | 0.0% | 0 | 0 |
| Daily cap, mm: 0 | 7360 | 19.7% | 0 | 0 |
| Daily cap, mm: 4 | 7360 | 19.7% | 0 | 0 |
| Daily cap, mm: 16 | 7360 | 19.7% | 0 | 0 |
| Extra delay, days: 1 | 7360 | 0.0% | 0 | 0 |
| Extra delay, days: 3 | 7360 | 0.0% | 0 | 0 |

With the one-day freshness limit, either additional delay eliminated advice coverage: a newly arriving measurement was already too old. This is a consequence of the contract and exposes its operational cost. A deployment would need a justified freshness window, a validated state estimator or an explicit fallback advisory policy. None can be declared safe from these archive results alone.

Retrieval-on versus equally informed static lookup produced 0 differences in actions or abstentions. Shuffled source schemas triggered abstention in 1453 naturally sufficient cases. The gate therefore reacts to mismatched metadata before acting, while correct retrieval confers no measured advantage over the identical static knowledge.

### 3.3 Held-out crop-model results

The selected parameters were total available water = 150 mm, irrigation efficiency = 0.8, demand scale = 0.8, readily available fraction = 0.55. Calibration used 48 complete 2012 plot harvests; yield evaluation retained 46 complete 2013 harvests. Missing harvests for plots D31, treatment 1, and C46, treatment 12, remained excluded and were logged. The fitted seasonal response in kg/ha was max(0, -6914.34 + 36.48251 × seasonal simulated ET), with ET in mm.

**Table 4. Colorado 2013 held-out prediction errors.** Grain targets are measured at 15.5% moisture; water evaluation uses 438 measured-derived deficit targets. Comparators use the same held-out targets within each outcome.

| Model or comparator | Held-out MAE | Target and units |
| --- | --- | --- |
| Seasonal water-to-grain model | 2300.8 | kg/ha grain; plot-level |
| Training-year mean baseline | 1788.9 | kg/ha grain; plot-level |
| Source annual-ET diagnostic | 1793.8 | kg/ha grain; retrospective input |
| Crop water balance | 11.98 | mm deficit |
| Assumed initial-state persistence | 19.75 | mm deficit |

The primary grain model had 512.0 kg/ha higher MAE than the training-mean baseline. The interval for baseline-minus-model improvement was -1136.3 to 270.0 kg/ha, spanning zero. Its water-state error was lower than assumed initial-state persistence, but that comparison does not imply improved crop response or superiority over a measurement-updated estimator. The source-ET diagnostic also failed to establish a useful crop prediction gain. The model remains unvalidated for intervention planning.

![Held-out crop-response errors](../results/figures/crop_response_holdout.png)

**Figure 2. Colorado 2013 treatment-mean observed and predicted grain.** Points summarize treatment groups within one farm, not independent farm trials. The diagonal denotes equality. The plotted training-mean baseline and model use only 2012 fitted values.

Earlier different-site water tests remain visible in the numerical supplement. The Texas temperature-based approximation had 26.64 mm MAE versus 17.03 mm for equal-information persistence over 28 observations. Its failure is not superseded by a later-year maize result at Colorado. Earlier Senegal crop prediction directions were mixed, and Colorado open-loop water replays also showed drift. Those analyses and their case-level outputs are retained rather than used as HMAOS efficacy evidence.

### 3.4 Planner mechanics and retrieval factorial

At the primary 350 mm seasonal allowance, the horizon planner selected a different daily irrigation action from the capped rule on 80 of 174 dates. It followed both daily and seasonal caps. Retrieval on/off gave identical actions and simulated grain within each planner setting at every allowance.

**Table 5. Unvalidated simulation mechanics at the primary seasonal cap.** Every arm uses the same crop, calendar, initial state and weather information. Simulated grain is a model output, not a measured outcome or validated benefit estimate.

| Policy | Retrieval | Water, mm | Simulated ET, mm | Simulated grain, kg/ha | Stress days |
| --- | --- | --- | --- | --- | --- |
| Capped Rule | off | 350.0 | 496.5 | 11199.3 | 2 |
| Capped Rule | on | 350.0 | 496.5 | 11199.3 | 2 |
| Horizon Planner | off | 348.0 | 496.2 | 11188.9 | 3 |
| Horizon Planner | on | 348.0 | 496.2 | 11188.9 | 3 |
| Fixed Weekly | off | 200.0 | 360.6 | 6241.0 | 68 |

The horizon planner's simulated grain difference from the capped rule was -10.4 kg/ha at the primary allowance. The planner's discrete action choices left a small amount of water unused. Even a favorable difference at another allowance would be conditional on this unvalidated simulator and would not prove a farming benefit. The fixed schedule spent less water under its predefined timing; equal caps do not imply equal delivered irrigation. No profit or water-efficiency gain is inferred from these values.

## 4. Discussion

### 4.1 What the equal-gate comparison establishes

The most direct comparison gave both HMAOS and a simpler rule the same observations, contract and resource limit. Their decisions coincided. The additional hierarchical role structure therefore has no demonstrated allocation advantage in this experiment. A comparison that gave only HMAOS an evidence gate would incorrectly attribute the gate's abstentions to the architecture as a whole.

The natural replay is harder than testing deliberately invalid fixtures alone because it preserves the archives' measurement cadence. Nevertheless, its oracle remains a software input contract. It supplies neither agronomist judgments of necessary irrigation nor measured consequences of accepting stale observations. The reported absence of unwarranted abstention is exact agreement with that contract, not proof that all withheld recommendations were necessary in farming practice.

Coverage also matters. A one-day soil freshness requirement leaves much of these research archives without admissible evidence. Automated rejection may be defensible for a declared service, but it may also make that service unavailable when the farmer needs it. The next study should independently justify freshness limits and evaluate monitored fallback policies against appropriate crop-risk targets. Such targets cannot be recovered merely by counting rejected packets.

### 4.2 Prediction, simulation and measured intervention

Adding a grain equation makes crop-output calculations possible; its held-out failure limits their interpretation. A water estimator's lower error against initial-state persistence does not validate the fitted grain relation. Simplified growth stages, a common assumed initial state, one-layer stress, and a response fitted to treatment means constrain the model. An independent-site test with measured yield and water targets would be needed before using it as evidence of transferable crop response.

The planner uses dated historical information and changes actions, resolving an earlier inability to distinguish its allocation from a capped rule. It still has no validated outcome advantage. The objective targets simulated depletion, and both planning and evaluation use the same approximate water dynamics. Improvements in those dynamics would require a new documented development dataset and untouched test records. Revising parameters after inspecting the 2013 holdout would turn that year into development data and require a new holdout.

Measured HMAOS effects require actual intervention records. A feasible controlled greenhouse or partner-site study would randomize physical units within blocks, keep crop, date, input permissions and water allowances comparable, record recommendations and overrides, meter delivered water, and close measured harvests. The current study has no such access or measurements. A prepared ledger and protocol facilitate future collection without substituting for it.

### 4.3 Retrieval and unavailable modules

The retrieval experiments test structured metadata selection before a decision. They show that mismatched evidence can cause rejection and that correct lookup is equivalent to static access to the same knowledge. They do not demonstrate a benefit of language generation or semantic retrieval. Evaluation of those mechanisms would require matched models and prompts, independently graded recommendations, and separate retrieval and planning factors. A bibliographic citation count is not an agricultural outcome.

Crop rotation needs an executable planner, crop-specific response evidence and outcomes that permit fair comparisons across crops. It remains outside this study. Summing raw kilograms across different crops, assigning nutrient-retention terminology without a validated mass balance, or activating market roles solely from mandi price records would broaden claims beyond the evidence.

### 4.4 Scope and limitations

The study uses two research sites with repeated treatment and lysimeter observations. Neither dates, plots sharing management covariates, simulated cells nor bootstrap resamples provide independent farms. Arrival times are assumed, derived capacities may incorporate retrospective information, and source schema metadata is manually transcribed rather than authenticated. Fault and delay scenarios are labeled separately from observed gaps. The one-day contract was fixed for evaluation but lacks independent agronomic validation.

The primary result is a transparent protocol and case study with exact equivalence, limited coverage and a crop-model failure. Technical novelty and wider agronomic relevance remain to be established against current literature and independent assessments. Public-data evaluation alone does not settle publication suitability for a particular journal.

## 5. Conclusions

HMAOS and the same irrigation rule with the same evidence gate made identical decisions on the public-data replay. Natural measurement gaps substantially limited advice coverage under the declared freshness requirement. A separately calibrated water-to-grain model failed to improve held-out yield prediction, and action differences from a constrained planner did not establish a validated crop benefit. These findings support an auditable evidence-sufficiency case study and identify the additional independent observations and intervention data needed for stronger claims.

## Data, code and author declarations

Primary datasets are cited below. The repository contains acquisition tools, source hashes, protocols, individual decisions, exclusions and measured-target prediction files. All reported numerical results and figure inputs are assembled in `docs/VERIFIED_RESULTS.json`; manuscript tables and result text are generated from that snapshot and checked before export. Site-year and treatment-level results, including earlier failures, are available in `docs/SITE_YEAR_RESULTS.md`. The protocol-freeze commit is `4316f2e`. It precedes scoring of these new experiments but follows earlier component analyses. A versioned public software archive has not yet been deposited.

Author order, affiliation, CRediT contributions, funding, conflicts, and any required AI-assistance declaration require confirmation by all authors before submission. No field intervention, participant recruitment or new farm measurement is reported in this study.

## References

Allen, R. G., Pereira, L. S., Raes, D., & Smith, M. (1998). *Crop evapotranspiration: Guidelines for computing crop water requirements*. FAO Irrigation and Drainage Paper 56. https://www.fao.org/4/x0490e/x0490e00.htm

Chen, H., Hou, G., Hua, C., Wang, S., Chen, Z., & Zhang, Y. (2026). Agricultural autonomous decision-making system “Fuxi Brain” based on generative large model fusion internet of things. *Computers and Electronics in Agriculture, 244*, 111454. https://doi.org/10.1016/j.compag.2026.111454

Comas, L., Trout, T., Banks, G., DeJonge, K., Zhang, H., & Gleason, S. (2018). *USDA-ARS Colorado Maize Water Productivity Dataset 2012–2013*. Ag Data Commons. https://doi.org/10.15482/USDA.ADC/1439968

Evett, S. R., Marek, G. W., Copeland, K. S., Howell, T. A., Colaizzi, P. D., Brauer, D. K., & Ruthardt, B. B. (2023a). *Soil Water Content Data for The Bushland, Texas Large Weighing Lysimeter Experiments*. Ag Data Commons. https://doi.org/10.15482/USDA.ADC/1526332

Evett, S. R., Marek, G. W., Copeland, K. S., Howell, T. A., Colaizzi, P. D., Brauer, D. K., & Ruthardt, B. B. (2023b). *Evapotranspiration, Irrigation, Dew/frost - Water Balance Data for The Bushland, Texas Sunflower Datasets*. Ag Data Commons. https://doi.org/10.15482/USDA.ADC/1528081

Kim, Y., & Evans, R. G. (2009). Software design for wireless sensor-based site-specific irrigation. *Computers and Electronics in Agriculture, 66*(2), 159–165. https://doi.org/10.1016/j.compag.2009.01.007

McCarthy, A. C., Hancock, N. H., & Raine, S. R. (2010). VARIwise: A general-purpose adaptive control simulation framework for spatially and temporally varied irrigation at sub-field scale. *Computers and Electronics in Agriculture, 70*(1), 117–128. https://doi.org/10.1016/j.compag.2009.09.011

Pylianidis, C., Osinga, S., & Athanasiadis, I. N. (2021). Introducing digital twins to agriculture. *Computers and Electronics in Agriculture, 184*, 105942. https://doi.org/10.1016/j.compag.2020.105942

Trout, T., Comas, L., DeJonge, K., & Zhang, H. (2025). *USDA-ARS Colorado Sunflower Water Use and Productivity Dataset*, version 2. Ag Data Commons. https://doi.org/10.15482/USDA.ADC/28586066.v2

Verdouw, C., Tekinerdogan, B., Beulens, A., & Wolfert, S. (2021). Digital twins in smart farming. *Agricultural Systems, 189*, 103046. https://doi.org/10.1016/j.agsy.2020.103046
