# HMAOS: literature comparison, research priorities and manuscript edits

**Assessment date:** 1 October 2026. **Target:** Computers and Electronics in Agriculture (CEA).

## 1. Assessment and scope

The current HMAOS evidence supports an inspectable software case study. It does not establish a new superior irrigation algorithm, a GenAI decision benefit, or improved measured farm outcomes. Improving the writing can make this contribution clearer; stronger claims require additional research.

This is a targeted comparison of **16 journal articles and one separately identified preprint**, emphasizing closely related 2024–2026 work and foundational irrigation/digital-model papers. It is not an exhaustive review of all leading journals or a systematic Scopus search. Publisher records, abstracts and accessible methods were used; abstract-level access cannot establish that another paper lacks a feature. Publication year refers to the journal record, which can differ from the year embedded in a DOI. Journal quartiles and percentiles were not independently verified across every venue. The neighboring journals below are included for technical relevance.

CEA explicitly emphasizes advances in computers/electronics and says that applying existing technology to another crop does not establish innovation. Its published scope also characterizes public-dataset prototyping as preliminary and asks prospective authors for more rigorous data collected under reported experimental conditions. These are material submission barriers for the present study. A stronger offline methods paper may be worth developing, but its fit with CEA remains uncertain. [Official journal scope](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699).

## 2. What the closest papers already contribute

The last column is an assessment of HMAOS, not an assertion that the comparator omits every proposed HMAOS feature. Cross-paper percentages cannot establish superiority when tasks, crops, targets and experimental units differ.

| Paper and source | Established contribution relevant to HMAOS | Implication for HMAOS |
| --- | --- | --- |
| Chen et al. (2026), **Fuxi Brain**, CEA 244, 111454. [Article](https://doi.org/10.1016/j.compag.2026.111454) | Agricultural generative models, IoT data collection and multi-agent coordination, including investigator-developed decision mechanisms. | An 18-role hierarchy or model integration alone is insufficient novelty. Demonstrate what an implemented component changes against an equally informed simpler system. |
| Kpodo et al. (2026), **Closing the gap between crop simulation and practical decision-making**, CEA 247, 111655. [Article](https://doi.org/10.1016/j.compag.2026.111655) | DSSAT-LM connects language interfaces to crop simulation and introduces FarmPro-Q2S/FarmPro-QA evaluation, including expert assessment. | LLM plus crop simulator is established. HMAOS currently has neither this executable language-model contribution nor validated crop-response superiority. |
| Han et al. (2026), **Towards an AI-based knowledge assistant for goat farmers based on retrieval-augmented generation**, CEA 245, 111542. [Article](https://doi.org/10.1016/j.compag.2026.111542) | Domain-specific RAG integrates heterogeneous agricultural knowledge. | Citations and agricultural retrieval alone are insufficient. Current HMAOS structured lookup is not semantic RAG, and its equally informed ablation has no decision benefit. |
| Liu et al. (2026), **TARAG: A time-aware retrieval-augmented generation framework for supporting precision crop pest and disease management through large language models**, CEA 248, 111786. [Article](https://doi.org/10.1016/j.compag.2026.111786); [Author manuscript](https://eprints.whiterose.ac.uk/id/eprint/240241/1/TARAG_without_highlights.pdf) | Time-annotated agricultural knowledge, retrieval and generation aligned with crop/pest stages; TAQA evaluation. | Do not claim the first time-aware agricultural advisor. Observation age and arrival eligibility in numeric irrigation evidence are a different evaluation task, whose added value still needs testing. |
| Kpodo et al. (2024), **AgXQA: A benchmark for advanced Agricultural Extension question answering**, CEA 225, 109349. [Article](https://doi.org/10.1016/j.compag.2024.109349); [Author benchmark](https://dsiweb.cse.msu.edu/awm-bench/) | Annotated extension question-answering benchmark. | A new benchmark needs independently meaningful targets and reusable task definitions. HMAOS contract labels alone do not validate agricultural advice. |
| Kutha Krisnawijaya et al. (2025), **Implementing FAIR principles in data management systems: A multi-case study in precision farming**, CEA 230, 109855. [Article](https://doi.org/10.1016/j.compag.2024.109855); [Institutional record](https://research.wur.nl/en/publications/implementing-fair-principles-in-data-management-systems-a-multi-c/) | Agricultural metadata, documentation, semantic interoperability and data-management practices. | Provenance and reproducibility are necessary strengths, but do not by themselves establish a new decision method. |
| Baiardi et al. (2026), **Prescriptive watering: Data-driven optimization of water consumption in kiwifruit orchards**, CEA 243, 111306. [Article](https://doi.org/10.1016/j.compag.2025.111306); [Full text](https://cris.unibo.it/bitstream/11585/1042596/1/1-s2.0-S0168169925014127-main.pdf) | SMARTER combines measured moisture profiles, agronomist-selected targets and PI control, with commercial-orchard evaluations. | HMAOS cannot claim stronger measured water or crop benefits. A possible complementary question concerns advice availability when observations are intermittent or delayed. |
| Amisi et al. (2025), **A finite element-MPC framework for optimizing energy-water footprint in direct-seeded rice with straw return practices in rice–wheat rotations**, CEA 239, 111110. [Article](https://doi.org/10.1016/j.compag.2025.111110) | Coupled HYDRUS and predictive irrigation control. | A constrained irrigation search is not itself new. HMAOS needs a distinct mechanism and appropriate validation rather than another optimizer wrapper. |
| **Online MPC irrigation control using ML-based soil moisture prediction** (2026), Control Engineering Practice 173, 106975. [Article](https://doi.org/10.1016/j.conengprac.2026.106975) | Soil-moisture prediction integrated with rolling predictive control and baseline comparisons. | Forecast-informed irrigation planning already has close precedents. Different actions alone do not show better decisions. |
| Delgoda et al. (2016), **Irrigation control based on model predictive control (MPC): Formulation of theory and validation using weather forecast data and AQUACROP model**, Environmental Modelling & Software 78, 40–53. [Article](https://doi.org/10.1016/j.envsoft.2015.12.012) | Robust control formulations, feasibility/stability analysis and crop-model simulation with forecast data. | Simulation can support a substantive methods contribution. HMAOS currently lacks comparable theoretical or independently validated methodological evidence. |
| Singh, Singh and Dhelim (2026), **Neuro-symbolic AI for rice disease diagnosis with calibrated attention and rule-aware explanations**, Information Processing in Agriculture, corrected proof online 11 February. [Article](https://doi.org/10.1016/j.inpa.2026.02.006) | Calibrated diagnosis, rule-aware explanations and abstention/risk–coverage analysis. | Abstention, rules and calibrated agricultural AI are not first-ever HMAOS contributions. Irrigation evidence sufficiency must be positioned as a specific task. |
| Pereira et al. (2026), **Digital twins in agriculture: A systematic literature review on modeling, semantics, and interoperability**, Smart Agricultural Technology 14, 102283. [Article](https://doi.org/10.1016/j.atech.2026.102283) | Reviews agricultural digital representations, interoperability and validation maturity. | Describe HMAOS as an archive-driven simulator/prototype. It has no deployed bidirectional physical–digital feedback loop. |
| Verdouw et al. (2021), **Digital twins in smart farming**, Agricultural Systems 189, 103046. [Article](https://doi.org/10.1016/j.agsy.2020.103046) | Smart-farming digital-twin framework and use cases. | Agricultural digital twins are established; HMAOS must specify its distinct tested method. |
| Pylianidis et al. (2021), **Introducing digital twins to agriculture**, CEA 184, 105942. [Article](https://doi.org/10.1016/j.compag.2020.105942) | Agricultural digital-twin review and development roadmap. | Architecture terminology alone is insufficient novelty. |
| McCarthy et al. (2010), **VARIwise: A general-purpose adaptive control simulation framework for spatially and temporally varied irrigation at sub-field scale**, CEA 70, 117–128. [Article](https://doi.org/10.1016/j.compag.2009.09.011) | Spatially and temporally varied irrigation simulation. | A small grid, including 1 m² units, is not a new irrigation concept. |
| Kim and Evans (2009), **Software design for wireless sensor-based site-specific irrigation**, CEA 66, 159–165. [Article](https://doi.org/10.1016/j.compag.2009.01.007) | Sensor-informed irrigation software. | Advice software and sensor/control integration have long precedents. |

**Additional close prior art, not a peer-reviewed journal article:** Scariolo (2026), *An Uncertainty-Aware Hybrid Mathematical-Machine-Learning Model for Smart Irrigation Decision Support*. [Preprint](https://arxiv.org/abs/2609.13864). It combines a mathematical water model, learned correction, uncertainty intervals and risk-oriented irrigation advice. Adding machine learning and conformal intervals to HMAOS would therefore not automatically establish novelty. Compare implementation and temporal evaluation explicitly; do not treat the preprint as confirmed field efficacy.

**Access limitation:** Accessible method text informed the SMARTER, TARAG, rice-abstention and selected modeling comparisons. Other entries rely substantially on publisher abstracts, highlights or institutional records. Before submission, check the complete methods and supplements of the closest competitors. Do not insert “prior methods cannot handle missing data” or “no previous system considers evidence age” on this evidence.

## 3. What is defensible in HMAOS now

These are demonstrated characteristics of this study, not established exclusive inventions:

1. An explicit record of observation date, assumed arrival, decision date, units, source and decision reasons.
2. Preservation of natural measurement gaps in public archives from two sites.
3. A fair comparison against the same irrigation rule with the same gate, which prevents attributing gate behavior to the agent hierarchy.
4. Separation of input-contract compliance, measured-target prediction and unvalidated counterfactual simulation.
5. Reproducible reporting of equivalent and unfavorable outcomes.

The current result is **7,360 decision packets, 19.7% advice coverage and exact equivalence to the equally gated simple rule**. The crop model has **2,300.8 kg/ha yield MAE versus 1,788.9 kg/ha for the training-mean baseline**. The planner changes actions on **80/174** primary simulated dates, but this does not validate a crop benefit. Correct structured retrieval has **zero** action differences from identical static knowledge. See [executed research review](OCTOBER_RESEARCH_REVIEW.md) and [central results snapshot](VERIFIED_RESULTS.json).

The most defensible present contribution is a transparent evaluation protocol and case study. My assessment is that its current incremental technical contribution remains weak for CEA. A ranking or acceptance probability cannot be inferred from these results.

## 4. The strongest next research question

> Can an observation-age and uncertainty-aware evidence policy increase advice coverage at a prespecified measured prediction-error limit across sites, compared with fixed freshness rules and simple uncertainty gates?

This is a **candidate research direction**, not an implemented improvement or a proven literature gap. Its distinction would need to be the explicit treatment of observation age, information arrival and transfer uncertainty in a controller-independent decision gate, evaluated against independently measured targets. TARAG addresses temporal agricultural knowledge; the rice study addresses selective diagnosis; irrigation uncertainty methods already exist. HMAOS must demonstrate what its particular policy adds beyond those mechanisms.

The operational motivation is concrete: the present one-day gate rejects 80.3% of archive dates and has zero coverage under additional reporting delays. Loosening freshness without measuring errors would only change the rule. The research task is to determine when older evidence still permits a sufficiently accurate state estimate and when the system should request a new measurement.

### Proposed executable architecture

```mermaid
flowchart TD
    A[Dated observed inputs and source metadata] --> B[Eligibility, unit and provenance checks]
    B --> C[State estimate with dated uncertainty]
    C --> D[Proposed evidence policy]
    D -->|Issue advice| E[Common irrigation rule or planner]
    D -->|Abstain| F[Reason and required measurement]
    E --> G[Daily and remaining resource limits]
    G --> H[Recommendation and audit record]
    F --> H
```

Use the same controller when testing the evidence policy. Hard failures such as invalid units cannot be excused by a confident model. Predictive uncertainty is not a guarantee of crop safety. Archive source hashes provide traceability, not sensor authentication.

## 5. Research steps, in execution order

### Step 1 — Freeze the claim and the experiment

Choose predictive evidence reliability as the primary outcome. Define target, horizon, allowable prediction error, coverage metric, baseline methods and analysis before viewing new test results. Justify the error tolerance using measurement resolution and domain evidence; report sensitivity to it. Do not select a desired percentage improvement and tune until it appears.

**Deliverable:** a versioned protocol separating development, uncertainty calibration and untouched evaluation. Existing inspected Colorado 2013 results become development information for any revised method.

### Step 2 — Acquire independent measured targets

Find additional public site/year records with dated measured soil water, depth and units, crop/soil metadata and the management inputs needed by the estimator. An untouched external site is more informative than additional seeds or interpolated dates at the same site. Preserve missing records and document exclusions.

Weather and mandi prices can be inputs, but cannot supply ground truth about HMAOS irrigation effects. Actual ingestion times remain unknown unless a dataset records them; simulated arrival delays must stay labeled assumptions. Do not manufacture a daily “measured” target by interpolating sparse sampling.

**Deliverable:** a source/target/split table and an eligibility audit. If appropriate independent targets cannot be found, the stronger measured-risk claim remains pending.

### Step 3 — Establish a useful state predictor first

Predict soil-water state at a declared horizon using only information available at the decision time. Compare persistence, a simple water-balance estimator and any learned correction. Actual future weather or management cannot be supplied as a forecast. Separate an observed-management prediction task from a counterfactual new-action simulation task.

Evaluate measured errors by site, year, observation age and forecast horizon. Preserve the Texas transfer failure. Do not rely on the unsuccessful grain equation to validate irrigation outcomes.

**Deliverable:** frozen predictions on independent measured targets, with prediction baselines and failure cases.

### Step 4 — Implement and calibrate the proposed policy

Estimate dated uncertainty and combine it with hard evidence checks. Compare an age-only gate, an uncertainty-only gate and the combined policy. A combination of existing components becomes a contribution only if its formulation or empirical advantage is substantiated.

If using conformal prediction, explain calibration assumptions and test temporal/site shift. Nominal interval coverage is not automatically selective-risk control, and serial correlation or domain shift can undermine guarantees. Use suitable time blocks and report empirical subgroup coverage and interval width.

**Deliverable:** a precisely specified gate with frozen thresholds, audit reasons and component ablations.

### Step 5 — Run matched comparisons

Every method receives identical dated inputs, source knowledge, controller and water permissions. Minimum comparisons:

- Common controller without a gate.
- Fixed freshness gates with prespecified windows, such as 1, 3 and 7 days.
- A simple uncertainty gate.
- The proposed combined policy.
- The proposed policy attached to a simple controller versus the HMAOS pathway, to determine whether architecture contributes anything additional.

Use natural gaps as the primary condition. Separately report explicitly introduced delays, corrupted units, contradictory records and missing provenance. A fixed schedule has a different input requirement; failing the adaptive-input contract alone cannot establish that it is unsafe.

**Deliverable:** paired decisions and a table that attributes differences to the gate, predictor or controller.

### Step 6 — Evaluate with independent outcomes

Define coverage as issued advice / eligible decision opportunities. Define prediction-error risk as the fraction of issued predictions exceeding the prespecified tolerance on opportunities with an actual measured target. Plot risk against coverage; report coverage at the target risk and risk at matched coverage, plus uncertainty intervals.

Also report state MAE, interval calibration and width, cap violations, latency, exclusions and site-specific failures. Show overall issuance on all dates and target-based risk on measured dates separately. Sparse target availability can bias the latter; disclose it. Simulated cells, dates and seeds are not independent farms. Repeated-series resampling at two sites does not estimate across-farm uncertainty; use the design's genuine independent units and state remaining limits.

**Deliverable:** a measured-target comparison, rather than another validity oracle derived from the gate's rules.

### Step 7 — Decide whether retrieval and crop modeling belong in the main paper

Retain the current metadata lookup result honestly. For a GenAI claim, implement actual retrieval that can influence decisions, hold the language model and prompts fixed, give the off arm the same information, and judge recommendation quality independently. A decision change is not proof of improvement. Text QA datasets can assess answers but cannot validate irrigation effects on crops.

For the reliability paper, move planner mechanics and the failed grain model to clearly identified secondary analyses if needed for focus; retain their unfavorable results. If instead pursuing crop-outcome simulation claims, calibrate a suitable response model and test it on untouched measured yield and soil-water data before evaluating policies. The current model is not AquaCrop.

**Deliverable:** one coherent main contribution, with optional mechanisms supported by separate evidence.

### Step 8 — Apply a publication decision rule

If the proposed policy improves measured risk–coverage performance against strong simple baselines across untouched data, write a methods paper with the observed effect and uncertainty. If it matches those baselines, report the equivalence and consider a narrower case-study contribution. If it fails, retain the failure and revise only using development data before another untouched evaluation.

Release protocols, individual outputs, source/license metadata and a versioned code archive; confirm author declarations. Recheck the chosen journal's requirements. An offline prediction/reliability study cannot establish that HMAOS improves measured yield, farm water efficiency or profit. Those claims still require actual interventions and outcome measurements, which are currently unavailable.

## 6. Exact manuscript section edits

This map follows the rebuilt manuscript, `HMAOS_MANUSCRIPT.template.md`. It distinguishes edits possible now from sections that require new results. Generated manuscript numbers must continue to come from `VERIFIED_RESULTS.json`.

| Section | Edit now | Edit only after the new experiment |
| --- | --- | --- |
| **Title** | Keep the current evidence-sufficiency case-study title. Remove suggestions of proven autonomous farm optimization. | A suitable candidate is *Observation-age-aware selective irrigation advice under uncertain soil-water evidence*. Use it only when that method is implemented and evaluated. |
| **Abstract** | State the task, two sites, assumed arrival times, 19.7% coverage, equal-gate equivalence and the scope limit. Keep unfavorable secondary results where those analyses remain in the paper. | Replace the primary case-study emphasis with measured risk–coverage results, real baselines and uncertainty. Do not insert hoped-for improvements. |
| **1. Introduction** | Add related-work paragraphs on multi-agent systems, crop-model interfaces, temporal RAG, selective diagnosis and irrigation control. Identify the narrower numeric evidence task. End with bounded contributions. | State the tested age/uncertainty mechanism and the prespecified research questions. Avoid “first”, “unique” or “all existing methods fail” without full evidence. |
| **2.1 System and boundary** | Show the executable input → evidence check → allocation → cap → audit pathway. Put the full 18-role roster in a supplement and label unavailable functions. Call the evaluated system an archive-driven prototype. | Add state uncertainty, the exact gate equation/algorithm and its controller interface. Explain which component changes decisions. |
| **2.2 Data and availability** | Add site/year/crop, depths, units, source DOI/hash, measurement cadence, exclusions and observed/arrival/decision timestamps. Mark arrival assumptions explicitly. | Add untouched target datasets and separate training, calibration and evaluation partitions. Explain how held-out outcomes are kept inaccessible during decisions. |
| **2.3 Contract and labels** | Define software sufficiency separately from agronomic appropriateness. Keep the same-gate comparator. | Define independently measured prediction error and the prespecified tolerance. Explain how the new gate differs from fixed-age and uncertainty-only baselines. |
| **2.4 Evaluation and uncertainty** | Keep natural gaps separate from controlled faults. Qualify bootstrap units and contract-based zero-error counts. | Add risk–coverage curves, matched-coverage comparisons, uncertainty calibration, paired uncertainty intervals and missing-target selection limitations. |
| **2.5 Crop response** | Retain model assumptions and failed holdout. If shortened, move details to a supplement with an explicit main-text failure summary. | For the reliability route, make state estimation/calibration the primary method. Any revised grain model needs a fresh holdout before stronger claims. |
| **2.6 Planner and retrieval** | Retain factor separation, identical knowledge access and zero retrieval effect. Label planning outcomes unvalidated simulation mechanics. | Add only independently justified planner or retrieval effects; do not combine unrelated rotation/planner/LLM removals into one claimed GenAI effect. |
| **3.1 Primary results** | Lead with 7,360 cases, coverage and exact equal-gate equivalence. Show site/year failures. | Lead with measured risk–coverage comparisons at prespecified conditions, including losses and low-coverage cases. |
| **3.2 Fault results** | Say what the contract catches; do not equate rejection with proven crop safety. | Compare new and simple policies under each labeled condition, including availability costs. |
| **3.3–3.4 Secondary results** | Preserve crop-model failure and lack of validated planner benefit. | Report independent prediction results and ablations. Keep observed targets separate from simulator-generated outcomes. |
| **4. Discussion** | Compare mechanisms with the literature, explain baseline equivalence and 80.3% abstention, and acknowledge journal-fit limits. | Explain where the policy adds value, where it fails, transfer limits, workload and what uncertainty cannot guarantee. |
| **5. Conclusion** | Conclude only that the protocol makes evidence sufficiency and limitations inspectable. | Claim a measured predictive-reliability improvement only if supported. Continue to exclude unmeasured farm benefits. |
| **Availability/declarations** | Retain central outputs and pending author confirmations; do not claim an archive deposit that has not happened. | Deposit a versioned package, document reuse licenses and complete required declarations. |

### Ready-to-paste related-work paragraph for the current Introduction

Agricultural decision systems already combine specialist models and agents (Chen et al., 2026), connect language interfaces to crop simulation (Kpodo et al., 2026), and retrieve domain-specific farming knowledge (Han et al., 2026). Temporal alignment is also an explicit objective of TARAG, which links retrieved pest-management knowledge to crop and pest stages (Liu et al., 2026). Separately, calibrated rice diagnosis illustrates agricultural abstention and risk–coverage evaluation (Singh et al., 2026). Irrigation control has established sensor-driven, predictive and robust formulations (Kim and Evans, 2009; Delgoda et al., 2016; Baiardi et al., 2026). These precedents motivate a narrower evaluation of dated numeric evidence: which observations were eligible at the irrigation decision time, how missing or delayed inputs affect advice availability, and whether a proposed pathway behaves differently from a simpler controller given the same evidence policy.

### Ready-to-paste contribution paragraph for the current Introduction

This study contributes a reproducible archive replay that preserves naturally intermittent measurements, records explicit temporal eligibility assumptions, and compares HMAOS with the identical irrigation rule using the identical evidence gate. It distinguishes compliance with a declared input contract from prediction against measured targets and from simulated intervention outcomes. The resulting equivalence and predictive failure delimit the contribution: the study does not establish a novel superior controller, a retrieval-driven decision advantage, or a measured improvement in farm outcomes.

### Research questions for a future protocol, not completed claims

1. At a prespecified measured state-prediction error limit, does the combined age/uncertainty policy issue more advice than fixed freshness and uncertainty-only policies?
2. Does that relationship persist across untouched sites, seasons and natural sampling gaps?
3. How much of any difference is attributable to the evidence policy, state estimator and controller respectively?

## 7. Repairs that remain mandatory in the original manuscript

- Do not restore unreproduced Tables 6, 10 and 12 or their dependent percentages and figures. Resolve every experiment's crop, planted area, budgets, weather, code and outputs first.
- The original Table 12 totals 570 versus 494 deficiency events, approximately 15.4% more for HMAOS. Unplanted controls cannot establish a farming benefit.
- Use “simulated final plant-available nitrogen” unless a validated nitrogen balance supports the stronger term.
- Remove the claimed GenAI effect from a comparison that jointly removed planning and generation. Current matched retrieval results are null.
- Do not describe NASA POWER gridded weather as plot-level intervention measurement or simulation cells as farms.
- Distinguish demonstrated modules from the conceptual role roster, and simulated harvest from measured HMAOS harvest.

## 8. Recommended decision

Improve the literature framing and section boundaries now. Before presenting HMAOS as a stronger CEA methods submission, test one substantive age/uncertainty mechanism against independently measured targets and strong matched baselines. This is feasible to investigate on a laptop if suitable public measurements can be obtained. It does not guarantee a favorable result or journal acceptance. Farm-outcome claims remain a separate, currently unmet research objective.
