# HMAOS: an auditable agricultural decision prototype evaluated with public field measurements

**Provisional authors:** Machavarapu Lalith; Rakesh Vemana; Kavya Sai Yaddanapudi; Y. P. Deepthi
**Affiliation from the supplied manuscript:** Department of Computer Science and Engineering, Amrita School of Computing, Bengaluru, Amrita Vishwa Vidyapeetham, India
**Manuscript status:** research draft, 30 September 2026. Author order, contributions, disclosures and permission to submit must be confirmed by the authors.

## Abstract

Agricultural decision software can combine field measurements, models and specialist recommendations, but its output is difficult to trust when inputs are missing or simulations are mistaken for observations. We rebuilt HMAOS as a six-layer, 18-role decision prototype with an executable irrigation path, source-linked decision records, resource limits and an advisory gate requiring dated field evidence. We evaluated components with public measurements; no dataset records an HMAOS intervention. A Senegal trial supplied 576 complete harvest records. In rolling-year preplant prediction, a combined weather-and-soil model reduced carrot mean absolute error (MAE) relative to treatment history (0.409 versus 0.571 kg m⁻²), but worsened lettuce and tomato predictions. A fixed Colorado maize water balance achieved 13.02 mm MAE versus 23.67 mm for persistence over 426 held-out 2013 measured intervals, but its open-loop replay error rose to 29.60 mm versus 23.77 mm for persistence. Same-farm sunflower transfer gave an uncertain updated-state advantage and large open-loop drift. In a protocol-defined different-site Texas sunflower test, the operational approximation using gridded temperature had 26.64 mm MAE versus 17.03 mm for equal-information persistence over 28 observations; measured evapotranspiration only brought it near parity. In 620 controlled decision cases using dated Pune weather and synthetic evidence faults, the gate abstained on all 496 invalid cases and obeyed water caps, but valid-case allocation exactly matched a simple capped rule. HMAOS is an auditable experimental platform whose prediction and policy limits are measurable. These analyses do not establish improved yield, water use, profit or other farm outcomes from HMAOS decisions.

**Keywords:** agricultural decision support; digital twin; multi-agent systems; irrigation; provenance; temporal validation; soil-water deficit

## 1. Introduction

An agricultural recommendation may depend on weather, soil properties, crop state, available water and the date at which each was observed. Joining these inputs in one interface does not ensure that a recommendation is warranted. A model can be numerically precise while using measurements that would have been unavailable when a farmer needed the advice. A simulated yield gain can also be mistaken for an observed effect of the system. These problems are especially consequential for systems that coordinate several specialist components.

Digital-twin frameworks in agriculture have described links between physical state, observation, simulation and control (Verdouw et al., 2021; Pylianidis et al., 2021). Spatially variable irrigation simulation, sensor-based irrigation software and multi-agent agricultural decision making also have substantial prior art (McCarthy et al., 2010; Kim and Evans, 2009; Chen et al., 2026). Consequently, the number of named agents, a fine spatial grid or a digital-twin label alone cannot establish a new agricultural benefit. The useful question for the present system is narrower: can an agent-based decision pathway expose its evidence, respect resource limits and decline field advice when the required measurements are absent?

The original HMAOS concept proposed a hierarchical agricultural operating system spanning field sensing, crop and soil analysis, resource coordination, supply and market functions. The numerical intervention effects in an earlier HMAOS draft could not be reproduced from the primary data and code currently available. Its three principal simulation tables also used inconsistent No-Agent controls, including an unplanted arm in the five-site test. We therefore excluded those tables, dependent figures and percentages, rebuilt a bounded research prototype and tested its components against independently published field observations. We asked whether (i) heterogeneous records can be harmonized without hiding missingness or unit differences; (ii) preplant weather and soil information improve later-year crop-yield prediction over simple history; (iii) a transparent deficit balance tracks later measured soil-water deficit; (iv) that fixed balance survives long replays, cross-crop transfer and a different-site test; and (v) the decision gate and coordinator add reliability beyond simple rules. The water tests use recorded management, and the decision test uses controlled fixtures. No evaluated field received an HMAOS-selected action.

## 2. Materials and methods

### 2.1 System boundary and decision pathway

HMAOS retains six conceptual layers—sensing, field, core coordination, supply, market and meta oversight—and 18 named roles (Table 1). The implemented decision pathway covers a subset: it receives dated weather and spatial cell states, forms irrigation requests, scales them to a declared daily water budget, checks requested amendments against an allowlist and writes an audit record of inputs, proposals, approvals and reasons. Roles without appropriate observations or calibration remain unavailable. In particular, the current system does not operate a validated nutrient, yield, inventory, logistics or market optimisation service. An operational flag in the roster means that the role may be reported as available when its inputs are supplied. It does not establish an independent algorithm, execution in this evaluation or deployment on a farm.

**Table 1. HMAOS role roster and current implementation boundary.** Availability also depends on the listed input contract at run time.

| Layer | Operational flag in current code | Unavailable research roles |
|---|---|---|
| Sensing | SoilSensor; WeatherSensor; CropMonitor | YieldPredictor; DeficiencyDetector; AnomalyDetector |
| Field | IrrigationScheduler | NutrientAmender |
| Core | None | CropRecommender; HarvestPlanner; RotationOptimiser |
| Supply | None | InventoryAgent; ColdChainAgent; LogisticsAgent; QualityAgent |
| Market | None | DemandTranslator |
| Meta | PolicyAgent; AuditAgent | None |

The cell scenario uses a simple daily balance, with deficit or storage bounded at physical limits as specified in the implementation. In deficit notation, the test rule is

\[D_{t+1}=\max\{0,D_t+aE_tK_t-b(P_t+I_t)\},\]

where \(D_t\) is soil-water deficit (mm), \(E_t\) reference evapotranspiration (mm day⁻¹), \(K_t\) a source-specific demand multiplier, \(P_t\) precipitation (mm), and \(I_t\) recorded gross irrigation (mm). The fixed rule sets \(a=b=1\). This balance is deliberately transparent; its crop demand and gross-water terms are approximations, and the equation alone does not represent runoff, drainage or nutrient transport. For a proposed daily irrigation vector \(r_i\) and total cap \(B\), the coordinator approves \(q_i=r_i\min(1,B/\sum_j r_j)\) when the sum is positive. Thus \(\sum_iq_i\leq B\) by construction. We treat this as an inspectable software invariant, not an agricultural discovery.

Scenario mode may use declared assumptions. Field-advisory mode instead requires measured on-farm soil water, locally calibrated capacity and an evapotranspiration input with a dated evidence record matching its value. It yields a recommendation for human review, never autonomous actuation. Source identifiers supplied by a caller are traceability fields, not independent proof that a sensor reading is authentic. The agent roster and these contracts are implemented in the repository and exercised by automated tests.

### 2.2 Public field sources and harmonisation

The SOERE-PRO Sénégal organic-fertilisation trial at Sangalkam supplied soil measurements, management records and plot-cycle harvests (Vermeire et al., 2025). Its archive includes organic and synthetic fertiliser treatments. We retained source file hashes, original units, plot identifiers, depth bands and missing values. Complete carrot and lettuce fresh mass was summed over six 8 m² beds; tomato mass was summed over five harvests without adding category-1 size subdivisions twice. Fresh mass was divided by the documented 48 m² cropped area. Twelve incomplete plot-cycle harvests were excluded from prediction. The harvest sheet labels 21 lettuce C10 records 2024, whereas the management cycle places C10 in 2025; both source label and corrected analysis year are retained. Historical treatment labels are covariates, never HMAOS interventions.

NASA POWER daily gridded weather was requested for the Senegal site and for Pune, India (NASA POWER, n.d.). Its rainfall and temperature series are contextual estimates, not on-farm sensor measurements or a prospective forecast. The raw responses, query dates and hashes are recorded in the repository.

For the matched planted scenario, the Pune request was for 1–28 February 2025 at 18.5204°N, 73.8567°E, with daily `PRECTOTCORR` (mm day⁻¹) and `T2M` (°C) in local solar time. The raw POWER response reports its grid geometry, time standard, API version and parameter units; the request URL, retrieval timestamp and SHA-256 are in the source manifest and verified results file. We used each of the 28 daily records as one simulation day without climatology-to-week conversion. POWER meteorology comes from model-assimilation products at grid scale rather than measurements on a four-square-metre plot (NASA POWER, n.d.).

The USDA-ARS Colorado maize dataset provided 12 irrigation treatments during 2012–2013, daily management and weather, and intermittent deficit calculated from measured soil water to 105 cm (Comas et al., 2018). The separate sunflower dataset covered 2008–2016 at the same research farm, with intermittent measured fixed-depth deficit to 1350 mm and daily management (Trout et al., 2025). We excluded the source-model predicted maize deficit from predictors and targets. For sunflower, we excluded source basal crop coefficients and calculated evapotranspiration because source documentation says these were derived or calibrated with soil-water information. This separation prevents direct target leakage but does not remove all retrospective-information advantages.

At a different research site in Bushland, Texas, the USDA-ARS sunflower collection supplied 2009 and 2011 neutron-probe storage measurements, daily weighing-lysimeter water balances and recorded irrigation (Evett et al., 2023a, 2023b). We used top-1.5 m storage from the neutron-probe workbook as target and daily rain and irrigation from the separate water-balance workbook. NASA POWER supplied gridded maximum and minimum temperature for an unfitted Hargreaves reference-evapotranspiration approximation. The lysimeter-measured evapotranspiration series was reserved for a high-information diagnostic. The water-balance workbook did not supply the soil-storage target, avoiding direct reuse of the target measurement as a predictor.

### 2.3 Yield and soil prediction

Historical yield baselines predicted the crop mean or a treatment-history mean shrunk toward the crop mean by a fixed three-observation factor. An initial leave-year-out descriptive comparison used identical plot-cycle records for each method. The stricter preplant evaluation was rolling by calendar year: each test year was predicted from earlier harvest years only. Candidate inputs were the 30 days of NASA POWER weather before sowing and the latest 0–10 cm soil sample strictly before sowing. Missing-feature imputation and standardisation were fitted within each training fold. Weather-only, soil-only and combined ridge regressions used penalty 10, with treatment history included in each. The later inner-year selector was introduced after inspecting the ablations; its results are exploratory.

For soil chemistry, a 2023 holdout compared persistence with a historical-change estimate using previous samples from the same plot and exact depth. The target variables were pH, available phosphorus (mg kg⁻¹), exchangeable potassium (cmol(+) kg⁻¹) and organic carbon (g kg⁻¹). Missing nitrate prevented a matched 2023 target. No soil treatment effect was estimated.

### 2.4 Water-state tests and uncertainty

For the maize one-step test, consecutive measured deficits were paired within treatment and year. Starting from the first measurement, the fixed balance summed intervening recorded crop demand, precipitation and gross irrigation to predict the next measured deficit. A second variant fitted \(a\geq0\) and \(0\leq b\leq1\) on 459 intervals in 2012; both variants were assessed on 426 intervals in 2013. Persistence predicted the starting measured deficit. The source's own predicted deficit was excluded. Absolute errors were paired at the treatment interval, and treatment-block bootstrap intervals summarised differences. Because all 12 treatments share one farm and weather series, those intervals do not represent geographic uncertainty.

A separate 2013 replay initialised each treatment at its first measured deficit and advanced daily with recorded weather and irrigation. At every later measured date, the estimate was scored *before* the observation could update the state. The persistence comparator received the same observations. Schedules updated after every available measurement, after minimum gaps of 7, 14 or 30 days, or never. These schedules were explored after 2013 outcomes had been inspected, so their ranking is descriptive. The replay uses future recorded inputs and partly interpolated source canopy information; it is retrospective state reconstruction, not a prospective irrigation forecast.

Before inspecting sunflower errors, we wrote a transfer protocol retaining the fixed \(a=b=1\) rule and defining eligibility, outcomes and comparators. The sunflower demand proxy was recorded alfalfa-reference evapotranspiration multiplied by source-interpolated canopy-cover fraction. It was not fitted to sunflower and is not a validated sunflower crop coefficient. One of 80 treatment-years was excluded under the protocol's nonnegative measured-target rule, leaving 79 treatment-years and 1,982 later measured targets. Each series began from its first measured deficit. We compared update-at-every-measurement and no-later-update modes with equal-information persistence. Paired year-block bootstrap intervals use years at one farm as the resampling blocks. The source canopy fraction interpolates whole-season measurements, limiting operational interpretation.

We fixed a second internal protocol after examining Bushland metadata, sheet headers and example rows, before computing errors; it was not externally registered. Both lysimeters and years were eligible if they had at least two finite growing-season storage observations and complete daily inputs between them. Field capacity was fixed to the source's 495 mm for the top 1.5 m, and deficit was the positive difference between that reference and measured storage. We did not fit coefficients to Texas observations. The primary demand input was the FAO-56 Hargreaves reference-ET approximation from NASA POWER temperatures, multiplied by a fixed crop coefficient of 1.0 (Allen et al., 1998). A separate diagnostic used observed lysimeter ET, which would not be available as future operational demand. At each later neutron-probe date, we scored before updating state and compared with equal-information persistence. Open-loop runs diagnosed drift. The two adjacent lysimeters and two seasons cannot support a site-level confidence interval.

Mean absolute error (MAE) is \(n^{-1}\sum_i|\hat y_i-y_i|\). Yield MAE is in kg m⁻², soil MAE in each laboratory variable's unit, and deficit MAE in mm. We report the simple model-minus-comparator differences and 95% bootstrap intervals for *comparator MAE minus model MAE*; a positive difference favours the model. These intervals express sampling variation under the chosen blocks, not causal effects or external-site performance.

### 2.5 Indian scenario, decision comparators and reproducibility checks

For a limited software stress test, 31 days of August 2025 NASA POWER weather at Pune drove four assumed equal-area 1 m² cells. Initial water, capacity and a 4 mm day⁻¹ evapotranspiration value were scenario assumptions. The same initial state was used for raw irrigation requests and coordinated approvals each day. We counted over-cap requests and approved violations, checked balance residuals and probed invalid inputs.

A separate protocol compared the HMAOS decision path with an uncapped 60%-capacity rule, the same rule with a simple proportional budget cap, and a fixed weekly request. The 31 weather days were crossed with four water budgets and five evidence conditions, yielding 620 controlled cases. Of these, 124 carried explicitly synthetic valid-format evidence and 496 injected missing provenance, stale water, wrong ET units or missing capacity. The software oracle required abstention on faulted cases and no allocation above the budget. We compared valid-case action vectors directly. The chosen faults mirror the documented input contract, making this a regression and reliability test rather than an independent safety or agronomic evaluation. The synthetic valid-format records were never field observations; calling the field-advisory branch in this test does not certify their authenticity. Automated checks also cover source keys and hashes, temporal cutoffs, treatment-year separation, advisory gating and absence of a fabricated field-effect estimate when harvests are unavailable.

We also ran a **matched planted water-state scenario** on the 28 February Pune records. Every arm started on 1 February with four 1 m² cells labelled tomato and identical assumed soil water (40 mm), capacity (100 mm), chemical values and reference ET (4 mm day⁻¹). HMAOS, an explicit simple capped rule, a fixed 2 mm-per-cell daily schedule and a fixed 2 mm-per-cell weekly schedule had the same 8 L total daily water cap and no amendments. The fixed rules were predefined comparators; we do not describe them as observed farmer practice. The cells and weather days are repeated simulation units, not farms. The current engine stores a crop label but has no crop growth, nutrient turnover or harvest equation, so this scenario can compare water state and resource accounting only. Rotation was not varied here.

Finally, we held one-cell inputs constant for each of the 28 days and switched retrieval between an empty passage set and the repository evidence set. The rotation planner is unavailable in the executable roster. This check asks only whether current retrieval changes an action or simulated water state; it cannot estimate the intended retrieval-by-rotation factorial effects on agronomic outcomes.

## 3. Results

### 3.1 Source integrity and preplant prediction

The Senegal source audit retained 718 soil rows, 196 fertiliser applications, 28 management schedules and 588 plot-cycle harvest rows, of which 576 were complete. The 21 lettuce year discrepancies were flagged and used with their management-cycle analysis year. Missing chemical measurements were left missing. The tested preplant subset contained 126 carrot, 147 lettuce and 147 tomato plot-cycle records. Table 2 shows mixed out-of-year prediction results: the combined ridge improved carrot point MAE but substantially worsened lettuce and tomato. Its carrot year-block improvement interval crossed zero; the tomato interval was wholly negative. The exploratory selector did not improve carrot and fell back to treatment history for lettuce and tomato.

**Table 2. Rolling-year preplant fresh-yield prediction.** Test records are identical within each crop; lower MAE is better. Improvement is treatment-history MAE minus combined-ridge MAE.

| Crop | Records | Treatment-history MAE | Weather-only ridge | Soil-only ridge | Combined ridge | 95% year-block interval for improvement |
|---|---:|---:|---:|---:|---:|---:|
| Carrot | 126 | 0.571 | 0.426 | 0.447 | 0.409 | −0.043 to 0.424 |
| Lettuce | 147 | 0.528 | 2.459 | 1.476 | 1.445 | −2.650 to 0.103 |
| Tomato | 147 | 1.561 | 2.348 | 2.748 | 2.325 | −1.478 to −0.165 |

All Table 2 MAEs and intervals are kg m⁻². In the separate 2023 soil holdout, 84 same-plot-and-depth targets were available for each evaluated variable. Historical-change versus persistence MAE was 0.303 versus 0.292 for pH, 12.28 versus 13.34 mg kg⁻¹ for available P, 0.188 versus 0.178 cmol(+) kg⁻¹ for K, and 1.00 versus 0.761 g kg⁻¹ for organic C. Thus only available P improved. No nitrate result was estimable. We did not enable a field-advisory yield or nutrient prediction role from these results.

### 3.2 Maize deficit validation and replay

On 426 held-out 2013 one-step intervals, persistence MAE was 23.67 mm, the fixed balance achieved 13.02 mm and the 2012-fitted balance achieved 13.00 mm. The fitted demand factor was 1.026 and its gross-water factor reached the upper bound 1.000. The treatment-block interval for fitted-versus-fixed improvement was −0.016 to 0.052 mm, offering no clear basis to prefer fitting. The fixed-versus-persistence improvement interval was 10.34 to 10.95 mm. This one-step result conditions on a newly measured starting state at each interval.

The daily replay exposed what the one-step test cannot: error accumulates when the measured state is not refreshed. Table 3 reports every schedule on the same 426 later measured targets. Persistence always used the same last assimilated observation as the balance. A fixed rule without later updates performed worse than initial-state persistence. Fitted coefficients worsened that open-loop result to 34.97 mm MAE. The apparent 7-day advantage over updating at every measurement was found in an exploratory comparison and must not be treated as an optimal cadence.

**Table 3. Retrospective Colorado 2013 maize deficit replay.** Lower MAE is better; schedules describe when measured deficit is assimilated after scoring.

| State-update schedule | Fixed-rule MAE (mm) | Equal-information persistence MAE (mm) | Updates |
|---|---:|---:|---:|
| Every available measurement | 12.91 | 23.67 | 426 |
| Minimum 7-day gap | 11.05 | 21.12 | 180 |
| Minimum 14-day gap | 12.18 | 25.71 | 96 |
| Minimum 30-day gap | 14.07 | 26.86 | 48 |
| No later update | 29.60 | 23.77 | 0 |

### 3.3 Fixed-rule sunflower transfer

In sunflower, the fixed rule with every available measured-state update had 18.17 mm MAE, versus 20.63 mm for equal-information persistence. The year-block improvement interval was −0.97 to 4.94 mm, so a reliable updated-mode gain across seasons was not established. With no later update, error was 62.92 mm against 25.86 mm for initial-state persistence; the improvement interval was −43.30 to −30.84 mm. The fixed rule's open-loop bias was −62.80 mm. These results are cross-crop and cross-season transfer at the *same* research farm. The input cover fraction was interpolated retrospectively and the source deficit relies on estimated seasonal field capacity, so even this transfer test is more favourable than a prospective deployment with unknown future canopy and weather.

### 3.4 Different-site Bushland transfer

All four lysimeter-years met the prespecified eligibility rules, yielding seven later targets per series and 28 in total. With the primary NASA-temperature Hargreaves input and an update at every available measurement, the fixed water balance had 26.64 mm MAE, compared with 17.03 mm for equal-information persistence. MAE was higher than persistence in the pooled comparison by 9.61 mm. Without later updates, its error rose to 34.97 mm versus 20.35 mm for initial-state persistence. The measured-ET diagnostic had 16.96 mm MAE with updates versus 17.03 mm for persistence, a difference of only 0.07 mm; its open-loop MAE was 17.65 mm versus 20.35 mm. These diagnostic values use observed ET unavailable for prospective scheduling. The primary failure at a different site is consistent with uncalibrated crop demand and imperfect water accounting, but the study cannot isolate the cause. It does not support a transferable operational water predictor.

### 3.5 Software scenario and decision comparators

In the sequential Pune scenario, raw requests exceeded the assumed daily cap on 8 of 31 days. Coordinated approvals exceeded it on zero days and the calculated water-balance residual was zero. Four invalid-input probes were rejected. In the separate 620-case benchmark, HMAOS abstained on all 496 faulted cases and had zero budget violations. The uncapped rule had 500 budget violations across all cases; both the simple capped rule and fixed schedule had zero. Neither comparator abstained on a faulted case because neither was given an evidence gate. On the 124 valid-format synthetic fixtures, HMAOS and the simple capped rule produced **identical action vectors**. The result isolates input gating as the software difference; it offers no evidence that the multi-agent architecture improves water allocation over a straightforward capped rule. All soil state, ET and evidence fixtures in this comparison were synthetic. These are expected properties of the implemented contracts, not irrigation savings, crop response or validated safety on an Indian farm.

In the separate matched planted February scenario, HMAOS, the simple capped rule and the fixed daily schedule each applied 224 L over 28 days, had 92 of 112 cell-days below 30% of assumed capacity and ended at zero simulated water storage. The fixed weekly schedule applied 32 L, had 100 low-moisture cell-days and also ended at zero. There were no daily cap violations. Thus the equal-use daily comparator and HMAOS had identical simulated water outcomes under these dry, assumed conditions. No harvest or farm water saving was measured or modeled. Retrieval on versus off generated 56 versus zero citation links across 28 matched decisions, while approved actions and simulated states were identical every day. An adaptive-rotation × retrieval four-arm outcome test is not estimable with this engine; neither an adaptive rotation action nor a crop-response model exists.

## 4. Discussion

The component results point to a practical boundary for agricultural decision software. Traceable data handling and explicit abstention keep an implementation from quietly presenting missing inputs as known facts. The Colorado one-step result shows that a simple balance can reconstruct the next measured deficit from a recent observation more accurately than persistence under recorded management. The maize and sunflower open-loop results show that this accuracy does not persist over a season without state measurements. The Texas result goes further: measurement updates alone did not make the uncalibrated demand approximation outperform persistence at a different site. Even substituting observed ET produced near parity, pointing to additional water-accounting or measurement differences. These findings support local validation of demand and water-state dynamics before twin-derived field recommendations, while leaving operational observation frequency unresolved. The current HMAOS irrigation request formula uses soil storage and forecast rain, not the tested deficit prediction; the transfer result must not be presented as validation of the irrigation policy.

The yield results argue against enabling a general crop predictor merely because preplant weather and soil variables are available. The combined model's later-year error rose substantially for lettuce and tomato. Differences among crops may reflect limited years, covariate shift, source management structure, missing preplant measurements or model misspecification; the present analysis cannot distinguish those explanations. Likewise, the soil benchmark cannot establish recovery of soil carbon or nutrient retention from an intervention. Source trial treatments are historical observations selected by the original investigators, not actions chosen by HMAOS.

Several limitations prevent an efficacy claim. The Senegal, Colorado and Texas archives arise from different crops, climates and study designs and cannot be pooled into an HMAOS trial. Both Colorado crop datasets are from one farm, and the Texas test adds only one different farm; no geographic uncertainty can be estimated. Recorded future rainfall and irrigation, partly interpolated canopy variables and source-specific field-capacity estimates make the water replays retrospective. NASA POWER provides gridded context rather than local, live soil sensing. The four-cell Pune runs and decision benchmark use assumed soil state and evapotranspiration. Their planted crop labels do not create a yield model. The benchmark's faults were chosen from the implemented contract, and caller-supplied source identifiers do not authenticate a sensor. The coordinator is a straightforward proportional allocator and matched a simple capped rule exactly on valid fixtures. Retrieval currently adds citations after actions are approved, and crop rotation has no executable planner. Although the architecture names 18 roles, only a subset has executable, evidence-gated behaviour.

The study's claim is therefore a reproducible prototype and a transparent evaluation of its limits. It does not show that HMAOS increases yield, water-use efficiency, profit, carbon restoration or organic compliance. A stronger future test would compare HMAOS with a fixed schedule and a transparent single-rule baseline on author-controlled plots, with blocked assignment, comparable budgets, prospectively logged advice and actions, measured water delivery, dated soil-water observations and plot-level harvests. Without field access, more independent sites and a public dataset of time-stamped sensor inputs, actions and outcomes could improve component and offline-policy evaluation, but still could not substitute for an HMAOS intervention. The present Texas and decision tests make a positive farm-outcome claim less defensible, not more.

## 5. Conclusion

HMAOS has been rebuilt as an auditable decision prototype with explicit evidence requirements and resource constraints. Public measurements exposed useful Colorado one-step water-state tracking, substantial open-loop drift, uncertain same-site cross-crop transfer, failure of an unfitted different-site operational approximation, and inconsistent yield prediction. Controlled decision tests confirmed input abstention and budget caps but found numerical equivalence to a simple capped rule on valid fixtures. These results support a bounded methods and reproducibility report. They do not establish improved farm outcomes from HMAOS decisions.

## Data and code availability

The Senegal trial is available at https://doi.org/10.18167/DVN1/CHZ81W under the archive's CC BY-NC-SA 4.0 terms. The USDA Colorado maize and sunflower datasets are available at https://doi.org/10.15482/USDA.ADC/1439968 and https://doi.org/10.15482/USDA.ADC/28586066.v2 under their stated public-domain labels. The Texas soil-water and water-balance workbooks are available at https://doi.org/10.15482/USDA.ADC/1526332 and https://doi.org/10.15482/USDA.ADC/1528081. NASA POWER query metadata and cached response digests, data-processing code, tests, case-level results and the fixed Texas and decision protocols are in the local HMAOS research repository. The accompanying verified results snapshot (docs/VERIFIED_RESULTS.json) contains numerical evidence, source hashes and site/year breakdowns; the old PDF results are excluded. A permanent public code archive and versioned release are pending; this draft makes no public-availability claim for the local repository.

## Author declarations to complete before submission

All listed authors must confirm authorship, order, contribution statements, funding, competing interests, ethical and data-use statements, and final approval of the text. No declaration is inferred from the supplied earlier PDF.

## References

Allen, R. G., Pereira, L. S., Raes, D., & Smith, M. (1998). *Crop evapotranspiration: Guidelines for computing crop water requirements* (FAO Irrigation and Drainage Paper 56). FAO. https://www.fao.org/4/x0490e/x0490e00.htm

Chen, H., Hou, G., Hua, C., Wang, S., Chen, Z., & Zhang, Y. (2026). Agricultural autonomous decision-making system “Fuxi Brain” based on generative large model fusion internet of things. *Computers and Electronics in Agriculture, 244*, 111454. https://doi.org/10.1016/j.compag.2026.111454

Comas, L., Trout, T., Banks, G., DeJonge, K., Zhang, H., & Gleason, S. (2018). *USDA-ARS Colorado Maize Water Productivity Dataset 2012–2013*. Ag Data Commons. https://doi.org/10.15482/USDA.ADC/1439968

Evett, S. R., Marek, G. W., Copeland, K. S., Howell, T. A., Colaizzi, P. D., Brauer, D. K., & Ruthardt, B. B. (2023a). *Soil Water Content Data for The Bushland, Texas Large Weighing Lysimeter Experiments*. Ag Data Commons. https://doi.org/10.15482/USDA.ADC/1526332

Evett, S. R., Marek, G. W., Copeland, K. S., Howell, T. A., Colaizzi, P. D., Brauer, D. K., & Ruthardt, B. B. (2023b). *Evapotranspiration, Irrigation, Dew/frost - Water Balance Data for The Bushland, Texas Sunflower Datasets*. Ag Data Commons. https://doi.org/10.15482/USDA.ADC/1528081

Kim, Y., & Evans, R. G. (2009). Software design for wireless sensor-based site-specific irrigation. *Computers and Electronics in Agriculture, 66*(2), 159–165. https://doi.org/10.1016/j.compag.2009.01.007

McCarthy, A. C., Hancock, N. H., & Raine, S. R. (2010). VARIwise: A general-purpose adaptive control simulation framework for spatially and temporally varied irrigation at sub-field scale. *Computers and Electronics in Agriculture, 70*(1), 117–128. https://doi.org/10.1016/j.compag.2009.09.011

NASA POWER. (n.d.). *Daily API documentation*. NASA Langley Research Center. Accessed 30 September 2026. https://power.larc.nasa.gov/docs/services/api/temporal/daily/

Pylianidis, C., Osinga, S., & Athanasiadis, I. N. (2021). Introducing digital twins to agriculture. *Computers and Electronics in Agriculture, 184*, 105942. https://doi.org/10.1016/j.compag.2020.105942

Trout, T., Comas, L., DeJonge, K., & Zhang, H. (2025). *USDA-ARS Colorado Sunflower Water Use and Productivity Dataset* (version 2). Ag Data Commons. https://doi.org/10.15482/USDA.ADC/28586066.v2

Verdouw, C., Tekinerdogan, B., Beulens, A., & Wolfert, S. (2021). Digital twins in smart farming. *Agricultural Systems, 189*, 103046. https://doi.org/10.1016/j.agsy.2020.103046

Vermeire, M.-L., Basse, P., Legros, S., Diallo, F., Desnues, A., & Feder, F. (2025). *Replication data for: A dataset of soil properties and crop observations from a long-term organic fertilization trial in Sub-Sahelian market gardening* (version 3). CIRAD Dataverse. https://doi.org/10.18167/DVN1/CHZ81W
