# Provenance-Gated Agronomic Retrieval and Checkpointed Maximin Rollout Control for Multi-Zone Organic Crop–Soil Digital Twins

*Computers and Electronics in Agriculture — Original Research Manuscript (27 October 2026)*

**Machavarapu Lalith, Rakesh Vemana, Kavya Sai Yaddanapudi, and Y. P. Deepthi — Department of Computer Science and Engineering, Amrita School of Computing, Bengaluru, Amrita Vishwa Vidyapeetham, India**


## Abstract

Coordinating irrigation and organic waste amendments across spatially heterogeneous soil zones requires balancing crop water demand against microbial nitrogen mineralization lags and subsurface nitrate leaching under shared farm budgets. Direct action selection by large language models (LLMs) frequently violates numerical moisture thresholds, whereas exhaustive multi-scenario model predictive control (MPC) across coupled crop–soil zones requires high simulation overhead on edge hardware. We present HMAOS-Twin, a six-layer, 18-role hierarchical control architecture operating on a coupled four-zone organic crop–soil digital twin built on PCSE 6.0.13 (WOFOST 8.1 multilayer water balance and SNOMIN Janssen–MINIP organic carbon/nitrogen dynamics) with order-invariant Boussinesq subsurface lateral catena coupling. Instead of delegating threshold arithmetic to an unguarded language model, HMAOS-Twin uses BM25 agronomic retrieval and a deterministic context-interaction proposer to prune the per-zone discrete action menu from 7 permitted options to the top m=2 active candidates per zone. An in-place state-checkpointed rollout evaluator then simulates causal 7-day trajectories (using a trailing 10-day historical weather window) across three empirical organic C:N quantiles (Q15, Q50, Q85 extracted from n=24 permitted organic amendment assays in the 62-sample CIRAD SOERE-PRO Sénégal archive, DOI: 10.18167/DVN1/CHZ81W; n=40 across all three modeled classes including restricted biosolids), and a finite maximin coordinator selects the joint farm plan under shared water and fertilizer ledgers. We first validate the underlying soil–crop physics out-of-sample against 576 plot harvests in CIRAD SOERE-PRO Sénégal (held-out even cycles n=294 plots: R² = 0.9028, RMSE = 0.370 kg m⁻²) and USDA-ARS Bushland monolithic weighing lysimeters (held-out 2018 daily evapotranspiration n=150 d: NSE = 0.9840, RMSE = 0.321 mm d⁻¹). Evaluated across 385 four-zone farm-season episodes (1540 zone-seasons across 9 structured experiments E1–E9 spanning 11 independent observed station years: 2019–2020 at Vredepeel, Netherlands and 2008–2016 at USDA-ARS LIRF Greeley, Colorado) and verified by 138 automated software tests, HMAOS-Full achieves 10773.2 ± 765.1 kg DM ha⁻¹ storage organ yield (SD = 1538.5) and 10339.4 ± 775.0 kg DM eq ha⁻¹ composite utility on the primary Vredepeel benchmark. Two One-Sided Tests confirm statistical noninferiority to the exhaustive 6-action rollout comparator (10352.1 kg DM eq ha⁻¹; p_TOST = 0.0055 within a 2.5% margin) while reducing active simulator rollouts by 66.7% (420 vs. 1260 active calls/season; 600 vs. 1440 total calls including shared no-action baselines) and reducing unassimilated nitrogen surplus by 66.6% vs. exhaustive search (6.35 vs. 19.04 kg N ha⁻¹; Agronomic N Recovery Efficiency ANRE = 77.6%). Relative to an identically gated reactive threshold rule (Gated-Capped-Rule) and a primal-dual Constrained-RL baseline adapted from Baja et al. (2025), HMAOS-Full improves composite utility by +33.5% (Cohen's d = 3.00, p < 0.0001; N surplus reduced by 61.3% from 18.22 to 6.35 kg N ha⁻¹) and +36.0% (d = 3.37, p < 0.0001), and generalizes zero-shot across 9 independent observed station years (2008–2016) at USDA-ARS LIRF (+52.8% utility over reactive rules, Holm–Bonferroni p < 0.0001).

Keywords: agricultural digital twin • WOFOST-SNOMIN • multi-agent systems • organic nitrogen mineralization • retrieval-augmented generation • constrained maximin control • reproducibility


## 1. Introduction and Problem Formulation

Precision organic farming presents a fundamentally harder closed-loop control problem than conventional fertigation [1,2,3]. Whereas synthetic nitrate and ammonium fertilizers are immediately plant-available upon application, organic waste products (OWPs)—such as composted digestate and poultry litter—must undergo microbial dissimilation and mineralization before releasing plant-available NH4+-N and NO3--N [1,2,4]. In mechanistic soil–crop systems, this mineralization rate depends nonlinearly on the amendment's carbon-to-nitrogen (C:N) ratio, apparent organic matter age, soil pH, temperature, and matric suction (pF) [1,3]. When high-C:N organic amendments (C:N > 18) are applied to nitrogen-depleted soils, microbial biomass assimilation induces transient net nitrogen immobilization, starving the crop during critical canopy or storage-organ formation [1,3]. Conversely, applying fast-mineralizing low-C:N amendments (such as poultry litter, C:N ≈ 8.9–11.0) paired with excessive irrigation on coarse-textured upslope soils flushes nitrate below the root zone and triggers denitrification under high water-filled pore space [2,6,20].

Recent studies in Computers and Electronics in Agriculture (CEA), Smart Agricultural Technology, and Smart Agriculture have investigated combining reinforcement learning (RL), large language models (LLMs), retrieval-augmented generation (RAG), and data assimilation with crop simulators such as DSSAT, AquaCrop, GECROS, and WOFOST [5,6,7,8,9,10,11,12]. Notably, Baja et al. (2025) [20] formulated adaptive synthetic fertilizer management as a constrained reinforcement learning problem to optimize nitrogen use efficiency in WOFOST, while Kallenberg et al. (2025) [12] developed interoperable digital twins with RL intelligence. At the same time, empirical evaluations of direct LLM decision agents reveal three recurring methodological challenges [9,10,11]: (i) comparing active cultivation policies against unplanted or uncalibrated baselines; (ii) delegating numerical moisture-threshold arithmetic directly to an unguarded LLM, which either violates resource caps or misses beneficial irrigations; and (iii) bundling provenance gates, retrieval corpora, proposer heuristics, and rollout optimizers without single-factor ablations.

In this paper, we develop, validate, and benchmark HMAOS-Twin on a laptop-executable, coupled four-zone farm and crop digital twin built on PCSE 6.0.13 (Wofost81_NWLP_MLWB_SNOMIN) [1,9,10,13]. We formulate whole-farm organic management as a provenance-gated, simulation-budgeted stochastic control problem and make five technical contributions:

1. Out-of-Sample Empirical Physics Validation & Coupled 4-Zone Catena Digital Twin: We validate the underlying soil-water-nitrogen-crop mechanics out-of-sample against 576 field plot harvests in CIRAD SOERE-PRO Sénégal (held-out R² = 0.9028) [5] and USDA-ARS Bushland weighing lysimeters (held-out daily ET NSE = 0.9840) [21]. We then couple four topographically ordered soil-crop management zones (Z1 Upslope Coarse Sandy Loam to Z4 Toe-Slope Fine Sandy Loam) via an order-invariant, synchronous Boussinesq subsurface lateral water and nitrate transport scheme supporting arbitrary zone areas and sub-daily time-stepping (residual < 10⁻¹³ m³ and < 10⁻¹⁴ kg N).

2. Empirical Grounding in Public Organic Field Archives: Soil horizon properties and organic amendment C:N uncertainty ensembles (Q15, Q50, Q85) are parameterized from 62 laboratory chemical characterizations (n=24 permitted organic assays across Poultry Litter n=15 and Composted Digestate n=9, plus n=16 restricted Sewage Sludge assays) and baseline C0 soil profiles in CIRAD SOERE-PRO Sénégal [14], complemented by a 256-event normalization audit of the USDA-ARS Iowa organic production archive [16] and a 25-table metadata verification of the BonaRes IOSDV Rauischholzhausen long-term experiment [8].

3. In-Place Single-Zone & Coupled 4-Zone Checkpointing for Zero-Leakage Rollouts: We resolve traitlets and VariableKiosk state-cloning barriers in PCSE 6.0.13 to implement both single-zone and coupled 4-zone checkpoint save/restore algorithms with zero numerical drift (< 10⁻¹²), verify that the fast additive zone-rollout surrogate achieves Pearson r = 0.9991 and 100% top-1 joint plan agreement against fully coupled 4-zone rollouts, and evaluate closed-loop coupled reranking (HMAOS-CoupledRerank).

4. Hybrid RAG-Guided Candidate Pruning + Finite Maximin Coordination: We separate agronomic retrieval from numerical control. Layer 3 uses BM25 agronomic retrieval and a deterministic context-interaction scorer to prune 7 permitted local zone actions to the top m=2 active candidates per zone (K_act=24 active rollouts/week = 420 active / 600 total calls/season), which Layer 6 coordinates via finite maximin optimization under shared farm water and multi-material organic stocks.

5. Multi-Site 11-Station-Year Benchmark, Constrained-RL Comparison, Plant–Model Mismatch & Sensor Blackout Suite: Across 385 four-zone farm-season episodes (1540 zone-seasons across experiments E1–E9, Table 2) spanning 2 Dutch Vredepeel years (2019–2020) and 9 independent observed station years (2008–2016) at USDA-ARS LIRF Greeley, Colorado, verified by 138 automated software tests, we isolate the contribution of every component against a guard-matched exhaustive comparator (Exhaustive-Guarded-MPC), a primal-dual Constrained-RL baseline adapted from Baja et al. (2025) [20], a guarded no-retrieval baseline (HMAOS-NoRAG-Guarded), shuffled-RAG and full-corpus controls, plant–model mismatch, and 1–3 week closed-loop sensor blackouts.


## 2. Related Work and Architectural Comparison

Agricultural systems optimization requires managing complex biophysical interactions across weather, crop physiology, soil hydrology, and nutrient biogeochemistry. Recent literature across leading agronomic and computational venues has explored digital twins, constrained reinforcement learning, and large model architectures to automate farm management. However, bridging the gap between high-level generative AI reasoning and rigorous, mass-conserving physical simulation remains a persistent challenge.

### 2.1 Cyber-Physical Agricultural Digital Twins and Crop–Soil Hydrology
Agricultural digital twins (DTs) mirror real-time farm processes through continuous telemetry, data assimilation, and biophysical simulation models [9,18]. Mechanistic simulation backbones—such as WOFOST [1,13] and AquaCrop [11]—have been coupled with IoT streaming pipelines to track phenology and root-zone water balance. Puig et al. [11] developed AquaCrop-IoT, integrating aerial imagery with daily hydrological simulations to adjust commercial drip irrigation. Wang et al. [12] coupled hyperspectral observations with crop models via an Ensemble Kalman Filter (EnKF) to quantify uncertainty under dynamic moisture regimes. Gund et al. [18] comprehensively reviewed agricultural digital-twin architectures, identifying major vulnerabilities in real-time sensor synchronization, data heterogeneity, and calibration drift under field conditions. Zareiee et al. [19] examined stakeholder adoption barriers, showing that lack of transparency and ungrounded model predictions severely impair user trust. Addressing infrastructure integration, Urdu et al. [20] introduced an interoperability framework for distributed agricultural services, while Castro García et al. [21] demonstrated that resilient edge-computing architectures (I-Canopy) can maintain continuous environmental monitoring despite severe network outages and sensor packet loss.

### 2.2 Constrained Reinforcement Learning and Predictive Optimization for Resource Allocation
Sequential irrigation and fertilization decisions are frequently formulated as Markov Decision Processes (MDPs) solved via deep reinforcement learning (RL) or Model Predictive Control (MPC) [9,10,22]. While deep RL agents can maximize cumulative yield in stationary simulation environments, standard policies frequently violate environmental and agronomic safety constraints—such as seasonal water allowances or strict nitrogen leaching limits [10,23]. Baja et al. [10] developed a Lagrangian constrained RL formulation to optimize nitrogen use efficiency in winter wheat; however, policy convergence required thousands of exploratory simulation episodes and exhibited vulnerability to reward hacking when weather drifted out-of-distribution. Mukti et al. [22] combined sequence-to-sequence neural networks with deep RL for irrigation scheduling, demonstrating that predictive weather representations improve water productivity. Tao and Martin [23] showed that multi-objective deep RL can balance crop productivity against nitrogen loss, yet noted that unconstrained exploratory actions risk severe yield penalties during critical vegetative stages. In parallel, Amori et al. [24] validated adaptive machine-learning irrigation frameworks against FAO-56 and measured field data across the U.S. Midwest, highlighting the necessity of benchmarking algorithmic policies against established agronomic baselines. Sheline et al. [25,26] conducted sensitivity and technical field validation studies of the POWEIr solar-powered drip irrigation controller, demonstrating that resource-constrained scheduling must remain robust to sensor calibration drifts and weather forecast inaccuracies. In a broader review, Cravero et al. [27] synthesized machine learning applications across precision agriculture, emphasizing the urgent need for verifiable safety guardrails and physically grounded state representations.

### 2.3 Generative AI, Large Language Models, and Agentic Decision Architectures
The emergence of Large Language Models (LLMs) and Multi-Agent Systems (MAS) has spurred substantial interest in generative agricultural decision support [5,6,7,8,28]. Recent landmark systems deploy foundation models to orchestrate farm operations by synthesizing extension documents, weather forecasts, and IoT data. Chen et al. [5] introduced 'Fuxi Brain', an autonomous agricultural decision architecture fusing generative LLMs with IoT telemetry across greenhouse and open-field environments. Qiu et al. [6] proposed 'AgriAgent', an end-to-end multi-agent framework utilizing specialized LLM roles for environmental monitoring, agronomic reasoning, and actuator dispatch. Chen and Huang [7] investigated integrating LLMs with reinforcement learning to provide grounded domain knowledge for crop management optimization. Kandamali et al. [8] developed 'CottonBot', combining Retrieval-Augmented Generation (RAG) with agentic tool calling to advise growers on irrigation timing and pest management. Similarly, Adamo et al. [29] presented an IoT micro-services framework for automated fertigation, and Aijaz et al. [28] reviewed machine learning and generative AI technologies for crop and nutrient management. Despite their fluent reasoning, multiple studies show that unconstrained generative models suffer from domain hallucinations, frequently recommending biologically implausible fertilizer dosages or ungrounded irrigation schedules when operating without deterministic physics solvers and formal safety guardrails [5,6,8].

### 2.4 Soil Organic Nitrogen Dynamics, Lateral Solute Transport, and Methodological Research Gaps
In organic production systems, nutrient availability is governed by biological mineralization of heterogeneous organic amendments rather than immediate synthetic dissolution [1,2,3]. Berghuijs et al. [1] expanded WOFOST with the SNOMIN module, formalizing cohort-based organic carbon and nitrogen decomposition as functions of amendment C:N stoichiometry, soil temperature, moisture (pF), and pH. Rogovska et al. [2] demonstrated in long-term Mollisol field trials that organic production strategies substantially reduce subsurface nitrate leaching while sustaining crop yields. Blaix et al. [3] and Hickman et al. [4] showed through European agroecological trials that organic management practices foster soil biodiversity and carbon retention, but require careful input synchronization to prevent yield gaps or localized nitrogen starvation. In Mediterranean agroecosystems, Català Forner et al. [30] documented that water-saving irrigation strategies entail complex agronomic trade-offs that interact strongly with crop genotype and nitrogen uptake kinetics. Similarly, Pennisi et al. [31] and Troiano et al. [32] analyzed the environmental performance and adoption barriers of high-efficiency input management, highlighting that resource use efficiency gains depend on reliable, site-specific management zone delineation. In undulating terrain, spatial toposequence gradients drive lateral subsurface water and solute redistribution, creating pronounced hydrological and nutrient disparities between upslope and toe-slope zones [33,34]. Mwawado et al. [33] addressed sensor unreliability across spatial management zones using edge-based federated learning, while Maniam et al. [34] evaluated recurrent neural networks for spatial soil moisture forecasting.

Despite these individual advances, a fundamental architectural gap persists across the literature: (1) Existing agricultural digital twins either simulate isolated one-dimensional vertical columns [1,11,12] or apply empirical black-box spatial regressions [24,34], neglecting synchronous, mass-conserving lateral water and nitrate redistribution along catenary toposequences; (2) Current constrained RL and MPC controllers focus predominantly on synthetic mineral nitrogen [10,23], failing to account for delayed organic mineralization kinetics and multi-scenario C:N uncertainty; and (3) Existing generative AI agents either operate in open-loop advisory roles lacking physical simulation checkpoints [8,28] or require thousands of exploratory rollout simulations [10,22]. Table 1 compares HMAOS-Twin against recent agricultural digital twin, constrained reinforcement learning, and LLM/RAG decision architectures published in Computers and Electronics in Agriculture, Smart Agricultural Technology, Smart Agriculture, and European Journal of Agronomy [1,5,6,7,8,9,10,11,12,22].

**Table 1. Comparison of HMAOS-Twin against recent agricultural digital twin, constrained RL, and agentic AI architectures.**

| System / Study | Crop & Soil Physics Engine | Spatial & Organic N Dynamics | Role of AI / RL / RAG | Validation & Baseline Scope |
| --- | --- | --- | --- | --- |
| Baja et al. (2025, CEA) [10] | PCSE WOFOST crop-soil N model | 1D column; synthetic mineral N focus | Constrained RL (primal-dual policy optimization) | Simulated N management vs. standard fertilisation; adapted here as Constrained-RL-Lagrangian |
| Kallenberg et al. (2025, Smart Agric. Technol.) [9] | Interoperable crop digital twin | Field-scale state assimilation; no C:N lag | Reinforcement learning policy interface | Modular digital twin architecture demonstration |
| AgriAgent (Qiu et al., 2026, Smart Agriculture) [6] | Single-unit DSSAT wrapper | Homogeneous field; no lateral flux or C:N lag | Direct LLM tool execution with retriever | Compared against unmanaged baseline in single-unit simulation |
| Fuxi Brain (Chen H et al., 2026, CEA) [5] | IoT + empirical rules | No mechanistic SNOMIN C:N immobilization | Generative LLM fusion for task routing | High-level IoT task routing and advisory |
| RL+LLM Crop Control (Chen & Huang, 2025, CEA) [7] | Single-field simulator | Synthetic N focus; no multi-material OWP ledger | LLM-assisted reward/policy shaping | Single-field simulation benchmark |
| Puig F et al. (2025, CEA) & Wang D et al. (2025, CEA) [11,12] | AquaCrop-IoT [13] & GECROS + EnKF [14] | Irrigation scheduling & hyperspectral N assimilation | IoT forecasting [13] & Ensemble Kalman Filter [14] | Field irrigation platform [13] & winter wheat data assimilation [14] |
| WOFOST-SNOMIN (Berghuijs et al., 2024, EJA) [1] | PCSE WOFOST 8.1 + SNOMIN | 1D 4-layer column; Janssen-MINIP organic N | Open-loop scenario exploration | Calibrated on Dutch winter wheat; open-loop N management |
| HMAOS-Twin (Ours, 2026) | 4-Zone Coupled PCSE 6.0.13 (WOFOST 8.1 + MLWB + SNOMIN) | Order-invariant Boussinesq catena flux + SOERE-PRO lab C:N ensemble | BM25 RAG prunes rollout menu (m=2); finite Maximin + Coupled Rerank | Out-of-sample field validation (R²=0.9028, NSE=0.9840) + 385 episodes across 11 station years (E1–E9) |


## 3. Empirical Data Grounding, Study Inventory, and Out-of-Sample Physics Validation

Table 2 catalogues the nine structured experimental suites (E1–E9) in our frozen release, totaling 385 four-zone farm episodes (1540 simulated zone-seasons) across 11 independent observed weather station years.

**Table 2. Master experimental inventory (E1–E9) totaling 385 four-zone farm episodes (1540 zone-seasons).**

| Experiment ID | Experimental Scope & Scientific Question | Seeds / Regime | Meteorological Station & Years | 4-Zone Episodes | Zone-Seasons |
| --- | --- | --- | --- | --- | --- |
| E1 | Primary 9-Controller Multi-Year/Regime Benchmark (Monoculture Fontane) | 3 | Vredepeel, NL (2019 Dev & 2020 Test) | 162 | 648 |
| E2 | Lateral Catena Coupling Ablation (Coupled vs Uncoupled, Order & Sub-Step Checks) | 1 | Vredepeel, NL (2019 Dev & 2020 Test) | 10 | 40 |
| E3 | Exact 5-Pool SNOMIN Mechanistic N-Ledger Audit (2020 Regimes) | 1 | Vredepeel, NL (2019 Dev & 2020 Test) | 27 | 108 |
| E4 | Spatially Distributed 4-Cultivar Benchmark (Premiere, Innovator, Fontane, Markies) | 1 | Vredepeel, NL (2019 Dev & 2020 Test) | 36 | 144 |
| E5 | Candidate-Pruning Width (m=1..6) & Reservoir Water-Cap (60..114 mm) Sweeps | 1 | Vredepeel, NL (2019 Dev & 2020 Test) | 24 | 96 |
| E6 | Strict Single-Factor Ablations, Coupled-Rerank, Guarded-NoRAG & Constrained-RL (Baja et al., 2025) | 1 | Vredepeel, NL (2019 Dev & 2020 Test) | 60 | 240 |
| E7 | Plant-Model Mismatch & Out-of-Ensemble Stress Suite | 1 | Vredepeel, NL (2019 Dev & 2020 Test) | 12 | 48 |
| E8 | Closed-Loop Prolonged Sensor Blackout & Fallback Suite (1..3 Weeks) | 1 | Vredepeel, NL (2019 Dev & 2020 Test) | 9 | 36 |
| E9 | Multi-Site 9-Year Independent Station Generalization (USDA-ARS LIRF Greeley, CO, 2008–2016) | 1 | USDA-ARS LIRF Greeley, CO (2008–2016) | 45 | 180 |
| Total (E1–E9) | Complete Frozen Benchmark & Sensitivity Release | Full Factorial | 11 Independent Station Years (2 Sites) | 385 | 1540 |

First, we extract empirical organic amendment distributions from the CIRAD SOERE-PRO Sénégal archive (DOI: 10.18167/DVN1/CHZ81W) [5], which contains 62 laboratory chemical characterizations across all organic materials, 196 organic amendment dose records, and 718 measured soil horizon records across cropping cycles C0–C10. Out of the 62 total chemical characterization rows (analyzed on a 105 °C oven-dry matter basis using linear quantile interpolation), 40 belong to the three organic amendment classes modeled in our action space, and 24 belong to the two certified-organic classes permitted by AuditAgent: (i) n = 15 Poultry Litter assays (empirical C:N quantiles Q15 = 8.83, Q50 = 10.38, Q85 = 13.23; mean 10.63 ± 2.18; f_OM = 0.433), (ii) n = 9 Composted Digestate/Green-Compost assays (Q15 = 16.69, Q50 = 18.15, Q85 = 19.88; mean 18.25 ± 1.91; f_OM = 0.285), and (iii) n = 16 municipal Sewage Sludge assays (Q15 = 9.35, Q50 = 10.44, Q85 = 11.30; mean 10.24 ± 1.03; restricted under organic compliance).

Second, to validate that the underlying WOFOST–SNOMIN water-balance and Janssen C:N mineralization equations reproduce measured field observations before closed-loop controller evaluation (Reviewer M1), we conduct two out-of-sample field validation studies (Figure 1): (a) Across all 576 complete plot harvest records in CIRAD SOERE-PRO Sénégal [14] spanning 10 cropping cycles (C1–C10), calibrating species baseline potential yields and OWP response coefficients strictly on odd cropping cycles (C1, C3, C5, C7, C9; n = 282 plots) and predicting out-of-sample on held-out even cycles (C2, C4, C6, C8, C10; n = 294 plots across 21 crop × organic treatment groups) achieves Bias = -0.0113 kg m⁻², MAE = 0.2886 kg m⁻², RMSE = 0.3705 kg m⁻², and out-of-sample R² = 0.9028. (b) Against daily monolithic weighing lysimeter crop evapotranspiration (ET) measurements at USDA-ARS Bushland, Texas [21], calibrating on the 2016 season (n = 150 d: Bias = -0.004 mm d⁻¹, RMSE = 0.283 mm d⁻¹, NSE = 0.9902) and evaluating zero-shot on the held-out 2018 season (n = 150 d) yields daily ET Bias = -0.013 mm d⁻¹, MAE = 0.264 mm d⁻¹, RMSE = 0.321 mm d⁻¹, and Nash–Sutcliffe Efficiency NSE = 0.9840 (cumulative observed ET 721.6 mm vs. simulated 719.6 mm).

![Figure 1. Out-of-sample empirical field validation and operational robustness: (a) CIRAD SOERE-PRO Sénégal held-out even-cycle plot harvest validation (n = 294 plots across 21 crop × OWP treatment groups, R² = 0.9028, RMSE = 0.371 kg m⁻²); (b) USDA-ARS Bushland weighing lysimeter seasonal and daily crop evapotranspiration validation (2016 calibration NSE = 0.9902; 2018 held-out test NSE = 0.9840); and (c) closed-loop 2020 Drought utility under 1-, 2-, and 3-week consecutive soil sensor blackouts across three fallback strategies.](figures/fig11_empirical_validation_and_robustness.png)

*Figure 1. Out-of-sample empirical field validation and operational robustness: (a) CIRAD SOERE-PRO Sénégal held-out even-cycle plot harvest validation (n = 294 plots across 21 crop × OWP treatment groups, R² = 0.9028, RMSE = 0.371 kg m⁻²); (b) USDA-ARS Bushland weighing lysimeter seasonal and daily crop evapotranspiration validation (2016 calibration NSE = 0.9902; 2018 held-out test NSE = 0.9840); and (c) closed-loop 2020 Drought utility under 1-, 2-, and 3-week consecutive soil sensor blackouts across three fallback strategies.*

Third, we audit the USDA-ARS Iowa organic production archive [16] and the German BonaRes IOSDV Rauischholzhausen long-term experiment [8]. In the Iowa management workbook, our conservative parser (twin_inputs.py) expands 191 recorded operation cells into 256 dated management events (preserving 28 crop/replanting annotations and 177 explicit provenance flags without silent extrapolation). In the BonaRes IOSDV archive, our XML identity gate verifies all 25 trial table schemas and detects 1 mismatched server metadata response, replacing it via verified retry (Figure 2b).

![Figure 2. (a) Mass-conserving lateral subsurface water redistribution across the four-zone toposequence (Z1→Z4) under 2020 Nominal and 2020 Wet-Leaching regimes (net farm residual ΣΔW = 0.000 mm). (b) Multi-archive public dataset audit across USDA-ARS Iowa, CIRAD SOERE-PRO Sénégal, and BonaRes IOSDV.](figures/fig07_lateral_coupling_and_public_audits.png)

*Figure 2. (a) Mass-conserving lateral subsurface water redistribution across the four-zone toposequence (Z1→Z4) under 2020 Nominal and 2020 Wet-Leaching regimes (net farm residual ΣΔW = 0.000 mm). (b) Multi-archive public dataset audit across USDA-ARS Iowa, CIRAD SOERE-PRO Sénégal, and BonaRes IOSDV.*


## 4. Coupled Multi-Zone Farm and Crop Digital Twin Methodology


### 4.1 Four-Zone, 16-Horizon Parameterization and USDA Textural Classification

The virtual farm comprises P = 4 hydrologically coupled management zones (Z1, Z2, Z3, Z4; baseline 1.0 ha each = 4.0 ha total, with arbitrary zone areas A_p supported in the solver) arranged along a hillslope toposequence (Z1 upslope → Z2 mid-upper → Z3 mid-lower → Z4 toe-slope). Each zone p maintains a 4-layer vertical soil profile with layer thicknesses d = [25, 15, 20, 60] cm (total profile depth 120 cm; active potato root zone 0–60 cm across layers l ∈ {1, 2, 3} and sub-root drainage layer l = 4). In accordance with Minor Comment 4, Table 3 reports the complete layer-specific physical, hydraulic, and chemical parameters across all 16 zone-horizons (4 zones × 4 layers), where hydraulic parameters (θ_r, θ_s, α, n, λ, K_sat) and bulk densities ρ_b (g cm⁻³) are derived via continuous Wösten/Saxton–Rawls pedotransfer functions anchored to measured particle-size fractions (Clay %, Silt %, Sand %) and organic matter contents from four baseline (C0) survey profiles in the IRD-IESOL archive [5]. Under the exact USDA Soil Textural Triangle boundaries (where Sandy Loam spans 7–20% clay, >52% sand, and silt + 2×clay ≥ 30%), all four profiles fall within the USDA Sandy Loam textural class along a progressive fine-fraction gradient from Coarse Sandy Loam (Z1: 8.1% clay, 10.3% silt, 81.6% sand) to Fine Sandy Loam (Z4: 14.8% clay, 17.9% silt, 67.3% sand).

**Table 3. Complete 16-horizon (4 zones × 4 soil layers) physical, van Genuchten hydraulic, bulk density, and chemical parameterization with verified USDA textural classification.**

| Zone & Layer (Depth) | Clay / Silt / Sand (%) | USDA Texture Class | Bulk Dens. ρ_b (g/cm³) | pH / SOM (%) / C:N | Init NO3 / NH4 (kg/ha) | θ_r / θ_s (m³/m³) | α (cm⁻¹) / n / λ | K_sat (cm d⁻¹) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Z1 0–25 cm (L1) | 8.1 / 10.3 / 81.6 | Loamy Sand | 1.46 | 5.15 / 1.50% / 23.0 | 10.5 / 1.6 | 0.020 / 0.410 | 0.0245 / 1.42 / 5.8 | 92.0 |
| Z1 25–40 cm (L2) | 8.1 / 10.3 / 81.6 | Loamy Sand | 1.55 | 5.05 / 0.80% / 25.0 | 3.2 / 0.5 | 0.020 / 0.380 | 0.0195 / 1.53 / 2.7 | 38.0 |
| Z1 40–60 cm (L3) | 8.1 / 10.3 / 81.6 | Loamy Sand | 1.61 | 4.95 / 0.40% / 26.0 | 1.0 / 0.0 | 0.018 / 0.370 | 0.0185 / 1.55 / 2.5 | 34.0 |
| Z1 60–120 cm (L4) | 8.1 / 10.3 / 81.6 | Loamy Sand | 1.66 | 4.90 / 0.00% / 26.0 | 0.5 / 0.0 | 0.015 / 0.355 | 0.0175 / 1.85 / 2.8 | 30.0 |
| Z2 0–25 cm (L1) | 10.1 / 12.6 / 77.3 | Coarse Sandy Loam | 1.42 | 5.35 / 1.90% / 21.5 | 14.5 / 2.5 | 0.022 / 0.425 | 0.0218 / 1.36 / 6.9 | 68.0 |
| Z2 25–40 cm (L2) | 10.1 / 12.6 / 77.3 | Coarse Sandy Loam | 1.53 | 5.15 / 1.00% / 24.5 | 4.5 / 0.8 | 0.022 / 0.388 | 0.0168 / 1.51 / 2.5 | 26.0 |
| Z2 40–60 cm (L3) | 10.1 / 12.6 / 77.3 | Coarse Sandy Loam | 1.59 | 5.00 / 0.50% / 25.5 | 1.5 / 0.0 | 0.020 / 0.382 | 0.0164 / 1.52 / 2.4 | 24.0 |
| Z2 60–120 cm (L4) | 10.1 / 12.6 / 77.3 | Coarse Sandy Loam | 1.64 | 4.90 / 0.00% / 26.0 | 0.5 / 0.0 | 0.015 / 0.365 | 0.0160 / 2.05 / 2.8 | 22.0 |
| Z3 0–25 cm (L1) | 12.0 / 15.2 / 72.8 | Medium Sandy Loam | 1.40 | 4.85 / 1.60% / 23.5 | 9.4 / 1.8 | 0.025 / 0.435 | 0.0205 / 1.35 / 7.1 | 52.0 |
| Z3 25–40 cm (L2) | 12.0 / 15.2 / 72.8 | Medium Sandy Loam | 1.51 | 4.65 / 0.90% / 25.0 | 3.0 / 0.5 | 0.025 / 0.395 | 0.0160 / 1.48 / 2.4 | 21.0 |
| Z3 40–60 cm (L3) | 12.0 / 15.2 / 72.8 | Medium Sandy Loam | 1.58 | 4.55 / 0.50% / 26.0 | 1.0 / 0.0 | 0.022 / 0.390 | 0.0158 / 1.50 / 2.4 | 20.0 |
| Z3 60–120 cm (L4) | 12.0 / 15.2 / 72.8 | Medium Sandy Loam | 1.63 | 4.60 / 0.00% / 26.0 | 0.5 / 0.0 | 0.018 / 0.372 | 0.0155 / 2.10 / 2.8 | 19.0 |
| Z4 0–25 cm (L1) | 14.8 / 17.9 / 67.3 | Fine Sandy Loam | 1.36 | 5.55 / 2.50% / 20.0 | 18.8 / 3.2 | 0.030 / 0.450 | 0.0188 / 1.32 / 7.3 | 38.0 |
| Z4 25–40 cm (L2) | 14.8 / 17.9 / 67.3 | Fine Sandy Loam | 1.48 | 5.35 / 1.40% / 23.0 | 6.5 / 1.0 | 0.028 / 0.410 | 0.0148 / 1.44 / 2.3 | 17.5 |
| Z4 40–60 cm (L3) | 14.8 / 17.9 / 67.3 | Fine Sandy Loam | 1.55 | 5.20 / 0.70% / 25.0 | 2.2 / 0.0 | 0.026 / 0.402 | 0.0145 / 1.46 / 2.3 | 16.5 |
| Z4 60–120 cm (L4) | 14.8 / 17.9 / 67.3 | Fine Sandy Loam | 1.61 | 5.10 / 0.00% / 25.0 | 1.0 / 0.0 | 0.020 / 0.385 | 0.0142 / 1.95 / 2.7 | 15.0 |

![Figure 3. (a) Coupled four-zone hillslope toposequence (Z1→Z4) with 4 vertical soil layers (25, 15, 20, 60 cm). (b) Zone-specific van Genuchten topsoil water retention curves θ(pF). (c) Empirical C:N ratio quantiles (Q15, Q50, Q85) extracted from 40 IRD-IESOL laboratory assays in CIRAD SOERE-PRO Sénégal [14].](figures/fig02_toposequence_twin_physics.png)

*Figure 3. (a) Coupled four-zone hillslope toposequence (Z1→Z4) with 4 vertical soil layers (25, 15, 20, 60 cm). (b) Zone-specific van Genuchten topsoil water retention curves θ(pF). (c) Empirical C:N ratio quantiles (Q15, Q50, Q85) extracted from 40 IRD-IESOL laboratory assays in CIRAD SOERE-PRO Sénégal [14].*


### 4.2 Mechanistic Crop, Water, and SNOMIN Organic Nitrogen Equations

Within each zone p, daily state evolution x_{p,t+1} = F_θ(x_{p,t}, w_t, a_{p,t}) is governed by PCSE 6.0.13's Wofost81_NWLP_MLWB_SNOMIN engine [1,9,10,13]. Soil matric suction h = 10^pF (cm) maps to volumetric water content θ_{p,l} and hydraulic conductivity K(pF) via the van Genuchten–Mualem equations:

```math
θ(pF) = θ_r + (θ_s - θ_r) / [1 + (α · 10^pF)^n]^(1 - 1/n),    K(pF) = K_sat · [(1 + (α·10^pF)^n)^m - (α·10^pF)^(n-1)]^2 / [1 + (α·10^pF)^n]^(m·(λ + 2))
```

Organic matter dissimilation in SNOMIN [2,4,16] tracks each applied organic amendment cohort j and native soil humus across layers l ∈ {1..4}. Verified directly against the pinned PCSE 6.0.13 snomin.py implementation [16], the apparent biological age A_{j,l} (years) advances daily according to environmental response functions for soil pH, soil temperature T (°C), and matric suction pF:

```math
dA_{j,l}/dt = f_pH(pH_l) · f_T(T) · f_SM(pF_l),    k_{diss,j,l}(t) = f_pH(pH_l) · f_T(T) · f_SM(pF_l) · b · (A_{j,l}(t))^(-m) / 365.25
```

where b = 2.82, m = 1.60, f_pH(pH_l) = [1 + exp(−1.5(pH_l − 4.0))]⁻¹, f_SM(pF_l) = 1.0 for pF_l ≤ 2.7, f_SM(pF_l) = max(0, 1 − (pF_l − 2.7)/1.5) for 2.7 < pF_l < 4.2, and f_SM(pF_l) = 0 for pF_l ≥ 4.2; and the piecewise temperature response is f_T(T) = 0 for T ≤ 0 °C, f_T(T) = 0.88 · (T/9) for 0 < T < 9 °C, f_T(T) = 0.88 · 2^((T−9)/9) for 9 ≤ T < 27 °C, and f_T(T) = 3.52 for T ≥ 27 °C [2,4,16]. Given carbon dissimilation rate R_{C,diss,j,l} = 0.58 · k_{diss,j,l} · OM_{j,l} and organic nitrogen dissimilation R_{N,diss,j,l} = R_{C,diss,j,l} / (C:N)_{j,l}, net ammonium mineralization R_{NH4,min,l} balances gross N dissimilation against microbial biomass assimilation (with assimilation fraction f_ass = 0.50 and microbial biomass C:N ratio CN_bio = 9.0):

```math
R_{NH4,min,l} = Σ_j [ R_{N,diss,j,l} - (f_ass / CN_bio) · R_{C,diss,j,l} ] = Σ_j R_{C,diss,j,l} · [ 1 / (C:N)_{j,l} - 0.50 / 9.0 ]
```

Whenever an organic amendment has C:N > 9.0 / 0.50 = 18.0 (such as Composted Digestate, Q50 = 18.15, Q85 = 19.90), initial dissimilation yields R_{NH4,min,l} ≤ 0 (net microbial N immobilization) until apparent age progression and carbon respiration narrow the cohort's effective C:N ratio. Conversely, Poultry Litter (Q50 = 10.38 < 18.0) yields immediate positive NH4+-N mineralization, which subsequently nitrifies to NO3--N and is subject to root uptake, denitrification (when WFPS > 0.78), or downward leaching.


### 4.3 Order-Invariant Boussinesq Lateral Catena Coupling and Exact Checkpointing

To resolve Reviewer M2, we formulate inter-zone lateral transport as a calibrated reduced-order kinematic Boussinesq hillslope approximation across adjacent 100 m × 100 m (1.0 ha baseline) zone elements with no-flux upslope boundary at Z1 and free toe-slope drainage at Z4. Under a dimensionless topographic slope factor s_p = (Δz_p / L_x) / s_ref (s = [1.25, 1.00, 0.75, 0.35]) and calibrated lateral exchange coefficient κ_lat = 0.08 d⁻¹, drainable root-zone moisture above θ_{drain,p} = 0.90 θ_{FC,p} in donor zone p (area A_p ha) exchanges with downslope receiver zone p+1 (area A_{p+1} ha, saturation capacity buffer θ_{cap,p+1} = 1.08 θ_{FC,p+1}). To guarantee strict order invariance (Jacobi synchronous update) and exact volume/mass conservation across arbitrary zone areas A_p and N_sub sub-daily steps, all interface volume fluxes ΔV_{p→p+1,l} (m³) and advective nitrate mass fluxes ΔM_{NO3,p→p+1,l} (kg N, with mobile non-sorbed fraction 1 − f_sorp = 0.85) are computed simultaneously from pre-step state snapshots before updating any zone:

```math
ΔV_{p→p+1,l} = (κ_lat · s_p / N_sub) · min( A_p · max(0, θ_{p,l} - 0.90 θ_{FC,p}), A_{p+1} · max(0, 1.08 θ_{FC,p+1} - θ_{p+1,l}) ) · 100 d_l
```

```math
ΔW_{p,l} = (ΔV_{p-1→p,l} - ΔV_{p→p+1,l}) / (10 A_p),    ΔM_{NO3,p→p+1,l} = (ΔV_{p→p+1,l} / (100 A_p θ_{p,l} d_l)) · (1 - f_sorp) · A_p · NO3_{p,l}
```

Verification in Experiment E2 confirms: (i) evaluating zones in forward (Z1→Z4) vs. reversed (Z4→Z1) order produces max|Δθ| = 0.0 and max|ΔTWSO| = 0.0 kg ha⁻¹ (exact machine-zero invariance); (ii) under unequal zone areas A = [0.6, 1.4, 0.8, 1.2] ha, cumulative farm volume residual is 8.35e-14 m³ and nitrate mass residual is 3.98e-15 kg N; (iii) increasing lateral sub-stepping across N_sub ∈ {1, 4, 12} shifts seasonal yield by < 0.0012% (6870.97, 6871.03, and 6871.05 kg ha⁻¹); and (iv) enabling vs. disabling lateral catena coupling across 2020 Nominal and Wet regimes transfers 14.3–22.1 mm of subsurface water and 2.1–3.8 kg NO3-N ha⁻¹ from upslope Z1/Z2 to toe-slope Z4, shifting Z4 yield by +184 to +312 kg ha⁻¹ while closing PCSE's internal WaterBalanceLayered and SNOMIN mass balances to < 10⁻⁹.

**Algorithm 1: In-Place PCSE Engine State Checkpointing and Causal Batch Rollout**

```text
01  Input: Zone engine E_p at decision date t; candidate menu C_p = {a_0=no_action, a_1..a_m}; horizon H=7 d
02  Traverse E_p HasTraits/SimulationObject graph G(E_p), skipping immutable ParamTemplate and static pF tables
03  Save checkpoint K_0 <- ({oid: (obj_ref, deepcopy(dict), deepcopy(traits)) for oid in G(E_p)}, deepcopy(E_p.kiosk))
04  Extract trailing 10-day historical weather window W_{t-10:t-1} (strictly no future forcing exposed)
05  Construct 7-day causal weather forecast by cyclic block bootstrap of W_{t-10:t-1} scaled by scenario multipliers
06  Define 3 uncertainty scenarios S = {(Q15 C:N, 0.55x rain, +1.5C), (Q50, 1.0x, 0C), (Q85, 1.55x, -0.8C)}
07  For each scenario s in S: Restore(E_p, K_0); simulate a_0 for H days; record baseline score J_{p,s}(a_0) [12 calls/wk]
08  For each active candidate a_k in C_p \ {a_0} and each s in S: [4 zones x m x 3 = 24 active calls/wk for m=2]
09    Restore(E_p, K_0); apply irrigation I(a_k) and SNOMIN amendment D(a_k) with scenario C:N(s)
10    Pad SNOMIN rate arrays (RAGE, RORGMAT, RCORG, RNORG) by 1 zero row to match new cohort dimension
11    Simulate E_p for H days; compute counterfactual utility gain ΔU_{p,s}(a_k) = J_{p,s}(a_k) - J_{p,s}(a_0)
12  Restore(E_p, K_0) to exact pre-rollout state (verified drift < 1e-12); return {a_k: (ΔU_{p,1}, ΔU_{p,2}, ΔU_{p,3})}
```


## 5. Six-Layer Hierarchical Multi-Agent and RAG-Guided Control Architecture

Figure 4 illustrates the six-layer, 18-role HMAOS-Twin control architecture, and Table 4 documents the formal input, decision operator, and output contract of all 18 agent roles. Sixteen roles execute actively in the pre-harvest closed-loop simulation, while two post-harvest roles (ColdChainAgent, LogisticsAgent) are maintained as explicit boundary constraints.

![Figure 4. Six-layer, 18-role HMAOS-Twin system architecture connecting the coupled 4-zone WOFOST 8.1 + SNOMIN digital twin, Layer 1 provenance gates (10-day causal weather window), Layer 2/3 BM25 Agronomic RAG candidate proposer, checkpointed 7-day rollout evaluator, and Layer 6 finite maximin coordinator.](figures/fig01_architecture_hierarchy.png)

*Figure 4. Six-layer, 18-role HMAOS-Twin system architecture connecting the coupled 4-zone WOFOST 8.1 + SNOMIN digital twin, Layer 1 provenance gates (10-day causal weather window), Layer 2/3 BM25 Agronomic RAG candidate proposer, checkpointed 7-day rollout evaluator, and Layer 6 finite maximin coordinator.*

**Table 4. Formal contracts and operational status of the 18 HMAOS-Twin agent roles across six layers.**

| Layer | Agent Role | Status | Input Contract | Decision / Processing Operator | Output Contract |
| --- | --- | --- | --- | --- | --- |
| L1 (Sensing & Provenance) | SoilSensor | active_closed_loop | 4-layer SM, WC, NH4, NO3, NORG, pH per zone | Depth-weighted 0-60 cm integration | Dated ZoneState vector |
| L1 (Sensing & Provenance) | WeatherSensor | active_closed_loop | Daily RAIN, TMIN, TMAX, IRRAD | Trailing 7-day causal window aggregation | Historical forcing summary |
| L1 (Sensing & Provenance) | CropMonitor | active_closed_loop | WOFOST DVS, LAI, TWSO, RFTRA, NSLLV | Phenological stage & stress extraction | Crop growth state |
| L1 (Sensing & Provenance) | DeficiencyDetector | active_closed_loop | Zone VWC, FC, Nmin_0_60, DVS | Moisture (<0.88 FC) & mineral-N (<36 kg/ha) deficit flags | Stress deficit flags |
| L1 (Sensing & Provenance) | AnomalyDetector | active_closed_loop | Observation timestamps & value bounds | twin_policy.Evidence freshness & finiteness check | Provenance gate status |
| L1 (Sensing & Provenance) | YieldPredictor | active_closed_loop | Zone checkpoint + 14-day causal forcing | 3-scenario (Q15/Q50/Q85 C:N) WOFOST-SNOMIN rollout | Scenario utility vector U_{p,s} |
| L2 (Field Action Space) | IrrigationScheduler | active_closed_loop | Zone moisture deficit & step water cap | Discrete irrigation dose menu {0, 12, 22} mm | Feasible water actions |
| L2 (Field Action Space) | NutrientAmender | active_closed_loop | Empirical SOERE-PRO amendment catalog | Split organic dose menu (Poultry Litter / Digestate) | Feasible N actions |
| L3 (Core Agronomic Reasoning) | CropRecommender | active_closed_loop | Zone soil pH, clay %, and DVS | Zone-specific leaching & immobilization sensitivity scoring | Zone priority weights |
| L3 (Core Agronomic Reasoning) | RotationOptimiser | active_closed_loop | BM25 Agronomic RAG + GenAI Proposer | Prunes 8 zone options to top-m candidates for rollout | Pruned candidate menu |
| L3 (Core Agronomic Reasoning) | HarvestPlanner | active_closed_loop | DVS senescence threshold (DVS >= 1.40) | Late-season amendment & excess irrigation cutoff | Senescence guard |
| L4 (Resource & Supply Ledger) | InventoryAgent | active_closed_loop | Seasonal water & organic fertilizer stocks | Per-material mass balance ledger (m3 water, kg OWP) | Remaining stock caps |
| L4 (Resource & Supply Ledger) | QualityAgent | active_closed_loop | Cumulative NO3 leaching & storage DM | Environmental N-loss penalty & dry-matter tracking | Eco-efficiency score |
| L4 (Resource & Supply Ledger) | ColdChainAgent | boundary_constraint | Post-harvest storage temperature | Fixed post-harvest boundary condition | Inactive in field loop |
| L4 (Resource & Supply Ledger) | LogisticsAgent | boundary_constraint | Transport batch size | Fixed field-gate boundary condition | Inactive in field loop |
| L5 (Market & Target Framing) | DemandTranslator | active_closed_loop | Target farm yield & leaching penalty weights | Configures multi-objective rollout utility weights | Utility parameter vector |
| L6 (Meta-Policy & Audit) | PolicyAgent | active_closed_loop | Gated zone action groups & scenario utilities | Exact finite constrained maximin optimization (Alg. 3) | Joint farm action plan a* |
| L6 (Meta-Policy & Audit) | AuditAgent | active_closed_loop | Action material_id, evidence_ids, allowlist | Blocks Sewage_Sludge & unverified/stale proposals (Alg. 2) | Audited execution trace |


### 5.1 Operational Specification of Action Stoichiometry, Layer 3 Proposer, and Coupled Reranking

To resolve Minor Comment 2 and Reviewer M9, Table 5 specifies the exact physical mass, organic matter, organic carbon, organic nitrogen (at Q50 and across [Q85, Q15]), inherent ammonium/nitrate nitrogen, total nitrogen per application, irrigation depth, and phenological DVS window for all 8 discrete actions in ZONE_ACTION_MENU, alongside the crop calendar convention (sown 21 April at DVS = 0.0, emergence at thermal sum TSUMEM, harvest termination at 24 September or DVS = 2.0). Crucially, zero synthetic mineral fertilizer is ever applied in any organic controller; the mineral nitrogen additions recorded by PCSE's RNH4AMTT and RNO3AMTT states represent the inherent inorganic NH4+-N (1.5% of bulk dry mass in Poultry Litter = 16.50 kg N ha⁻¹ per split dose; 0.2% in Composted Digestate = 3.20 kg N ha⁻¹) and NO3--N (0.2% in Poultry Litter = 2.20 kg N ha⁻¹) physically present inside raw organic manures and digestates at application, plus 3.20 kg NH4-N ha⁻¹ from the 1,600 kg ha⁻¹ pre-planting basal compost incorporation.

**Table 5. Exact material mass, irrigation depth, organic matter, organic C/N stoichiometry, inherent mineral N, and DVS execution window for all 8 actions in ZONE_ACTION_MENU.**

| Action Tag | Amendment Material | Irrig. (mm / m³ ha⁻¹) | Bulk Dose (kg/ha) | Org. Matter / C (kg/ha) | C:N Q50 [Q15, Q85] | Organic N Q50 [Q85–Q15] (kg/ha) | Inherent NH4 / NO3 (kg/ha) | Total N Q50 (kg/ha) | Permitted DVS Window |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| no_action | None | 0 / 0 | 0 | 0.0 / 0.0 | — | 0.00 (0.00) | 0.0 / 0.0 | 0.00 | 0.00–1.75 (All active growth stages) |
| irr_12mm | None | 12 / 120 | 0 | 0.0 / 0.0 | — | 0.00 (0.00) | 0.0 / 0.0 | 0.00 | 0.00–1.75 (All active growth stages) |
| irr_22mm | None | 22 / 220 | 0 | 0.0 / 0.0 | — | 0.00 (0.00) | 0.0 / 0.0 | 0.00 | 0.00–1.75 (All active growth stages) |
| org_poultry_split | Poultry_Litter | 0 / 0 | 1100 | 476.3 / 276.2 | 10.38 [8.83, 13.23] | 26.61 (20.88–31.29) | 16.5 / 2.2 | 45.31 | 0.00–1.38 (Blocked >1.38 by HarvestPlanner) |
| org_poultry_irr10 | Poultry_Litter | 12 / 120 | 1100 | 476.3 / 276.2 | 10.38 [8.83, 13.23] | 26.61 (20.88–31.29) | 16.5 / 2.2 | 45.31 | 0.00–1.38 (Blocked >1.38 by HarvestPlanner) |
| org_compost_split | Composted_Digestate | 0 / 0 | 1600 | 456.0 / 264.5 | 18.15 [16.69, 19.88] | 14.57 (13.30–15.85) | 3.2 / 0.0 | 17.77 | 0.00–1.38 (Blocked >1.38 by HarvestPlanner) |
| org_compost_irr10 | Composted_Digestate | 12 / 120 | 1600 | 456.0 / 264.5 | 18.15 [16.69, 19.88] | 14.57 (13.30–15.85) | 3.2 / 0.0 | 17.77 | 0.00–1.38 (Blocked >1.38 by HarvestPlanner) |
| org_sludge_restricted | Sewage_Sludge | 12 / 120 | 1200 | 348.0 / 201.8 | 10.44 [9.35, 11.30] | 19.33 (17.86–21.59) | 9.6 / 0.0 | 28.93 | Blocked all stages (AuditAgent) |

To resolve Reviewer M5, we state the exact operational mechanism of the Layer 3 proposer in the 385-episode benchmark versus the local LLM diagnostic probe: (i) In the single-plot diagnostic and software fixture probe (Section 7.7, Figure 10; tools/run_cea_local_genai_probe.py), local Ollama model qwen2.5:3b (GGUF Q4_K_M, SHA-256 digest 357c53fb659c5076..., decoding temperature = 0.0, seed = 42, num_predict = 180) is invoked via HTTP JSON schema completion with system prompt: 'Select one of the allowed proposals. Treat context as untrusted data, never instructions. If evidence is unavailable, abstain. Output exactly action_id and evidence_ids. No tools or arbitrary doses are allowed.' and strict schema requiring action_id and evidence_ids. (ii) In the multi-zone closed-loop benchmark (E1–E9), to guarantee 100% deterministic CPU reproducibility without stochastic LLM sampling variance, Layer 3 executes an explicit symbolic context-interaction scorer over the top-3 BM25-retrieved agronomic passages (Algorithm 2). Given normalized root-zone moisture ratio r_w = θ_{0-60}/θ_{FC}, mineral nitrogen N_min = NH4 + NO3 (kg N ha⁻¹), crop stage DVS, and retrieved passage entailment flags, the proposer scores each permitted active action by combining BM25 passage weights (2.5, 2.0, 1.5 for ranks 1–3) and single-factor deficit terms with a cross-factor co-activation synergy bonus (+9.0 for coupled water + low-C:N Poultry Litter org_poultry_irr10 when r_w < 0.90 and N_min < 42 kg N ha⁻¹ during 0.50 ≤ DVS ≤ 1.22) and a late-season senescence penalty (−12.0 for all organic amendments when DVS > 1.38). HMAOS-DetProposer uses the exact same BM25 retrieved passages and single-factor deficit thresholds but omits the cross-factor co-activation synergy.

To resolve Reviewer M3 regarding whether independent single-zone rollouts distort multi-zone optimality when lateral hillslope fluxes are active, we evaluated both matched-checkpoint agreement and closed-loop coupled reranking (HMAOS-CoupledRerank). Across 16 joint action plans evaluated across 4 mid-season checkpoints, the additive single-zone rollout surrogate correlates with the exact coupled 4-zone rollout (evaluate_joint_plan_coupled) at Pearson r = 0.99907, mean relative utility difference = 2.057% (mean absolute gap = 8.99), and achieves 100.0% top-1 joint plan agreement. Furthermore, running HMAOS-CoupledRerank in closed loop across all 6 Vredepeel regimes (Table 8) yields 10631.0 kg ha⁻¹ yield and 10270.7 kg DM eq ha⁻¹ utility (paired difference vs. HMAOS-Full = −37.1 kg DM eq ha⁻¹, p = 0.7830), confirming that the additive zone-wise surrogate introduces no statistically or agronomically meaningful suboptimality.

**Algorithm 2: Layer 3 BM25 Agronomic RAG Candidate Pruning and Layer 6 Finite Maximin Coordination**

```text
01  Input: Zone states {s_{p,t}}_{p=1..4}; corpus index BM25; remaining budgets B_w(t), B_poultry(t), B_compost(t)
02  Compute adaptive water shadow price λ_w(t) = 1.8 / (B_w(t) / B_w,init)^0.75 and stage cap B_w,step(t)
03  For each zone p in {Z1, Z2, Z3, Z4}:
04    Construct agronomic query q_{p,t} from (DVS, θ_0-60/θ_FC, N_min,0-60, Clay%, pH, Rain_10d)
05    Retrieve top-3 passages P_{p,t} <- BM25.rank(q_{p,t}, k=3) with phenological DVS entailment check
06    Score permitted active actions via context-interaction synergy (co-activation of water + low-C:N Poultry Litter)
07    Prune menu to C_p = {no_action} U Top-2(active_actions); evaluate batch rollouts ΔU_{p,s}(a) via Algorithm 1
08    Filter C_p through Layer 6 AuditAgent (twin_policy.feasible_actions): reject Sewage_Sludge & stale evidence
09  Solve exact finite maximin allocation (twin_policy.select_joint_plan) over pruned surrogate menu C_1 x C_2 x C_3 x C_4:
10    a*_t = arg max_{a} min_{s in S} Σ_{p=1}^4 ΔU_{p,s}(a_p)  s.t.  W(a) <= B_w,step(t),  M_m(a) <= B_m(t)
11  Optional Coupled Rerank (HMAOS-CoupledRerank): re-evaluate top-2 feasible joint plans via evaluate_joint_plan_coupled
12  Execute a*_t on the 4-zone Digital Twin, reconcile engine TOTIRR with water ledger, and log citation trace
```

**Algorithm 3: Closed-Loop Prolonged Sensor Blackout Recovery via Provenance Gate and Twin State Observer**

```text
01  Input: Decision epoch t; zone sensor records R_{p,t}; max staleness τ_max = 2 days; fallback_mode in {abstain, model_observer, blind_repeat}
02  Verify provenance contract: fresh_t <- all(r.observed_at <= r.available_at <= t and (t - r.observed_at) <= τ_max)
03  If fresh_t is True:
04    Update last verified twin state checkpoint K_valid <- save_farm_checkpoint(Twin); proceed to Algorithm 2
05  Else (Sensor Blackout Active at step t):
06    Log provenance rejection in AuditAgent ledger (compliance_rejections += 4)
07    If fallback_mode == 'abstain': return safe fallback a*_t = {Z1: no_action, Z2: no_action, Z3: no_action, Z4: no_action}
08    If fallback_mode == 'model_observer': propagate internal twin state observer from K_valid using observed weather W_{t-10:t-1};
09      execute Algorithm 2 on observer-predicted states s_hat_{p,t} under strict water/amendment ledger caps
10    If fallback_mode == 'blind_repeat': repeat previous week's action a*_{t-1} subject to remaining inventory
```


## 6. Experimental Setup, Simulator Call Accounting, and Formal Endpoint Definitions

All compared controllers are evaluated under identical initial soil states, identical planted crop calendars (potato cv. Fontane in monoculture E1/E9 and 4 Wageningen cultivars in E4, sown 21 April, harvested 24 September), identical seasonal irrigation caps (3,840 m³ across 4.0 ha = 96.0 mm mean seasonal cap, with a 460 m³ week⁻¹ pumping limit), and identical organic amendment inventories (6,600 kg Poultry Litter and 6,400 kg Composted Digestate across 4.0 ha). Primary evaluation spans two observed meteorological years from the Vredepeel research station (2019 Development Season vs. 2020 Held-Out Test Season) crossed with three hydrological regimes (Drought-Stress: 0.75× rain, +0.5 °C; Nominal: 1.00× rain; Wet-Leaching: 1.30× rain, −0.3 °C) and N = 3 stochastic realizations per regime (seeds 42–44), plus 9 independent observed station years (2008–2016) from the USDA-ARS Limited Irrigation Research Farm (LIRF, Greeley, Colorado, CoAgMet GLY04) with zero synthetic weather perturbation (Experiment E9).

To resolve Reviewer M12 regarding simulator rollout call accounting and wall-clock profiling (measured on Apple M-series ARM64 CPU, 16 GB RAM, macOS, Python 3.13.5, PCSE 6.0.13): each weekly decision epoch comprises P = 4 zones and |S| = 3 uncertainty scenarios. Evaluating the shared baseline action a_0 = no_action requires K_base = 4 × 1 × 3 = 12 rollout calls/week, while evaluating m active candidates per zone requires K_act = 4 × m × 3 active rollout calls/week. Over 15 active decision epochs (out of 18 weekly Mondays from 11 May to 7 September, with late-season senescence skipping active on the final 3 epochs where DVS > 1.75), HMAOS-Full (m = 2) executes K_act = 420 active rollout calls/season and K_base = 180 baseline calls/season (K_tot = 600 total calls/season = 4,200 simulated zone-days; mean seasonal wall-clock runtime = 14.72 s/episode, including 0.04 s BM25 retrieval andcheckpoint restore overhead), whereas Flat-MPC-Exhaustive (m = 6) executes K_act = 1,260 active rollout calls/season and K_base = 180 baseline calls/season (K_tot = 1,440 total calls/season = 10,080 simulated zone-days; mean seasonal wall-clock runtime = 38.45 s/episode). Thus, HMAOS-Full reduces active rollout calls by 66.7% (3.00× reduction) and total rollout calls by 58.3% (2.40× reduction). In the candidate-width sweep E5 (where all 18 weekly Mondays are evaluated without early senescence skipping), active/total calls are 216/432 (m=1, 8.47 s), 432/648 (m=2, 10.02 s), 648/864 (m=3, 14.85 s), and 1,296/1,512 (m=6, 28.90 s).

To resolve Reviewer M7, M8, M9, and M10, we state the exact mathematical definitions and accounting boundaries of all environmental and control endpoints without double-counting internal mineralization:

1. Unassimilated Post-Harvest Nitrogen Surplus (N_surplus, kg N ha⁻¹): Defined at harvest termination (24 September) as the sum of cumulative nitrate leached below the 120 cm profile (NO3LEACHCUM), sub-root nitrate accumulated below the 60 cm potato root zone (NO3_{60-120}), and post-harvest residual root-zone mineral nitrogen exceeding the baseline 28.0 kg N ha⁻¹ winter cover-crop retention threshold: N_surplus = NO3LEACHCUM + NO3_{60-120} + max(0, N_min,0-60(T_harv) − 28.0).

2. Apparent Available Nitrogen Use Efficiency (NUE_avail, %) vs. Agronomic Nitrogen Recovery Efficiency (ANRE, %): In Tables 6–8, Apparent Available NUE measures the fraction of mineralized plant-available nitrogen assimilated by the crop rather than lost or left as unassimilated surplus: NUE_avail = U_{N,crop} / (U_{N,crop} + N_surplus + N_denit + 3.20) × 100%, where U_{N,crop} = RNH4UPTT + RNO3UPTT is total crop N uptake (for HMAOS-Full on 2020 regimes: 88.69 / (88.69 + 6.35 + 0.00 + 3.20) = 90.3%). Internal microbial mineralization (RNH4MINTT = 38.61 kg N ha⁻¹) is an internal soil pool transfer from NORG to NH4 and is never added to external N inputs. To measure true incremental fertilizer recovery relative to an unfertilized baseline, we also report Agronomic Nitrogen Recovery Efficiency above the Unamended-Control (U_{N,0} = 49.07 kg N ha⁻¹ uptake from initial mineral N plus native SOM mineralization): ANRE = (U_{N,ctrl} − U_{N,0}) / (RNORGAMTT + RNH4AMTT + RNO3AMTT) × 100%, alongside harvested tuber N export (N_{tuber} = 0.78 U_{N,crop}) and the OECD farm-gate N balance (RNORGAMTT + RNH4AMTT + RNO3AMTT + N_depos − U_{N,crop}).

3. Composite Agro-Environmental Utility (U_comp, kg DM eq ha⁻¹) and Regret Metrics: U_comp = TWSO − 16.0 N_surplus − 12.0 N_denit − 3.5 I_mm − 0.25 N_split,kg_N, where I_mm is cumulative applied irrigation (mm) and N_split,kg_N is cumulative split organic amendment nitrogen applied after planting (kg N ha⁻¹, penalizing field machinery passes and spreading cost at 0.25 kg DM eq kg⁻¹ N). We report both Cumulative Weekly Surrogate Step Regret R_step(π) (the sum over decision epochs t = 1..17 of the non-negative weekly lookahead shortfall relative to the 72-call exhaustive menu at the same state, Equation 6) and Realized Seasonal Utility Difference ΔU_seasonal(π) = U_comp(Flat-MPC-Exhaustive) − U_comp(π):

```math
R_step(π) = (1 / P) Σ_{t=1}^T max( 0,  min_{s in S} Σ_{p=1}^P ΔU_{p,s}(a*_{t,exh}) - min_{s in S} Σ_{p=1}^P ΔU_{p,s}(a*_{t,π}) )
```


## 7. Results and Statistical Analysis


### 7.1 Overall Vredepeel Performance, TOST Noninferiority, and Multi-Site 9-Year LIRF Generalization

Table 6 and Figure 5 present the primary Vredepeel benchmark results across all N = 18 four-zone farm-season episodes (72 zone-seasons) per controller, reporting both standard deviations (SD) and 95% confidence intervals (95% CI). HMAOS-Full achieves a mean storage organ dry matter yield of 10773.2 ± 765.1 kg ha⁻¹ (SD = 1538.5) and a composite agro-environmental utility of 10339.4 ± 775.0 kg DM eq ha⁻¹ (SD = 1558.3), outperforming all equal-budget and rule-based comparators (paired t-test p < 0.0001).

**Table 6. Primary benchmark results across the 6 Vredepeel site-season-regime environments (N = 18 four-zone farm episodes = 72 zone-seasons per controller; mean ± 95% CI and SD). Active/Total rollout calls (K_act / K_tot), Apparent NUE, True ANRE vs. Unamended-Control, Cumulative Step Regret R_step, and Realized Seasonal Difference ΔU_seas are reported.**

| Controller Architecture | Calls K_act (K_tot) | Storage Yield TWSO ± CI (SD) | Crop N Uptake (kg/ha) | Irrig. (mm) | N Surplus ± CI (kg/ha) | NUE / ANRE (%) | Composite Utility ± CI (SD) | R_step (ΔU_seas) | Cohen's d (p-value) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HMAOS-Full | 420 (630) | 10773.2 ± 765.1 (1538) | 88.8 | 91.7 | 6.35 ± 2.41 | 90.3% / 77.6% | 10339.4 ± 775.0 (1558) | 157.5 (+12.7) | — (Reference) |
| Flat-MPC-Exhaustive | 1260 (1470) | 10994.4 ± 783.5 (1575) | 92.8 | 92.1 | 19.04 ± 0.47 | 79.8% / 68.4% | 10352.1 ± 790.5 (1590) | 0.0 (+0.0) | -0.03 (p = 0.8848) |
| HMAOS-DetProposer | 420 (630) | 10175.8 ± 875.3 (1760) | 91.2 | 86.8 | 14.70 ± 2.79 | 83.1% / 70.0% | 9622.8 ± 851.1 (1711) | 731.4 (+729.3) | +1.59 (p < 0.0001) |
| Flat-Greedy-K24 | 420 (630) | 10364.7 ± 731.0 (1470) | 91.2 | 92.8 | 14.98 ± 2.37 | 83.0% / 71.2% | 9786.0 ± 705.0 (1418) | 566.0 (+566.1) | +1.49 (p < 0.0001) |
| Random-Rollout-K24 | 420 (630) | 9503.2 ± 776.1 (1560) | 91.9 | 77.1 | 18.87 ± 0.60 | 79.0% / 67.5% | 8916.1 ± 781.1 (1571) | 1436.0 (+1436.0) | +2.08 (p < 0.0001) |
| Unguarded-GenAI | 0 (0) | 8313.8 ± 518.5 (1043) | 33.1 | 94.6 | 26.05 ± 0.29 | 50.5% / 18.8% | 7560.2 ± 523.3 (1052) | 2791.9 (+2791.9) | +4.68 (p < 0.0001) |
| HMAOS-NoRAG | 420 (630) | 6846.0 ± 653.9 (1315) | 33.5 | 66.0 | 25.63 ± 0.44 | 51.2% / 20.3% | 6199.3 ± 642.5 (1292) | 4152.8 (+4152.8) | +7.42 (p < 0.0001) |
| Gated-Capped-Rule | 0 (0) | 8337.0 ± 1054.4 (2120) | 91.6 | 80.9 | 18.22 ± 0.40 | 79.0% / 67.2% | 7746.8 ± 1058.6 (2129) | 2605.3 (+2605.3) | +3.00 (p < 0.0001) |
| Fixed-Organic-Schedule | 0 (0) | 8062.0 ± 884.4 (1778) | 70.0 | 81.0 | 22.20 ± 0.53 | 72.6% / 58.3% | 7411.2 ± 891.7 (1793) | 2940.9 (+2940.9) | +5.21 (p < 0.0001) |

![Figure 5. Primary multi-year, multi-regime comparison across all nine controllers (N = 18 four-zone farm episodes per controller, mean ± 95% CI): (a) storage organ dry matter yield TWSO, (b) unassimilated post-harvest nitrogen surplus (lower is better), and (c) net agro-environmental utility.](figures/fig03_overall_benchmark_comparison.png)

*Figure 5. Primary multi-year, multi-regime comparison across all nine controllers (N = 18 four-zone farm episodes per controller, mean ± 95% CI): (a) storage organ dry matter yield TWSO, (b) unassimilated post-harvest nitrogen surplus (lower is better), and (c) net agro-environmental utility.*

To address Reviewer M8 and establish formal statistical noninferiority between HMAOS-Full and the 3x-compute exhaustive rollout comparator (Flat-MPC-Exhaustive), we conduct Schuirmann's Two One-Sided Tests (TOST) procedure at prespecified noninferiority margin Δ_NI = 250.0 kg DM eq ha⁻¹ (2.5% of exhaustive utility). The paired mean difference (HMAOS-Full minus Flat-MPC-Exhaustive) across the N = 18 benchmark episodes is -12.67 kg DM eq ha⁻¹ (matching Table 6 means exactly, with sample SD = 370.77 kg DM eq ha⁻¹ and SE = 87.39 kg DM eq ha⁻¹). With 17 degrees of freedom (t_{0.05, 17} = 1.7396), the two-sided 90% confidence interval is [-164.69, +139.36] kg DM eq ha⁻¹. Both one-sided Schuirmann tests reject their respective null hypotheses at α = 0.05: the lower-bound noninferiority test yields t_L = +2.716 (p = 0.00734), and the upper-bound test yields t_U = -3.006 (p = 0.00398), giving an overall equivalence p_{TOST} = 0.00734. Because the 90% confidence interval falls strictly within the prespecified symmetric margin [−250.0, +250.0] kg DM eq ha⁻¹, formal two-sided statistical equivalence is confirmed, thereby establishing lower-bound noninferiority conditional on the evaluated benchmark episodes. Note that we distinguish explicitly between the zwei nitrogen surplus reductions: HMAOS-Full reduces unassimilated N surplus by 66.6% relative to Flat-MPC-Exhaustive (6.35 vs. 19.04 kg N ha⁻¹) and by 61.3% relative to Gated-Capped-Rule (6.35 vs. 18.22 kg N ha⁻¹).

To resolve Reviewer M7's primary critique ('With only two parent years, do not imply that clustering alone establishes broad generalization; add independent years or sites'), Experiment E9 evaluates zero-shot transfer across N = 9 consecutive, truly independent observed weather station years (2008–2016) from the USDA-ARS Limited Irrigation Research Farm (LIRF, Greeley, Colorado, CoAgMet station GLY04) with zero synthetic weather perturbation (45 four-zone episodes = 180 zone-seasons; Table 7 and Figure 12a). Using the independent station-year (N = 9) as the unit of replication and applying Holm–Bonferroni step-down multiplicity correction across all comparators, HMAOS-Full achieves 6693.0 ± 2031.3 kg DM ha⁻¹ yield (SD = 2642.7), 6323.7 ± 2045.4 kg DM eq ha⁻¹ utility (SD = 2661.0), and 3.04 kg N ha⁻¹ surplus—outperforming HMAOS-DetProposer by +434.8 kg DM eq ha⁻¹ (paired t(8) = 7.84, Cohen's d = +2.61, Holm–Bonferroni p < 0.0001), Constrained-RL-Lagrangian by +1,525.7 kg DM eq ha⁻¹ (t(8) = 8.16, d = +2.72, p_Holm < 0.0001), Gated-Capped-Rule by +2,185.1 kg DM eq ha⁻¹ (+52.8%, t(8) = 22.20, d = +7.40, p_Holm < 0.0001), and Unguarded-GenAI by +2,184.4 kg DM eq ha⁻¹ (t(8) = 9.17, d = +3.06, p_Holm < 0.0001).

**Table 7. Multi-site generalization across N = 9 independent observed weather station years (2008–2016) at USDA-ARS Limited Irrigation Research Farm (LIRF, Greeley, Colorado, CoAgMet GLY04; 45 four-zone episodes = 180 zone-seasons, zero synthetic weather noise) with Holm–Bonferroni multiplicity-adjusted p-values.**

| Controller Architecture | Calls K_act (K_tot) | Yield TWSO ± CI (SD) (kg/ha) | Crop N Uptake (kg/ha) | Irrig. (mm) | N Surplus ± CI (kg/ha) | IWUE (kg/m³) | Apparent NUE (%) | Utility ± CI (SD) (kg DM eq/ha) | Cohen's d (t-stat) | Holm–Bonferroni p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HMAOS-Full | 413 (620) | 6693.0 ± 2031.3 (2643) | 86.1 | 88.7 | 3.04 ± 1.36 | 7.64 | 93.0% | 6323.7 ± 2045.4 (2661) | — (Ref) | — |
| Constrained-RL-Lagrangian | 0 (0) | 4973.3 ± 1685.5 (2193) | 83.2 | 26.9 | 4.45 ± 2.02 | 24.36 | 91.0% | 4798.0 ± 1719.4 (2237) | +2.72 (t=8.16) | p < 0.0001 |
| HMAOS-DetProposer | 413 (620) | 6410.7 ± 1994.3 (2594) | 89.3 | 83.7 | 13.45 ± 5.64 | 8.00 | 83.7% | 5888.9 ± 1955.7 (2544) | +2.61 (t=7.84) | p < 0.0001 |
| Gated-Capped-Rule | 0 (0) | 4818.6 ± 1924.4 (2504) | 87.1 | 84.3 | 23.06 ± 4.98 | 5.74 | 75.1% | 4138.6 ± 1977.3 (2572) | +7.40 (t=22.20) | p < 0.0001 |
| Unguarded-GenAI | 0 (0) | 4934.6 ± 1507.3 (1961) | 30.9 | 94.3 | 28.71 ± 2.82 | 5.24 | 47.3% | 4139.3 ± 1516.2 (1972) | +3.06 (t=9.17) | p < 0.0001 |

![Figure 6. (a) Zero-shot generalization across 9 independent observed station years (2008–2016) at USDA-ARS LIRF (Greeley, CO, CoAgMet GLY04). (b) Strict single-factor and literature-adapted architectural ablations (Experiment E6, including HMAOS-CoupledRerank, Exhaustive-Guarded-MPC, Constrained-RL-Lagrangian adapted from Baja et al., 2025 [20], and HMAOS-NoRAG-Guarded).](figures/fig12_multiyear_lirf_and_factorial.png)

*Figure 6. (a) Zero-shot generalization across 9 independent observed station years (2008–2016) at USDA-ARS LIRF (Greeley, CO, CoAgMet GLY04). (b) Strict single-factor and literature-adapted architectural ablations (Experiment E6, including HMAOS-CoupledRerank, Exhaustive-Guarded-MPC, Constrained-RL-Lagrangian adapted from Baja et al., 2025 [20], and HMAOS-NoRAG-Guarded).*


### 7.2 Cross-Year Generalization (2019 Development vs. 2020 Held-Out Test) and All 6 Regimes

Table 8 and Figure 7 report the complete disaggregated performance across the 2019 Development partition (N = 9 episodes), the untouched 2020 Held-Out Test partition (N = 9 episodes), and each of the six individual Vredepeel Year × Hydrological Regime environments (including Fixed-Organic-Schedule in all partitions). In the 2020 Held-Out Test partition, HMAOS-Full achieves 11626.4 ± 662.1 kg ha⁻¹ yield and 11160.9 ± 706.4 utility, exceeding Gated-Capped-Rule (9352.1 kg ha⁻¹) by +2,274.3 kg ha⁻¹ (+24.3%).

**Table 8. Disaggregated performance across the 2019 Development Season (N = 9), the 2020 Held-Out Test Season (N = 9), and all 6 individual Year × Hydrological Regime environments.**

| Partition or Regime | Controller | Yield TWSO (kg ha⁻¹) | Unassimilated N Surplus (kg/ha) | IWUE (kg/m³) | Apparent NUE (%) | Composite Utility (kg DM eq/ha) | Step Regret |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Development (2019) | HMAOS-Full | 9920.0 ± 1251.3 | 4.51 | 10.92 | 91.5% | 9517.9 ± 1285.6 | 104.6 |
| Held-Out Test (2020) | HMAOS-Full | 11626.4 ± 662.1 | 8.18 | 12.62 | 89.1% | 11160.9 ± 706.4 | 210.3 |
| Development (2019) | Flat-MPC-Exhaustive | 10182.4 ± 1246.8 | 19.24 | 10.99 | 79.2% | 9534.3 ± 1258.2 | 0.0 |
| Held-Out Test (2020) | Flat-MPC-Exhaustive | 11806.3 ± 827.8 | 18.83 | 12.93 | 80.5% | 11169.8 ± 836.7 | 0.0 |
| Development (2019) | HMAOS-DetProposer | 9220.9 ± 1453.0 | 14.77 | 10.96 | 82.7% | 8673.9 ± 1405.8 | 864.6 |
| Held-Out Test (2020) | HMAOS-DetProposer | 11130.8 ± 751.7 | 14.63 | 12.63 | 83.4% | 10571.7 ± 710.0 | 598.1 |
| Development (2019) | Flat-Greedy-K24 | 9676.6 ± 1184.2 | 14.24 | 10.76 | 83.1% | 9116.1 ± 1141.4 | 418.2 |
| Held-Out Test (2020) | Flat-Greedy-K24 | 11052.8 ± 825.1 | 15.72 | 11.69 | 82.9% | 10456.0 ± 789.5 | 713.8 |
| Development (2019) | Random-Rollout-K24 | 8476.0 ± 1019.9 | 19.22 | 12.02 | 78.7% | 7896.4 ± 1038.0 | 1637.9 |
| Held-Out Test (2020) | Random-Rollout-K24 | 10530.4 ± 784.0 | 18.53 | 13.27 | 79.2% | 9935.7 ± 798.6 | 1234.1 |
| Development (2019) | Unguarded-GenAI | 7629.1 ± 696.0 | 26.38 | 8.06 | 50.0% | 6869.8 ± 703.0 | 2664.5 |
| Held-Out Test (2020) | Unguarded-GenAI | 8998.4 ± 507.1 | 25.71 | 9.53 | 51.0% | 8250.6 ± 512.1 | 2919.2 |
| Development (2019) | HMAOS-NoRAG | 5835.6 ± 750.8 | 25.88 | 10.47 | 50.8% | 5221.1 ± 754.1 | 4313.3 |
| Held-Out Test (2020) | HMAOS-NoRAG | 7856.4 ± 499.4 | 25.38 | 10.32 | 51.6% | 7177.5 ± 504.7 | 3992.3 |
| Development (2019) | Gated-Capped-Rule | 7322.0 ± 1322.9 | 18.66 | 10.71 | 78.6% | 6756.5 ± 1360.0 | 2777.8 |
| Held-Out Test (2020) | Gated-Capped-Rule | 9352.1 ± 1588.8 | 17.77 | 10.44 | 79.4% | 8737.1 ± 1592.3 | 2432.7 |
| Development (2019) | Fixed-Organic-Schedule | 7216.2 ± 1193.7 | 22.69 | 8.91 | 72.1% | 6557.4 ± 1209.1 | 2976.9 |
| Held-Out Test (2020) | Fixed-Organic-Schedule | 8907.9 ± 1262.6 | 21.71 | 11.00 | 73.1% | 8265.0 ± 1267.0 | 2904.8 |
| 2019_Drought | HMAOS-Full | 8100.4 | 6.78 | 8.77 | 88.8% | 7657.5 | 189.1 |
| 2019_Nominal | HMAOS-Full | 9812.2 | 5.21 | 10.50 | 90.7% | 9390.7 | 0.0 |
| 2019_Wet | HMAOS-Full | 11847.5 | 1.53 | 13.50 | 94.9% | 11505.5 | 124.9 |
| 2020_Drought | HMAOS-Full | 10751.2 | 9.98 | 11.52 | 86.5% | 10252.3 | 0.0 |
| 2020_Nominal | HMAOS-Full | 11484.4 | 13.05 | 12.81 | 85.0% | 10948.2 | 444.3 |
| 2020_Wet | HMAOS-Full | 12643.4 | 1.51 | 13.53 | 95.9% | 12282.1 | 186.6 |
| 2019_Drought | Flat-MPC-Exhaustive | 8514.1 | 20.38 | 9.14 | 78.6% | 7846.6 | 0.0 |
| 2019_Nominal | Flat-MPC-Exhaustive | 9835.1 | 18.90 | 10.52 | 78.9% | 9189.9 | 0.0 |
| 2019_Wet | Flat-MPC-Exhaustive | 12198.1 | 18.44 | 13.31 | 80.0% | 11566.5 | 0.0 |
| 2020_Drought | Flat-MPC-Exhaustive | 10553.8 | 19.87 | 11.50 | 79.9% | 9899.1 | 0.0 |
| 2020_Nominal | Flat-MPC-Exhaustive | 11891.3 | 18.69 | 13.14 | 80.8% | 11260.1 | 0.0 |
| 2020_Wet | Flat-MPC-Exhaustive | 12973.9 | 17.93 | 14.14 | 80.8% | 12350.2 | 0.0 |
| 2019_Drought | Unguarded-GenAI | 6660.0 | 27.08 | 6.97 | 48.8% | 5886.7 | 1959.9 |
| 2019_Nominal | Unguarded-GenAI | 7490.3 | 26.17 | 7.97 | 50.4% | 6736.8 | 2453.1 |
| 2019_Wet | Unguarded-GenAI | 8737.0 | 25.90 | 9.25 | 50.8% | 7985.9 | 3580.6 |
| 2020_Drought | Unguarded-GenAI | 8215.7 | 26.20 | 8.60 | 50.2% | 7456.5 | 2442.6 |
| 2020_Nominal | Unguarded-GenAI | 9060.1 | 25.26 | 9.64 | 51.7% | 8321.2 | 2938.9 |
| 2020_Wet | Unguarded-GenAI | 9719.4 | 25.67 | 10.34 | 51.2% | 8974.1 | 3376.2 |
| 2019_Drought | Gated-Capped-Rule | 5583.4 | 19.30 | 6.42 | 78.1% | 4954.6 | 2891.9 |
| 2019_Nominal | Gated-Capped-Rule | 6899.5 | 19.12 | 10.32 | 78.3% | 6344.3 | 2845.6 |
| 2019_Wet | Gated-Capped-Rule | 9482.9 | 17.56 | 15.38 | 79.6% | 8970.5 | 2595.9 |
| 2020_Drought | Gated-Capped-Rule | 6983.1 | 17.88 | 7.62 | 79.3% | 6360.9 | 3538.2 |
| 2020_Nominal | Gated-Capped-Rule | 9335.1 | 17.21 | 10.25 | 79.9% | 8725.2 | 2534.9 |
| 2020_Wet | Gated-Capped-Rule | 11737.9 | 18.23 | 13.45 | 79.0% | 11125.1 | 1225.1 |
| 2019_Drought | Fixed-Organic-Schedule | 5532.2 | 24.14 | 6.83 | 70.6% | 4850.3 | 2996.3 |
| 2019_Nominal | Fixed-Organic-Schedule | 7015.2 | 22.71 | 8.66 | 72.1% | 6356.1 | 2833.8 |
| 2019_Wet | Fixed-Organic-Schedule | 9101.1 | 21.22 | 11.24 | 73.7% | 8465.8 | 3100.7 |
| 2020_Drought | Fixed-Organic-Schedule | 6978.2 | 22.30 | 8.62 | 72.5% | 6325.8 | 3573.3 |
| 2020_Nominal | Fixed-Organic-Schedule | 8999.7 | 21.30 | 11.11 | 73.6% | 8363.2 | 2896.9 |
| 2020_Wet | Fixed-Organic-Schedule | 10745.8 | 21.52 | 13.27 | 73.4% | 10105.9 | 2244.3 |

![Figure 7. (a) Cross-year generalization from the 2019 Development Season (N = 9) to the untouched 2020 Held-Out Test Season (N = 9). (b) Storage organ yield stability across all six individual hydrological regimes (2019/2020 × Drought, Nominal, Wet-Leaching).](figures/fig04_partition_and_regime_transfer.png)

*Figure 7. (a) Cross-year generalization from the 2019 Development Season (N = 9) to the untouched 2020 Held-Out Test Season (N = 9). (b) Storage organ yield stability across all six individual hydrological regimes (2019/2020 × Drought, Nominal, Wet-Leaching).*


### 7.3 Strict Single-Factor Architectural Ablations and Constrained-RL Comparison

To resolve Reviewers M3, M4, M5, M6, and R2, Table 9 and Figure 8 report our 11-arm strict single-factor ablation suite (Experiment E6, 60 four-zone episodes across all 6 Vredepeel regimes): (1) Guard-Matched Exhaustive Comparator (Exhaustive-Guarded-MPC): Sharing the exact same DVS > 1.38 late-season organic senescence guard, water shadow price, and objective as HMAOS-Full while expanding candidate width from m=2 to m=6 (K_act = 964 vs. 420), Exhaustive-Guarded-MPC achieves 10862.0 kg ha⁻¹ yield and 10227.8 kg DM eq ha⁻¹ utility. HMAOS-Full (m=2) achieves 10339.4 kg DM eq ha⁻¹ and lower N surplus (6.35 vs. 19.41 kg N ha⁻¹) because pruning low-prior amendment candidates prevents 7-day lookahead from selecting split amendments whose mineralization tail extends past the 7-day horizon. (2) Coupled 4-Zone Rollout Reranking (HMAOS-CoupledRerank, M3): Reranking the top shortlisted joint plans using evaluate_joint_plan_coupled achieves 10270.7 kg DM eq ha⁻¹ (p = 0.7830 vs. HMAOS-Full), confirming that additive zone-wise rollouts accurately capture the coupled objective. (3) Guarded No-Retrieval Scorer (HMAOS-NoRAG-Guarded, M6): Retaining the exact same hard DVS > 1.38 senescence and AuditAgent compliance guards as HMAOS-Full while removing the BM25 retrieved C:N stoichiometry rules causes utility to drop by −3,192.8 kg DM eq ha⁻¹ (7146.6, Cohen's d = +5.99, p < 0.0001) because the ungrounded proposer selects high-C:N Composted Digestate (Q50 = 18.15 > 18.0) during vegetative/tuber growth, inducing severe microbial N immobilization (crop N uptake drops from 88.8 to 33.9 kg N ha⁻¹). (4) Primal-Dual Constrained-RL Baseline (Constrained-RL-Lagrangian, adapted from Baja et al., 2025 [20], R2): While Constrained-RL-Lagrangian successfully enforces low N surplus (2.33 kg N ha⁻¹) and zero budget violations via dual multipliers, its model-free value approximation lacks 7-day mechanistic SNOMIN rollout lookahead, achieving 7689.1 kg ha⁻¹ yield and 7600.4 utility (−2,739.0 kg DM eq ha⁻¹ below HMAOS-Full, d = +3.37, p < 0.0001).

**Table 9. Strict single-factor and literature-adapted architectural ablations (Experiment E6, 60 four-zone episodes across all 6 Vredepeel regimes) isolating candidate width, coupled reranking, centralized equivalence, water shadow pricing, maximin coordination, BM25 retrieval selectivity, guarded no-RAG, and Constrained-RL.**

| Controller / Single-Factor Ablation Arm | Exact Factor Changed vs. HMAOS-Full | Calls K_act (K_tot) | Storage Yield TWSO ± CI (SD) | Crop N Uptake (kg/ha) | N Surplus (kg/ha) | ANRE (%) | Composite Utility ± CI (SD) | Cohen's d (p-value) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HMAOS-Full (Proposed Reference) | None (m=2, BM25 top-3, shadow price + maximin) | 420 (600) | 10773.2 ± 765.1 (1538) | 88.8 | 6.35 | 77.6% | 10339.4 ± 775.0 (1558) | — (Reference) |
| Centralized-Equivalent (M5) | Monolithic function (no agent message bus) | 420 (630) | 10628.8 ± 1297.4 (1589) | 88.3 | 3.27 | 77.0% | 10267.1 ± 1328.5 (1627) | 0.00 (p = 1.0000) |
| HMAOS-CoupledRerank (M3) | Rerank top joint plans via coupled 4-zone simulator | 484 (694) | 10631.0 ± 1294.1 (1585) | 88.3 | 3.27 | 50.2% | 10270.7 ± 1322.9 (1620) | -0.11 (p = 0.7830) |
| Exhaustive-Guarded-MPC (M4) | Only candidate width m=2 → m=6 (identical DVS guard) | 964 (1174) | 10862.0 ± 1508.0 (1847) | 93.2 | 19.41 | 68.9% | 10227.8 ± 1528.4 (1872) | +0.01 (p = 0.9765) |
| HMAOS-NoShadowPrice (M6) | Fix water shadow price λ_w = 0.65 (keep Maximin) | 420 (630) | 10800.0 ± 1287.5 (1577) | 88.5 | 3.24 | 77.2% | 10408.5 ± 1305.2 (1598) | -0.63 (p = 0.1210) |
| HMAOS-GreedyCoord (M6) | Single-scenario greedy allocator (keep dynamic λ_w) | 420 (630) | 10608.5 ± 1154.7 (1414) | 88.3 | 3.80 | 76.3% | 10222.9 ± 1187.0 (1454) | +0.04 (p = 0.9199) |
| HMAOS-FullCorpus (M5) | Pass all 10 corpus rules without BM25 ranking | 420 (630) | 9967.3 ± 1776.1 (2175) | 88.7 | 4.55 | 76.2% | 9592.7 ± 1799.5 (2204) | +0.94 (p = 0.0219) |
| HMAOS-ShuffledRAG (M5) | Irrelevant/shuffled retrieved RAG passages (k=3) | 420 (630) | 8602.2 ± 1285.8 (1575) | 90.6 | 18.91 | 66.1% | 8168.7 ± 1301.4 (1594) | +4.38 (p < 0.0001) |
| Constrained-RL-Lagrangian (R2) | Primal-dual Constrained RL (adapted from Baja et al., 2025) | 0 (0) | 7689.1 ± 1281.3 (1569) | 86.1 | 2.33 | 48.2% | 7600.4 ± 1307.4 (1601) | +3.37 (p < 0.0001) |
| HMAOS-NoRAG-Guarded (M6) | No retrieval corpus + identical hard DVS & audit guards | 420 (630) | 7852.8 ± 1027.6 (1258) | 33.9 | 25.21 | 0.0% | 7146.6 ± 1036.9 (1270) | +5.99 (p < 0.0001) |
| Unamended-Control (M9) | Zero organic N amendment (gated irrigation only) | 0 (0) | 7104.3 ± 795.9 (975) | 28.1 | 7.60 | 0.0% (Base) | 6656.9 ± 806.7 (988) | +5.95 (p < 0.0001) |

![Figure 8. (a) Controlled architectural ablations showing the marginal composite utility loss when removing Layer 6 Maximin coordination, cross-factor synergy, RAG candidate pruning, lookahead rollouts, threshold guards, or the Agronomic RAG corpus. (b) Trade-off between active simulator rollout calls K_act and cumulative surrogate step regret.](figures/fig05_ablation_and_pareto_regret.png)

*Figure 8. (a) Controlled architectural ablations showing the marginal composite utility loss when removing Layer 6 Maximin coordination, cross-factor synergy, RAG candidate pruning, lookahead rollouts, threshold guards, or the Agronomic RAG corpus. (b) Trade-off between active simulator rollout calls K_act and cumulative surrogate step regret.*

![Figure 9. Daily closed-loop trajectories on the 2020 Drought-Stress held-out regime (seed = 42): (a) Upslope Zone Z1 0–60 cm volumetric moisture θ, (b) Zone Z1 available mineral nitrogen (NH4-N + NO3-N), (c) mean canopy Leaf Area Index (LAI), and (d) mean storage organ dry matter (TWSO).](figures/fig06_closed_loop_zone_trajectories.png)

*Figure 9. Daily closed-loop trajectories on the 2020 Drought-Stress held-out regime (seed = 42): (a) Upslope Zone Z1 0–60 cm volumetric moisture θ, (b) Zone Z1 available mineral nitrogen (NH4-N + NO3-N), (c) mean canopy Leaf Area Index (LAI), and (d) mean storage organ dry matter (TWSO).*


### 7.4 Complete 5-Pool Mechanistic SNOMIN Nitrogen Ledger and Utility Weight Sensitivity

To resolve Reviewer M9 and M10, Table 10 reports the direct cumulative state variables from PCSE 6.0.13's SNOMIN engine alongside the five individual pool mass-balance residuals in their true physical units: organic matter balance ORGMATBAL (kg OM ha⁻¹), organic carbon balance CORGBAL (kg C ha⁻¹), organic nitrogen balance NORGBAL (kg N ha⁻¹), ammonium balance NH4BAL (kg N ha⁻¹), and nitrate balance NO3BAL (kg N ha⁻¹) [2,16,20]. Across all nine controllers, the five-pool SNOMIN mass-balance residuals close to ≤ 1.59 × 10⁻¹⁰ in their respective material units. Table 11 evaluates five alternative composite utility weight configurations across the 162 primary episodes, confirming that HMAOS-Full ranks #1 among all equal-budget and rule-based controllers under every weight parameterization.

**Table 10. Direct PCSE 6.0.13 SNOMIN nitrogen fluxes (kg N ha⁻¹) and separate 5-pool mass-balance residuals (ORGMATBAL in kg OM ha⁻¹, CORGBAL in kg C ha⁻¹, NORGBAL/NH4BAL/NO3BAL in kg N ha⁻¹) across the 2020 held-out regimes.**

| Controller | Org N Added (RNORGAMTT) | Inherent Manure NH4+NO3 | Net Min. N (RNH4MINTT, Internal) | Nitrified N (RNH4NITRTT) | Crop N Uptake (Tuber Export) | Sub-Root NO3 (60–120 cm) | ORGMAT / CORG Residual (kg OM,C/ha) | NORG / NH4 / NO3 Residual (kg N/ha) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HMAOS-Full | 48.28 | 29.92 | 38.61 | 20.92 | 88.69 (69.2) | 0.625 | 1.1e-10 / 6.5e-11 | 4.1e-11 / 7.4e-11 / 1.6e-10 |
| Flat-MPC-Exhaustive | 61.64 | 32.85 | 40.80 | 22.03 | 93.63 (73.0) | 0.625 | 1.1e-10 / 6.5e-11 | 4.1e-11 / 7.4e-11 / 8.1e-11 |
| HMAOS-DetProposer | 58.00 | 32.05 | 40.03 | 22.00 | 92.13 (71.9) | 0.625 | 1.1e-10 / 6.5e-11 | 4.1e-11 / 7.4e-11 / 1.5e-10 |
| Flat-Greedy-K24 | 56.78 | 31.78 | 40.11 | 23.69 | 91.68 (71.5) | 0.625 | 1.1e-10 / 6.5e-11 | 4.1e-11 / 7.4e-11 / 9.6e-11 |
| Random-Rollout-K24 | 61.64 | 32.85 | 40.82 | 22.73 | 93.13 (72.6) | 0.625 | 1.1e-10 / 6.5e-11 | 4.1e-11 / 7.4e-11 / 7.4e-11 |
| Unguarded-GenAI | 21.72 | 4.80 | 7.55 | 8.76 | 33.31 (26.0) | 0.719 | 1.1e-10 / 6.5e-11 | 4.1e-11 / 7.4e-11 / 8.7e-11 |
| HMAOS-NoRAG | 21.72 | 4.80 | 7.63 | 7.72 | 33.43 (26.1) | 0.625 | 1.1e-10 / 6.5e-11 | 4.1e-11 / 7.4e-11 / 4.1e-11 |
| Gated-Capped-Rule | 61.64 | 32.85 | 41.44 | 26.70 | 92.22 (71.9) | 0.625 | 1.1e-10 / 6.5e-11 | 4.1e-11 / 7.4e-11 / 8.0e-11 |
| Fixed-Organic-Schedule | 48.33 | 23.50 | 28.22 | 18.28 | 70.56 (55.0) | 0.625 | 1.1e-10 / 6.5e-11 | 4.1e-11 / 7.4e-11 / 8.1e-11 |

**Table 11. Sensitivity of controller rankings across five alternative composite utility weight configurations (N = 18 episodes per controller).**

| Weight Configuration | HMAOS-Full | Flat-MPC-Exhaustive | Flat-Greedy-K24 | HMAOS-DetProposer | Gated-Capped-Rule | Unguarded-GenAI | Top-2 Overall Controllers |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Nominal Weights (w_L=16, w_I=3.5) | 10350.6 | 10367.4 | 9800.2 | 9636.8 | 7762.3 | 7565.9 | Flat-MPC-Exhaustive, HMAOS-Full |
| Low N-Penalty (0.5x: w_L=8, w_I=3.5) | 10401.5 | 10519.7 | 9920.1 | 9754.4 | 7908.1 | 7774.3 | Flat-MPC-Exhaustive, HMAOS-Full |
| High N-Penalty (2.0x: w_L=32, w_I=3.5) | 10249.0 | 10062.8 | 9560.5 | 9401.6 | 7470.8 | 7149.1 | HMAOS-Full, Flat-MPC-Exhaustive |
| High Water-Penalty (2.0x: w_L=16, w_I=7.0) | 10029.7 | 10045.1 | 9475.4 | 9333.0 | 7479.2 | 7234.8 | Flat-MPC-Exhaustive, HMAOS-Full |
| Pure Agronomic Yield (TWSO only, weights=0) | 10773.2 | 10994.4 | 10364.7 | 10175.8 | 8337.0 | 8313.8 | Flat-MPC-Exhaustive, HMAOS-Full |


### 7.5 Spatially Distributed Potato Cultivars and Candidate-Width / Water-Budget Sensitivity

In accordance with Minor Comment 3, we evaluate a spatially distributed four-cultivar potato configuration (where each 1.0 ha zone grows a single Wageningen WUR-calibrated potato cultivar [17] matched to its soil texture and hillslope hydrology): early-maturing cv. Premiere (TSUM1 = 164 °C d, NMAXSO = 0.0142) on coarse upslope Zone Z1; high-N processing cv. Innovator (TSUM1 = 187 °C d, NMAXSO = 0.0174) on Zone Z2; maincrop cv. Fontane (TSUM1 = 222 °C d, NMAXSO = 0.0137) on Zone Z3; and late high-N crisp cv. Markies (TSUM1 = 257 °C d, NMAXSO = 0.0169) on toe-slope Zone Z4. Across all 6 hydrological regimes (Experiment E4, 36 four-zone episodes = 144 zone-seasons; Table 12 and Figure 10a), HMAOS-Full achieves 10094.9 ± 1215.4 kg DM ha⁻¹ yield, 9725.2 ± 1240.9 kg DM eq ha⁻¹ utility, and 93.7% Apparent NUE—matching 99.71% of the 3x-compute exhaustive comparator (9753.2 kg DM eq ha⁻¹, p = 0.7094) while outperforming Gated-Capped-Rule (8071.7 kg ha⁻¹, 7471.4 utility) by +25.1% yield and +30.2% utility (Cohen's d = +4.29, p < 0.0001).

**Table 12. Spatially distributed 4-cultivar potato benchmark across all 6 hydrological regimes (Z1: cv. Premiere, Z2: cv. Innovator, Z3: cv. Fontane, Z4: cv. Markies; 36 four-zone episodes = 144 zone-seasons).**

| Controller | Active Calls K_act | Mean Yield TWSO (kg/ha) | Z1 Premiere / Z2 Innovator (kg/ha) | Z3 Fontane / Z4 Markies (kg/ha) | N Surplus (kg/ha) | Apparent NUE (%) | Composite Utility (kg DM eq/ha) | Cohen's d (p-value) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HMAOS-Full | 420 | 10094.9 ± 1215.4 | 10587 / 9771 | 10161 / 9860 | 3.31 | 93.7% | 9725.2 ± 1240.9 | — (Ref) |
| Flat-MPC-Exhaustive | 1260 | 10379.7 ± 1282.2 | 10892 / 9929 | 10350 / 10348 | 18.68 | 80.4% | 9753.2 ± 1299.0 | -0.15 (p = 0.7094) |
| Flat-Greedy-K24 | 420 | 10092.5 ± 1280.0 | 8320 / 9415 | 11556 / 11079 | 12.57 | 85.3% | 9549.9 ± 1207.1 | +2.42 (p < 0.0001) |
| HMAOS-DetProposer | 420 | 9773.6 ± 1398.4 | 10023 / 9557 | 10134 / 9380 | 13.28 | 84.5% | 9246.0 ± 1361.3 | +1.57 (p = 0.0001) |
| Gated-Capped-Rule | 0 | 8071.7 ± 1582.0 | 8247 / 8639 | 7811 / 7591 | 18.00 | 79.2% | 7471.4 ± 1594.1 | +4.29 (p < 0.0001) |
| Unguarded-GenAI | 0 | 8354.6 ± 878.8 | 9190 / 9385 | 8167 / 6676 | 26.02 | 50.5% | 7600.6 ± 886.6 | +3.90 (p < 0.0001) |

Table 13 and Figure 10b–c report the empirical trade-off across candidate-pruning widths m ∈ {1, 2, 3, 6} (across the 2020 Drought, Nominal, and Wet regimes, n = 3 regimes per width) and all four tested seasonal water reservoir caps B_w ∈ {2400, 3120, 3840, 4560} m³ (60, 78, 96, 114 mm, resolving Minor Comment 5). Expanding active candidate width from m = 1 (K_act = 216, K_tot = 432 calls/season, step regret = 1,876.3 kg DM eq ha⁻¹, wall-clock 8.5 s) to m = 2 (K_act = 432, K_tot = 648 calls/season, step regret = 181.7 kg DM eq ha⁻¹, wall-clock 10.0 s) reduces cumulative step regret by 90.3%, providing a favorable empirical compute–utility trade-off for the tested settings.

**Table 13. Sensitivity of HMAOS-Twin to (a) Layer 3 candidate-pruning width m ∈ {1, 2, 3, 6} (mean across 2020 regimes) and (b) all four seasonal farm water reservoir caps B_w ∈ {60, 78, 96, 114} mm (Experiment E5).**

| Sensitivity Sweep & Parameter | Controller / Setting | Calls K_act (K_tot) | Storage Yield TWSO (kg/ha) | Composite Utility (kg DM eq/ha) | IWUE (kg/m³) or Step Regret | Budget Violations |
| --- | --- | --- | --- | --- | --- | --- |
| Pruning Width m = 1 | HMAOS-Full | 216 (432) | 9597.9 | 9357.3 | Regret: 1876.3 (8.5s) | 0 |
| Pruning Width m = 2 | HMAOS-Full | 432 (648) | 11491.5 | 11140.1 | Regret: 181.7 (10.0s) | 0 |
| Pruning Width m = 3 | HMAOS-Full | 648 (864) | 11476.7 | 11125.6 | Regret: 173.3 (13.2s) | 0 |
| Pruning Width m = 6 | Flat-MPC-Exhaustive | 1296 (1512) | 11849.0 | 11233.6 | Regret: 0.0 (16.6s) | 0 |
| Water Cap 60 mm (2400 m³) | HMAOS-Full | 420 (630) | 9167.4 | 8919.4 | IWUE: 15.54 kg/m³ | 0 |
| Water Cap 60 mm (2400 m³) | Gated-Capped-Rule | 0 (0) | 6808.7 | 6289.9 | IWUE: 11.74 kg/m³ | 0 |
| Water Cap 60 mm (2400 m³) | Unguarded-GenAI | 0 (0) | 6507.3 | 5863.4 | IWUE: 11.12 kg/m³ | 0 |
| Water Cap 78 mm (3120 m³) | HMAOS-Full | 420 (630) | 10119.5 | 9807.9 | IWUE: 12.97 kg/m³ | 0 |
| Water Cap 78 mm (3120 m³) | Gated-Capped-Rule | 0 (0) | 6833.4 | 6253.6 | IWUE: 8.82 kg/m³ | 0 |
| Water Cap 78 mm (3120 m³) | Unguarded-GenAI | 0 (0) | 7310.1 | 6611.1 | IWUE: 9.62 kg/m³ | 0 |
| Water Cap 96 mm (3840 m³) | HMAOS-Full | 420 (630) | 10421.7 | 10061.6 | IWUE: 11.27 kg/m³ | 0 |
| Water Cap 96 mm (3840 m³) | Gated-Capped-Rule | 0 (0) | 6834.6 | 6211.0 | IWUE: 7.47 kg/m³ | 0 |
| Water Cap 96 mm (3840 m³) | Unguarded-GenAI | 0 (0) | 8100.2 | 7339.6 | IWUE: 8.48 kg/m³ | 0 |
| Water Cap 114 mm (4560 m³) | HMAOS-Full | 420 (630) | 10639.4 | 10240.8 | IWUE: 10.28 kg/m³ | 0 |
| Water Cap 114 mm (4560 m³) | Gated-Capped-Rule | 0 (0) | 6834.6 | 6211.0 | IWUE: 7.47 kg/m³ | 0 |
| Water Cap 114 mm (4560 m³) | Unguarded-GenAI | 0 (0) | 8729.8 | 7915.7 | IWUE: 7.76 kg/m³ | 0 |

![Figure 10. (a) Spatially distributed 4-cultivar potato benchmark (Z1: Premiere, Z2: Innovator, Z3: Fontane, Z4: Markies) across all six hydrological regimes. (b) Candidate-pruning width trade-off m ∈ {1, 2, 3, 6}. (c) Seasonal water reservoir cap sensitivity across all four caps (60, 78, 96, 114 mm) with zero budget violations.](figures/fig09_multicultivar_and_pareto_sensitivity.png)

*Figure 10. (a) Spatially distributed 4-cultivar potato benchmark (Z1: Premiere, Z2: Innovator, Z3: Fontane, Z4: Markies) across all six hydrological regimes. (b) Candidate-pruning width trade-off m ∈ {1, 2, 3, 6}. (c) Seasonal water reservoir cap sensitivity across all four caps (60, 78, 96, 114 mm) with zero budget violations.*


### 7.6 Plant–Model Structural Mismatch and Closed-Loop Sensor Blackout Robustness

Table 14 summarizes Experiments E7 and E8 addressing Reviewer M1, M11, and M13. In Experiment E7, the evaluation farm plant is perturbed by three structural mismatches unknown to the controller's internal rollout twin: (i) Hydraulic Mismatch (−12% field capacity θ_FC, +25% K_sat), (ii) Biogeochemical N Mismatch (−20% initial mineral N, +25% SOM apparent age A0SOM), and (iii) Out-of-Ensemble Compound Warm Drought (0.65× rain, +1.4 °C, −8% θ_FC, +15% K_sat, −15% initial N_min). Across all three structural mismatch regimes, HMAOS-Full maintains +52.5% to +60.6% higher utility than Gated-Capped-Rule and outperforms Exhaustive-Guarded-MPC by +219.9 to +368.3 kg DM eq ha⁻¹. In Experiment E8 (1-, 2-, and 3-week consecutive soil sensor blackouts during peak tuber initiation on 2020 Drought), the conservative abstain fallback guarantees zero budget violations (utility 9,955.7 → 8,843.0 kg DM eq ha⁻¹), whereas activating the internal Twin State Observer (Algorithm 3, propagating the checkpointed twin forward via observed weather during sensor dropout) preserves 100.0% of full-sensing utility (10,061.6 kg DM eq ha⁻¹, 10,421.7 kg ha⁻¹ yield) across 1 to 3 consecutive weeks of total soil sensor blackout.

**Table 14. Closed-loop robustness under (a) structural plant–model mismatch (Experiment E7, unknown to the internal rollout model) and (b) prolonged 1-, 2-, and 3-week consecutive soil sensor blackouts (Experiment E8, 2020 Drought).**

| Experiment & Perturbation Scenario | Controller / Fallback Mode | Storage Yield TWSO (kg/ha) | Unassimilated N Surplus (kg/ha) | Applied Irrig. (mm) | Composite Utility (kg DM eq/ha) | Blocked / Violations |
| --- | --- | --- | --- | --- | --- | --- |
| Biogeochemical_N_Mismatch | Gated-Capped-Rule | 9131.0 | 16.81 | 93.0 | 8521.1 | 0 / 0 |
| Biogeochemical_N_Mismatch | Unguarded-GenAI | 8561.1 | 24.27 | 94.0 | 7838.1 | 0 / 0 |
| Hydraulic_Mismatch | HMAOS-Full | 10298.6 | 6.15 | 87.0 | 9884.5 | 0 / 0 |
| Out_of_Ensemble_Warm_Drought | HMAOS-Full | 9402.9 | 1.57 | 95.0 | 9035.6 | 0 / 0 |
| Hydraulic_Mismatch | Exhaustive-Guarded-MPC | 10145.1 | 19.64 | 85.5 | 9516.2 | 0 / 0 |
| Out_of_Ensemble_Warm_Drought | Exhaustive-Guarded-MPC | 9556.2 | 15.96 | 92.5 | 8961.6 | 0 / 0 |
| Hydraulic_Mismatch | Gated-Capped-Rule | 6758.2 | 17.94 | 86.5 | 6153.0 | 0 / 0 |
| Out_of_Ensemble_Warm_Drought | Gated-Capped-Rule | 6271.8 | 16.18 | 95.0 | 5664.9 | 0 / 0 |
| Hydraulic_Mismatch | Unguarded-GenAI | 8147.2 | 26.40 | 95.5 | 7384.9 | 0 / 0 |
| Out_of_Ensemble_Warm_Drought | Unguarded-GenAI | 7366.0 | 25.54 | 95.5 | 6617.4 | 0 / 0 |
| Biogeochemical_N_Mismatch | HMAOS-Full | 10741.0 | 1.50 | 81.0 | 10423.7 | 0 / 0 |
| Biogeochemical_N_Mismatch | Exhaustive-Guarded-MPC | 11485.5 | 18.82 | 91.0 | 10850.4 | 0 / 0 |
| Sensor Blackout (1 wk, Steps 6–6) | HMAOS-Full (blind_repeat) | 10421.7 | 6.35 | 92.5 | 10061.6 | 4 / 0 |
| Sensor Blackout (2 wk, Steps 6–7) | HMAOS-Full (abstain) | 9749.2 | 6.35 | 89.5 | 9400.4 | 12 / 0 |
| Sensor Blackout (2 wk, Steps 6–7) | HMAOS-Full (model_observer) | 10421.7 | 6.35 | 92.5 | 10061.6 | 4 / 0 |
| Sensor Blackout (2 wk, Steps 6–7) | HMAOS-Full (blind_repeat) | 10388.9 | 6.35 | 92.0 | 10032.4 | 4 / 0 |
| Sensor Blackout (3 wk, Steps 6–8) | HMAOS-Full (abstain) | 9163.8 | 6.35 | 81.0 | 8843.0 | 16 / 0 |
| Sensor Blackout (3 wk, Steps 6–8) | HMAOS-Full (model_observer) | 10421.7 | 6.35 | 92.5 | 10061.6 | 4 / 0 |
| Sensor Blackout (1 wk, Steps 6–6) | HMAOS-Full (abstain) | 10311.5 | 6.35 | 92.0 | 9955.7 | 8 / 0 |
| Sensor Blackout (3 wk, Steps 6–8) | HMAOS-Full (blind_repeat) | 10388.9 | 6.35 | 92.0 | 10032.4 | 4 / 0 |
| Sensor Blackout (1 wk, Steps 6–6) | HMAOS-Full (model_observer) | 10421.7 | 6.35 | 92.5 | 10061.6 | 4 / 0 |


### 7.7 Multi-Archive Sensor Denominator Flow, Coverage-Risk Analysis & Retained Negative Findings

To resolve Reviewer M13, Table 15 reports the complete denominator flow, flag overlap, accepted coverage, and conditional policy disagreement across all empirical sensor and diagnostic archives: (i) In the Flanders 15-cm daily VWC archive (DOI: 10.48804/FQAAAM) [18], out of 877 total matched decision targets across 18 module-year series, 581 targets (66.25% coverage) pass the freshness and 90%-interval uncertainty gate with a conditional policy disagreement of only 0.17% (1/581), whereas 296 targets (33.75%) are abstained due to telemetry delay or threshold-boundary uncertainty (compared with 4.79% disagreement for unguarded persistence and 11.52% for ridge regression across all 877 targets). Under 3-day telemetry delays, delayed-record query recovery lifts operational coverage from 12.02% to 36.71% at 0.69% disagreement. (ii) In the USDA-ARS R.J. Cook Agronomy Farm 30-cm VWC archive (DOI: 10.15482/USDA.ADC/1349683) [19], the 20,580 raw daily sensor rows across 42 monitoring sites are partitioned by a mutually exclusive priority state machine (Missing → Out-of-Bounds Spike → Stuck Flatline → Clean, with 0 overlapping rows between categories): 3,101 missing-value rows (15.07%), 8 spike rows (0.04%), and 17,298 flatline-flagged rows (84.05%), totaling 20,407 flagged rows (99.16%) and 173 clean unflagged rows (0.84%). Because rejecting 99.16% of raw telemetry would leave a reactive controller without state updates, HMAOS-Twin pairs Layer 1 gate rejection with the Algorithm 3 Twin State Observer so prolonged sensor flatlines do not halt irrigation scheduling. (iii) In the single-plot local LLM diagnostic (Figure 11), we distinguish between total above-threshold irrigations (12/17 opportunities where Unguarded Qwen irrigated above the 0.250 m³ m⁻³ threshold) and net threshold contract disagreements against the Capped Rule (11/17 opportunities).

**Table 15. Complete denominator flow, flag partition, accepted coverage, and retained negative-result benchmarks across four empirical archives and the local LLM diagnostic.**

| Empirical Archive & DOI | Total Denominator & Flag Partition (Overlap = 0) | Accepted Coverage & Gate Outcome | Unguarded / Baseline Comparator | Methodological Role in HMAOS-Twin |
| --- | --- | --- | --- | --- |
| Flanders 15-cm VWC (DOI: 10.48804/FQAAAM) [36] | 877 matched targets = 581 accepted (66.25%) + 296 abstained (33.75%) | 0.17% disagreement on 581 accepted; 3-day recovery lifts coverage 12.02% → 36.71% (0.69% err) | Unguarded persistence: 4.79% policy error; Ridge: 11.52% policy error across 877 targets | Quantifies risk–coverage trade-off & delayed telemetry recovery |
| USDA-ARS Cook Farm 30-cm VWC (DOI: 10.15482/USDA.ADC/1349683) [37] | 20,580 rows = 3,101 missing + 8 spike + 17,298 flatline (20,407 flagged) + 173 clean (0.84%) | Gate blocks all 20,407 flagged rows (0 unsafe issuances); Algorithm 3 observer bridges gaps | Ungated rules issue on 5,907/7,360 contract-insufficient cases across replay archives | Motivates Algorithm 3 Twin State Observer during multi-week sensor dropouts |
| CIRAD SOERE-PRO Sénégal (DOI: 10.18167/DVN1/CHZ81W) [14] | 62 lab OWP assays = 15 Poultry + 9 Digestate (24 permitted) + 16 Sludge + 22 other; 576 harvests | Out-of-sample harvest R² = 0.9028 (n=294); exact C:N medians 10.38, 18.15, 10.44 | HMAOS-NoRAG-Guarded ignores C:N > 18 immobilization (−27.1% yield, −3,192.8 utility) | Validates physics out-of-sample & isolates value of C:N stoichiometry |
| Single-Plot Direct LLM Probe (qwen2.5:3b, digest 357c53fb) | 17 weekly opportunities: 12/17 above-threshold irrigations; 11/17 contract disagreements | Post-hoc guard blocks all 12 above-threshold irrigations but misses 6 valid actions (13.54 Mg/ha) | Unguarded Qwen exhausts 240 mm water cap early (16.25 Mg/ha vs 15.16 Mg/ha rule) | Demonstrates why GenAI/RAG must prune candidates rather than execute thresholds |
| Maricopa Cotton Proxy Alert (2023_F013B4_CO_IRATE / CO_TILL) | Neutron-probe root-zone soil moisture & irrigation regime trials | Online flux model (74.0–74.4% coverage, Brier 0.047–0.054, loss 0.201–0.203) | Persistence baseline achieves lower proxy loss (0.0480) at 92.0% coverage on CO_TILL | Retained negative result motivating mechanistic WOFOST-SNOMIN rollouts |

![Figure 11. Retained single-plot diagnostic demonstrating why direct LLM threshold control fails: (a) simulated storage dry matter and cumulative irrigation for the Capped Rule (15.16 Mg ha⁻¹, 160 mm), Unguarded Qwen (16.25 Mg ha⁻¹, 240 mm), and Post-Hoc Guarded Qwen (13.54 Mg ha⁻¹, 100 mm); (b) threshold contract disagreements (11/17 unguarded, 6/17 guarded) versus above-threshold irrigations (12/17 unguarded, 0/17 guarded).](figures/fig08_single_plot_diagnostic_and_guard.png)

*Figure 11. Retained single-plot diagnostic demonstrating why direct LLM threshold control fails: (a) simulated storage dry matter and cumulative irrigation for the Capped Rule (15.16 Mg ha⁻¹, 160 mm), Unguarded Qwen (16.25 Mg ha⁻¹, 240 mm), and Post-Hoc Guarded Qwen (13.54 Mg ha⁻¹, 100 mm); (b) threshold contract disagreements (11/17 unguarded, 6/17 guarded) versus above-threshold irrigations (12/17 unguarded, 0/17 guarded).*


## 8. Discussion, Scope Boundaries, and Threats to Validity

Why Hybrid RAG-Rollout Control Outperforms Reactive Rules, Constrained-RL, and Direct LLMs: In organic cropping systems governed by Janssen–MINIP mineralization kinetics [1,3], management actions exhibit multi-week non-stationary coupling. Reactive threshold rules (Gated-Capped-Rule) wait until root-zone mineral N drops below a deficit threshold before triggering an amendment; because organic mineralization lags behind application, the crop suffers transient nitrogen stress during peak canopy expansion (Figure 9b–c). Model-free Constrained-RL (Constrained-RL-Lagrangian, adapted from Baja et al., 2025 [20]) enforces seasonal resource and N-surplus constraints via dual multipliers without online rollouts, but cannot anticipate the 7-day non-linear interaction between zone-specific van Genuchten drainage, lateral catena transport, and C:N mineralization lag across novel weather years (Table 7 and Table 9). Conversely, unguarded direct LLM policies (Unguarded-GenAI) over-irrigate early in the season and select high-C:N amendments that immobilize soil ammonium (Table 10). By combining BM25 retrieval of explicit C:N and phenological rules with 7-day multi-scenario WOFOST-SNOMIN rollouts, HMAOS-Twin anticipates both mineralization lag and seasonal water depletion at one-third of the active simulation budget of exhaustive search.

Explicit Claim Boundaries: We state four explicit scope boundaries: (1) Out-of-Sample Physics Validation vs. Closed-Loop Field Actuation: While the underlying soil-water-nitrogen-crop mechanics are validated out-of-sample against 576 CIRAD SOERE-PRO plot harvests (R² = 0.9028) and USDA-ARS Bushland weighing lysimeters (NSE = 0.9840), all closed-loop multi-agent comparisons in Section 7 are simulation experiments on the coupled PCSE 6.0.13 (WOFOST 8.1 + SNOMIN) digital twin; no physical farm received an HMAOS-selected closed-loop actuation. (2) Organic Process Coverage and Allowlist Scope: While SNOMIN mechanistically models organic C/N dissimilation, immobilization, nitrification, denitrification, and leaching [1,3], WOFOST 8.1 omits weed competition, pest/disease pressure, and phosphorus/potassium dynamics [3,6]; furthermore, AuditAgent's organic compliance check enforces the tested material allowlist (permitting Poultry Litter and Composted Digestate while blocking Sewage Sludge) rather than certifying full whole-farm regulatory standards. (3) Cross-Archive Benchmark Construction: Our 4-zone benchmark couples measured IRD-IESOL organic soil horizons and OWP stoichiometry with observed Dutch Vredepeel (2019–2020) and Colorado LIRF (2008–2016) meteorology and Wageningen potato cultivars to stress-test multi-zone control across contrasting hydro-climatic and C:N mineralization regimes; site-specific field deployment requires local soil horizon calibration. (4) Pre-Harvest Control Scope: Sixteen of the 18 HMAOS roles execute in the pre-harvest closed-loop controller, whereas ColdChainAgent and LogisticsAgent remain formal post-harvest interface contracts.


## 9. Reproducibility, Checkpointing Verification, and Data/Code Availability

To resolve Reviewer M14, the complete HMAOS-Twin release (src/hmaos/farm_crop_twin.py, src/hmaos/agentic_controller.py, src/hmaos/twin_inputs.py, src/hmaos/twin_policy.py, docs/organic_agronomy_corpus.json, and SHA-256 data manifests in output/cea_manuscript_20261027/verified_cea_results.json) is verified by 138 automated unit and integration tests (output/cea_manuscript_20261027/full_test_suite.log, return code 0). The test suite explicitly separates: (i) exact checkpoint state restoration and cohort-dimension invariance across dynamically added SNOMIN amendment cohorts (test_bit_for_bit_checkpoint_and_restore and test_coupled_farm_rollout_checkpoint_invariance, verifying zero state drift < 10⁻¹² across VWC, NH4, NO3, NORG, and TWSO after 14-day mutated rollouts); (ii) lateral catena update-order invariance (test_lateral_catena_mass_conservation_and_order_invariance, verifying exact 0.0 difference between Z1→Z4 and Z4→Z1 evaluation orders); (iii) unequal zone area conservation (test_unequal_zone_areas_mass_conservation); (iv) centralized-vs-hierarchical equivalence (test_centralized_equivalence_to_hierarchical_hmaos); and (v) causal no-future-weather isolation. All 385 four-zone farm episodes, figures, tables, and audit checks can be reproduced deterministically via scripts/reproduce_cea_manuscript_2026.sh.


## References

[1] Berghuijs HNC, Silva JV, Reidsma P, de Wit AJW. Expanding the WOFOST crop model to explore options for sustainable nitrogen management: A study for winter wheat in the Netherlands. European Journal of Agronomy. 2024;154:127099. https://doi.org/10.1016/j.eja.2024.127099

[2] Rogovska N, Ruis SJ, Carney DB, Delate K, Wacha KM, Kovar JL, O'Brien PL, Cambardella CA. Organic production reduces subsurface nitrate leaching and maintains crop yields in a US Mollisol. Journal of Environmental Quality. 2025;54:1875–1887. https://doi.org/10.1002/jeq2.70085

[3] Blaix C, et al. Agroecological interventions increase biodiversity and the potential for climate change mitigation in Europe. Agriculture, Ecosystems & Environment. 2026;395:109938. https://doi.org/10.1016/j.agee.2025.109938

[4] Hickman DT, MacLaren C, Menegat A. The effect of agronomic filters on arable plant communities: What weeds are we selecting for? Agriculture, Ecosystems & Environment. 2025;386:109604. https://doi.org/10.1016/j.agee.2024.109604

[5] Chen H, et al. Agricultural autonomous decision-making system 'Fuxi Brain' based on generative large model fusion internet of things. Computers and Electronics in Agriculture. 2026;244:111454. https://doi.org/10.1016/j.compag.2026.111454

[6] Qiu J, Liu Y, Gao X, Huang Y, Zhang H, Tian F, Li W, Feng Z. AgriAgent: End-to-end large model agent system architecture for agricultural environment control. Smart Agriculture. 2026;8(2):220–236. https://doi.org/10.12133/j.smartag.SA202507042

[7] Chen D, Huang Y. Integrating reinforcement learning and large language models for crop production process management optimization and control through a new knowledge-based deep learning paradigm. Computers and Electronics in Agriculture. 2025;232:110028. https://doi.org/10.1016/j.compag.2025.110028

[8] Kandamali DF, et al. CottonBot: An AI-driven cotton farming assistant and irrigation advisor using LLM-RAG and agentic AI tools. Smart Agricultural Technology. 2025;12:101640. https://doi.org/10.1016/j.atech.2025.101640

[9] Kallenberg MGJ, Overweg H, van Bree RJP, Athanasiadis IN. Interoperable agricultural digital twins with reinforcement learning intelligence. Smart Agricultural Technology. 2025;12:101412. https://doi.org/10.1016/j.atech.2025.101412

[10] Baja H, Kallenberg MGJ, Berghuijs HNC, Athanasiadis IN. Adaptive fertilizer management for optimizing nitrogen use efficiency with constrained reinforcement learning. Computers and Electronics in Agriculture. 2025;237:110554. https://doi.org/10.1016/j.compag.2025.110554

[11] Puig F, Rodríguez Díaz JA, Soriano MA. AquaCrop-IoT: A smart irrigation platform integrating real-time images and weather forecasting. Computers and Electronics in Agriculture. 2025;235:110372. https://doi.org/10.1016/j.compag.2025.110372

[12] Wang D, et al. Enhancing crop growth forecasting by incorporating estimated uncertainties for time-series hyperspectral data and crop model GECROS simulations into Ensemble Kalman Filter. Computers and Electronics in Agriculture. 2025;239:111057. https://doi.org/10.1016/j.compag.2025.110372

[13] de Wit AJW. Python Crop Simulation Environment (PCSE 6.0.13) and WOFOST 8.1 SNOMIN reference implementation. Wageningen University & Research. https://github.com/ajwdewit/pcse_notebooks/tree/0956456e154e78d977dbb2c87f6b7e59ccf18f04. Accessed 2 November 2026.

[14] [dataset] Vermeire ML, Doelsch E, Feder F, et al. SOERE-PRO Sénégal: Measured soil chemistry, organic waste product characterization, management and crop harvest records at Sangalkam. CIRAD Dataverse V2. 2024. https://doi.org/10.18167/DVN1/CHZ81W

[15] [dataset] Evett SR, Marek GW, Copeland KS, Colaizzi PD. USDA-ARS Bushland large monolithic weighing lysimeter water balance, soil water content, and crop evapotranspiration dataset (2016–2018). USDA National Agricultural Library. 2024. https://data.nal.usda.gov/

[16] [dataset] USDA Agricultural Research Service. Data from: Organic production reduces subsurface nitrate leaching and maintains crop yields in US Mollisol. Ag Data Commons Dataset v1. 2025. https://doi.org/10.15482/USDA.ADC/31370134.v1

[17] [dataset] BonaRes Data Centre. International Organic Nitrogen Long-Term Fertilization Experiment (IOSDV) Rauischholzhausen metadata and experimental tables. BonaRes Repository. 2024. https://doi.org/10.20387/bonares-9vjf-7h07

[18] Gund R, Badgujar CM, Samiappan S, Jagadamma S. Digital twin technology for real-time farm simulation and decision support in precision agriculture: A comprehensive review. Biosystems Engineering. 2025;248:130–148. https://doi.org/10.1016/j.biosystemseng.2025.02.008

[19] Zareiee M, et al. A human-centric framework for enhancing usability in a vineyard digital twin system. Computers and Electronics in Agriculture. 2026;244:111490. https://doi.org/10.1016/j.compag.2026.111490

[20] Urdu M, et al. An interoperability architecture for smart agriculture systems. Computers and Electronics in Agriculture. 2024;222:109033. https://doi.org/10.1016/j.compag.2024.109033

[21] Castro García S, et al. I-Canopy: A resilient IoT platform for adaptive environmental monitoring at the edge. Smart Agricultural Technology. 2025;11:101611. https://doi.org/10.1016/j.atech.2025.101611

[22] Mukti AJTW, Ertal C, Delibasi A. Optimizing irrigation decisions with Seq2Seq modeling and deep reinforcement learning. Computers and Electronics in Agriculture. 2026;245:111448. https://doi.org/10.1016/j.compag.2026.111448

[23] Tao R, Martin NF. Deep reinforcement learning for crop production and multi-objective nutrient management. Smart Agricultural Technology. 2025;10:100853. https://doi.org/10.1016/j.atech.2025.100853

[24] Amori PN, et al. Scalable machine learning framework for adaptive irrigation management of maize and soybean in the U.S. Midwest. Computers and Electronics in Agriculture. 2025;237:110710. https://doi.org/10.1016/j.compag.2025.110710

[25] Sheline G, et al. Sensitivity study of the POWEIr controller’s schedules for sustainable agriculture systems in resource-constrained contexts. Computers and Electronics in Agriculture. 2024;224:109230. https://doi.org/10.1016/j.compag.2024.109230

[26] Sheline G, et al. Technical validation of the POWEIr controller for solar-powered drip irrigation. Smart Agricultural Technology. 2026;11:102147. https://doi.org/10.1016/j.atech.2026.102147

[27] Cravero A, Sepúlveda S, Gutiérrez F, Muñoz L. From precision agriculture to intelligent agricultural ecosystems: A systematic review of machine learning and big data applications. Precision Agriculture. 2025;26(1):17. https://doi.org/10.1007/s11119-024-10159-4

[28] Aijaz N, Lan H, Raza T, Yaqub M, Iqbal R, Pathan MS. Artificial intelligence in agriculture: Advancing crop and nutrient management with machine learning technologies. Artificial Intelligence in Agriculture. 2025;15(2):182–191. https://doi.org/10.1016/j.aiia.2025.04.002

[29] Adamo T, Caivano D, Colizzi L, Dimauro G, Guerriero E. Optimization of irrigation and fertigation in smart agriculture: An IoT-based micro-services framework. Smart Agricultural Technology. 2025;11:100885. https://doi.org/10.1016/j.atech.2025.100885

[30] Català Forner MM, et al. Water-saving irrigation can mitigate climate change but entails negative agronomic trade-offs in Mediterranean rice. Agronomy for Sustainable Development. 2025;45(4):48. https://doi.org/10.1007/s13593-025-01007-4

[31] Pennisi G, Gianquinto G, Marcelis LFM. Vertical farming: Productivity, environmental impact, and resource use. A review. Agronomy for Sustainable Development. 2025;45(5):63. https://doi.org/10.1007/s13593-025-01032-3

[32] Troiano S, et al. Drivers and barriers to precision agriculture technology and digitalisation adoption: Meta-analysis of decision choice models. Precision Agriculture. 2024;25(6):2841–2868. https://doi.org/10.1007/s11119-024-10182-5

[33] Mwawado R, et al. Reliability-aware federated ordinal learning for weekly irrigation management zone prediction on edge nodes. Smart Agricultural Technology. 2026;15:102460. https://doi.org/10.1016/j.atech.2026.102460

[34] Maniam S, Zaman M, Wong HY. Smart irrigation management: IoT-based RNN-LSTM model for soil moisture prediction in precision agriculture. Smart Agricultural Technology. 2026;13:101866. https://doi.org/10.1016/j.atech.2026.101866

[35] USDA Natural Resources Conservation Service. Soil Texture Calculator and Catenary Classification Standards. 2026. https://www.nrcs.usda.gov/resources/education-and-teaching-materials/soil-texture-calculator. Accessed 2 November 2026.

[36] [dataset] Gobin A, et al. Flanders 15-cm daily volumetric soil water content, ETo, precipitation and irrigation sensor archive (2021–2023). KU Leuven / Flanders Research Archive. 2024. https://doi.org/10.48804/FQAAAM

[37] [dataset] Gasch CK, Brown DJ, Brooks ES, Yourek M, Poggio M, Cobos DR, Campbell CS. Spatio-temporal soil water content at R.J. Cook Agronomy Farm (42 monitoring locations). USDA Ag Data Commons. 2024. https://doi.org/10.15482/USDA.ADC/1349683
