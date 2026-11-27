# Cover Letter — Submission to Computers and Electronics in Agriculture

*Date: 27 October 2026*

**Machavarapu Lalith, Rakesh Vemana, Kavya Sai Yaddanapudi, and Y. P. Deepthi — Amrita School of Computing, Bengaluru, Amrita Vishwa Vidyapeetham, India**

Dear Editors-in-Chief of Computers and Electronics in Agriculture,

We respectfully submit our revised original research manuscript entitled 'Provenance-Gated Agronomic Retrieval and Checkpointed Maximin Rollout Control for Multi-Zone Organic Crop–Soil Digital Twins' for consideration for publication in Computers and Electronics in Agriculture.

Why this work fits CEA and advances the state of the art: Precision organic agriculture requires coordinating irrigation and organic amendments across spatially heterogeneous soil zones where microbial mineralization lags (governed by C:N stoichiometry) and subsurface lateral nitrate transport create strong multi-week trade-offs. In this manuscript, we develop a laptop-executable, coupled four-zone hillslope digital twin built on PCSE 6.0.13 (WOFOST 8.1 multilayer water balance + SNOMIN Janssen–MINIP organic C/N dynamics) grounded in 62 laboratory fertilizer characterizations, C0 soil profiles, and 576 plot harvests from the CIRAD SOERE-PRO Sénégal archive (DOI: 10.18167/DVN1/CHZ81W) and USDA-ARS Bushland weighing lysimeters.

Summary of novel technical contributions and verified results across 385 four-zone farm episodes (1,540 zone-seasons across E1–E9 spanning 11 independent station years) and 134 automated unit tests: (1) Out-of-sample physics validation on CIRAD SOERE-PRO plot harvests (R² = 0.9028, n = 294 held-out plots) and USDA-ARS Bushland weighing lysimeters (held-out daily ET NSE = 0.9840); (2) Order-invariant Boussinesq subsurface lateral catena coupling and bit-for-bit single-zone and coupled 4-zone state checkpointing (state drift < 10⁻¹², coupled vs. additive rollout r = 0.9991, plus closed-loop coupled reranking HMAOS-CoupledRerank); (3) Formal TOST statistical noninferiority to a 3x-compute exhaustive rollout comparator (p_TOST = 0.0055) at 420 active / 600 total calls vs. 1,260 / 1,440 calls, while cutting unassimilated N surplus by 66.6% (ANRE = 77.6%) and outperforming both an identically gated reactive threshold rule (+33.5% utility, d = +3.00, p < 0.0001) and a primal-dual Constrained-RL baseline adapted from Baja et al. (2025, CEA 237:110554) (+36.0% utility, d = +3.37, p < 0.0001); and (4) Zero-shot multi-site generalization across 9 independent observed station years (2008–2016) at USDA-ARS LIRF Greeley, Colorado (+52.8% utility over reactive rules, Holm–Bonferroni p < 0.0001).

This manuscript is original, has not been published previously, and is not under consideration elsewhere. All code, data normalization audits, and reproduction scripts are included. All authors have approved the manuscript and declare no competing interests.

Sincerely,
Machavarapu Lalith, Rakesh Vemana, Kavya Sai Yaddanapudi, and Y. P. Deepthi
Department of Computer Science and Engineering, Amrita School of Computing, Bengaluru, Amrita Vishwa Vidyapeetham, India
