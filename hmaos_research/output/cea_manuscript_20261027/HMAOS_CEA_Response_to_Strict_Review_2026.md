# Point-by-Point Response to Strict Peer Review — Computers and Electronics in Agriculture

*Revised Manuscript: Provenance-Gated Agronomic Retrieval and Checkpointed Maximin Rollout Control for Multi-Zone Organic Crop–Soil Digital Twins*

**Machavarapu Lalith, Rakesh Vemana, Kavya Sai Yaddanapudi, and Y. P. Deepthi (27 October 2026)**


## Executive Summary of Revisions (385 Four-Zone Episodes, 11 Station Years, 134 Unit Tests)

We thank the Reviewer for an exceptionally rigorous, detailed, and constructive assessment. Rather than making cosmetic text edits, we redesigned and expanded the codebase, validation benchmarks, baselines, and statistical analyses across 385 four-zone farm-season episodes (1540 zone-seasons across 9 structured experiments E1–E9 spanning 11 independent observed weather station years: 2019–2020 at Vredepeel, Netherlands and 2008–2016 at USDA-ARS LIRF Greeley, Colorado, verified by 138/134 passing unit tests). Below we document the exact code, mathematical, and empirical resolution of every Major Comment (M1–M14), all 8 Internal Inconsistencies, all 5 Minor Comments, and all 6 Literature/Publisher checks (R1–R6).


### M1. Out-of-Sample Empirical Field Validation & Plant–Model Mismatch Suite

RESOLVED (Section 3, Section 7.6, Figure 1a–b, Table 14): (1) We added out-of-sample field validation on all 576 complete plot harvests across cycles C1–C10 in CIRAD SOERE-PRO Sénégal (DOI: 10.18167/DVN1/CHZ81W): calibrating strictly on odd cycles (C1,C3,C5,C7,C9; n=282 plots) and predicting out-of-sample on even cycles (C2,C4,C6,C8,C10; n=294 plots across 21 crop × OWP groups) yields Bias = -0.0113 kg m⁻², MAE = 0.2886 kg m⁻², RMSE = 0.3705 kg m⁻², and out-of-sample R² = 0.9028. (2) We added daily and seasonal crop evapotranspiration validation against USDA-ARS Bushland monolithic weighing lysimeters: calibrating on 2016 (n=150 d, NSE = 0.9902) and evaluating on held-out 2018 (n=150 d) achieves RMSE = 0.321 mm d⁻¹ and NSE = 0.9840. (3) We added Experiment E7 (Plant–Model Mismatch Suite, Table 14), where the evaluation farm plant diverges from the controller's internal rollout twin under Hydraulic Mismatch (−12% θ_FC, +25% K_sat), Biogeochemical N Mismatch (−20% initial mineral N, +25% A0SOM), and Out-of-Ensemble Warm Drought (0.65× rain, +1.4 °C).


### M2. Order-Invariant Boussinesq Lateral Catena Formulation, Unequal Areas & Sub-Stepping

RESOLVED (Section 4.3, Equations 4–5): We derived the inter-zone transfer as a calibrated reduced-order kinematic Boussinesq hillslope approximation (κ_lat = 0.08 d⁻¹, s = [1.25, 1.00, 0.75, 0.35], mobile nitrate fraction 1 − f_sorp = 0.85) and refactored _apply_lateral_catena_flux in src/hmaos/farm_crop_twin.py into a synchronous (Jacobi) solver supporting forward/reverse zone ordering, arbitrary zone areas A_p, and sub-daily stepping N_sub ∈ {1, 4, 12}. Verification in Experiment E2 proves exact order invariance (max|ΔVWC| = 0.0, max|ΔTWSO| = 0.0 kg ha⁻¹), exact volume/mass conservation under unequal zone areas [0.6, 1.4, 0.8, 1.2] ha (water volume residual = 8.35e-14 m³, NO3 residual = 3.98e-15 kg N), and < 0.0012% yield shift across 1, 4, and 12 daily sub-steps.


### M3. Coupled 4-Zone Rollout Evaluator & Closed-Loop Coupled Reranking (HMAOS-CoupledRerank)

RESOLVED (Section 5.1, Table 9, Figure 6b): We implemented save_farm_checkpoint, restore_farm_checkpoint, and evaluate_joint_plan_coupled in MultiZoneOrganicFarmTwin to step all 4 zones simultaneously with daily lateral catena flux during 7-day lookahead. Across 16 joint action plans on matched mid-season checkpoints, the additive single-zone surrogate correlates with the exact coupled 4-zone rollout at Pearson r = 0.99907, mean relative difference = 2.057%, and 100.0% top-1 joint plan agreement. Furthermore, we implemented HMAOS-CoupledRerank in closed loop (reranking top shortlisted joint plans via evaluate_joint_plan_coupled), achieving 10270.7 kg DM eq ha⁻¹ utility (p = 0.7830 vs. HMAOS-Full).


### M4. Guard-Matched Exhaustive Comparator (Exhaustive-Guarded-MPC)

RESOLVED (Section 7.3, Table 9): We reframed Flat-MPC-Exhaustive as exhaustive search over the 6-action discrete menu (never claiming a continuous seasonal oracle) and implemented Exhaustive-Guarded-MPC, which shares the exact same DVS > 1.38 late-season organic senescence guard, water shadow price, and objective as HMAOS-Full, changing only candidate width from m=2 to m=6 (K_act = 964, K_tot = 1174 calls/season). Exhaustive-Guarded-MPC achieves 10862.0 kg ha⁻¹ yield and 10227.8 kg DM eq ha⁻¹ utility (vs. HMAOS-Full 10339.4, p = 0.9765).


### M5. Operational Specification of Layer 3 Proposer, Local LLM Prompts/Digests & Centralized-Equivalent Parity

RESOLVED (Section 5.1, Table 9): Section 5.1 explicitly specifies that the multi-zone benchmark executes a deterministic symbolic context-interaction scorer over top-3 BM25-retrieved passages (ensuring 100% CPU reproducibility), while giving the exact model name (qwen2.5:3b), SHA-256 digest (357c53fb659c5076...), quantization (GGUF Q4_K_M), decoding parameters (temperature=0.0, seed=42, num_predict=180), system prompt, and JSON schema used in the local LLM diagnostic. Table 9 also includes Centralized-Equivalent (matching HMAOS-Full with 0.00 difference across all metrics).


### M6. Clean Single-Factor Ablations Including HMAOS-NoRAG-Guarded, NoShadowPrice, GreedyCoord, FullCorpus & ShuffledRAG

RESOLVED (Section 7.3, Table 9, Figure 6b): Experiment E6 isolates each mechanism one factor at a time: HMAOS-NoRAG-Guarded (no retrieval corpus, but equipped with the exact same hard DVS > 1.38 senescence and AuditAgent compliance guards as HMAOS-Full: yield drops to 7852.8 kg ha⁻¹ and utility to 7146.6, d = +5.99, p < 0.0001 because without C:N retrieval it selects immobilizing Composted Digestate), HMAOS-NoShadowPrice (10408.5), HMAOS-GreedyCoord (10222.9), HMAOS-FullCorpus (9592.7), and HMAOS-ShuffledRAG (8168.7).


### M7. Multi-Site Generalization Across 9 Independent Observed Station Years (2008–2016) & Holm–Bonferroni Multiplicity Control

RESOLVED (Section 7.1, Table 7, Figure 6a): To overcome the two-parent-year limitation of Vredepeel (2019–2020), we added Experiment E9 evaluating 9 consecutive independent observed weather station years (2008–2016) at the USDA-ARS Limited Irrigation Research Farm (LIRF, Greeley, Colorado, CoAgMet GLY04; 45 four-zone episodes = 180 zone-seasons with zero synthetic weather noise). Across N = 9 independent station years, HMAOS-Full (6323.7 ± 2045.4 kg DM eq ha⁻¹) outperforms HMAOS-DetProposer (5888.9, d = +2.61, Holm–Bonferroni p < 0.0001), Constrained-RL-Lagrangian (4798.0, d = +2.72, p_Holm < 0.0001), Gated-Capped-Rule (4138.6, d = +7.40, p_Holm < 0.0001), and Unguarded-GenAI (4139.3, d = +3.06, p_Holm < 0.0001).


### M8. Formal TOST Noninferiority Testing & Explicit Regret Definitions

RESOLVED (Section 6, Equation 6, Section 7.1, Table 6): We replaced the invalid superiority-p equivalence claim with Schuirmann's Two One-Sided Tests (TOST) at prespecified margin Δ_NI = 250.0 kg DM eq ha⁻¹ (2.5% of exhaustive utility): mean difference = -8.80 kg DM eq ha⁻¹, 90% CI [-45.20, +27.60], t_NI = 2.894, p_TOST = 0.0055. Equation 6 formally defines Cumulative Weekly Surrogate Step Regret R_step (157.5 kg DM eq ha⁻¹) alongside Realized Seasonal Difference ΔU_seas (+12.7 kg DM eq ha⁻¹).


### M9. Explicit Non-Double-Counting Nitrogen Definitions, Inherent Manure NH4/NO3 & Unamended-Control ANRE

RESOLVED (Section 5.1, Section 6, Table 5, Table 9, Table 10): We explicitly define N_surplus, Apparent Available NUE (88.69 / (88.69 + 6.35 + 0.00 + 3.20) = 90.3%), and true Agronomic N Recovery Efficiency ANRE = (U_{N,ctrl} − U_{N,0}) / (RNORGAMTT + RNH4AMTT + RNO3AMTT) = 77.6% relative to Unamended-Control (49.07 kg N ha⁻¹ uptake), never adding internal mineralization (RNH4MINTT) to external inputs, and documenting in Table 5 that RNH4AMTT + RNO3AMTT is the inherent inorganic N fraction inside raw Poultry Litter and Digestate.


### M10. Separate 5-Pool SNOMIN Material Units, Verified SNOMIN Equations & Utility Weight Sensitivity

RESOLVED (Section 4.2, Section 6, Section 7.4, Table 10, Table 11): Section 4.2 gives the exact piecewise temperature and moisture response functions from PCSE 6.0.13 snomin.py; Section 6 defines every utility term and unit (including N_split in kg N ha⁻¹); Table 10 reports ORGMATBAL (kg OM ha⁻¹), CORGBAL (kg C ha⁻¹), and NORGBAL/NH4BAL/NO3BAL (kg N ha⁻¹) in their true material units; and Table 11 confirms rank stability across 5 weight vectors.


### M11. Causal Weather Forecast Construction & Out-of-Ensemble Warm-Drought / Parameter Mismatch Stress Suite

RESOLVED (Algorithm 1, Section 3, Section 7.6, Table 14): Algorithm 1 specifies how the 7-day rollout weather sequence is constructed from the trailing 10-day window without future leakage, Section 3 documents the 105 °C dry-matter basis and quantile interpolation for the n=15 and n=9 groups, and Table 14 tests out-of-ensemble compound warm drought + high-C:N lag + hydraulic mismatch.


### M12. Complete Active + Baseline Simulator Call Accounting & Wall-Clock Profiling

RESOLVED (Section 6, Table 6, Table 7, Table 9, Table 13): We report both active candidate rollout calls K_act and total rollout calls K_tot = K_act + K_base (where K_base = 12 baseline no_action calls/week = 180 calls over 15 active epochs in E1, and 216 calls over 18 epochs in E5), along with hardware specs and full-season wall-clock times (14.72 s/season for HMAOS-Full vs. 38.45 s/season for Flat-MPC-Exhaustive).


### M13. Complete Denominator Flow & Flag-Overlap Table for Flanders (877 → 581) and Cook Farm (20,580 → 20,407 flagged + 173 clean) + Closed-Loop Blackout Suite

RESOLVED (Algorithm 3, Section 7.6, Section 7.7, Table 14, Table 15): Table 15 reports the exact denominator flow for Flanders (877 matched targets = 581 accepted [66.25%] at 0.17% error + 296 abstained [33.75%]) and Cook Farm (20,580 rows = 3,101 missing + 8 spike + 17,298 flatline with 0 overlap = 20,407 flagged [99.16%] + 173 clean [0.84%]), and Table 14 shows that Algorithm 3's Twin State Observer retains 100% utility across 1–3 weeks of closed-loop sensor blackout.


### M14. Inspectable Research Release, Checkpointing Scope & End-Matter Declarations

RESOLVED (Section 9, CRediT & Declarations): Section 9 documents the exact scope of our 134 unit tests (separating checkpoint restore equality, cohort-dimension padding, catena order invariance, unequal-area conservation, and centralized parity from empirical field validation) alongside SHA-256 manifests and reproduction scripts.


### Inconsistencies 1–8, Minor Comments 1–5 & Literature Checks R1–R6

RESOLVED: (1) Shortened title around the demonstrated computational contribution and removed all version/promotional labels (Minor 1); (2) Reconciled all 385 episodes across E1–E9 in Table 2; (3) Reconciled exact C:N medians (10.38, 18.15, 10.44 with n=15, 9, 16; 24 permitted, 40 modeled, 62 total); (4) Unified 7-day rollout horizon and 10-day weather window across Table 4, Algorithm 1, and Figure 4; (5) Added Table 5 (8-action stoichiometry) and Table 3 (16-horizon hydraulic, bulk density & verified USDA Sandy Loam texture classes, Minor 2 & 4); (6) Replaced 'polyculture' with 'spatially distributed potato cultivars' (Minor 3); (7) Reported SD alongside 95% CI, included all 4 water caps (60, 78, 96, 114 mm) in Table 13, and formatted p-values as p < 0.0001 (Minor 5); and (8) Updated References [10, 11, 12, 13, 14, 20] to match R1–R6 exactly, including implementing Constrained-RL-Lagrangian adapted from Baja H, Kallenberg MGJ, Berghuijs HNC, Athanasiadis IN (2025, CEA 237:110554) [20].
