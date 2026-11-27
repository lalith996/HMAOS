# HMAOS-Twin: Provenance-Gated Agronomic Retrieval and Checkpointed Maximin Rollout Control for Multi-Zone Organic Crop–Soil Digital Twins

**Authors:** Machavarapu Lalith, Rakesh Vemana, Kavya Sai Yaddanapudi, Y. P. Deepthi  
**Target Journal:** *Computers and Electronics in Agriculture* (Elsevier)  
**Repository:** [https://github.com/lalith996/HMAOS](https://github.com/lalith996/HMAOS)

---

## 1. Overview

**HMAOS-Twin** is a cyber-physical agricultural digital twin and closed-loop control framework for multi-zone organic crop–soil management. Built on **PCSE 6.0.13**, **WOFOST 8.1**, and the **SNOMIN** organic nitrogen mineralization module, it couples a mass-conserving 4-zone catenary toposequence simulator with provenance-gated agronomic retrieval and checkpointed maximin rollout Model Predictive Control (MPC).

### Core Architectural Innovations
- **Coupled 4-Zone Catenary Toposequence Twin:** Simulates synchronous vertical 4-layer van Genuchten–Mualem hydrology and lateral subsurface water/nitrate ($\mathrm{NO}_3^-$) redistribution across upslope (**Z1, Loamy Sand**: 81.6% sand, 10.3% silt, 8.1% clay) to toe-slope (**Z2–Z4, Sandy Loam**) management zones with mass-balance exactness ($< 10^{-10}$).
- **Provenance-Gated Agronomic Retrieval:** Uses BM25 retrieval grounded in audited agronomic rules and organic amendment C:N stoichiometry to propose physically plausible irrigation and organic N schedules, eliminating ungrounded generative hallucinations.
- **Checkpointed Maximin Rollout Control:** Evaluates $m = 2$ top-ranked candidate schedules across $\vert{}S\vert{} = 3$ weather and mineralization scenarios over a 7-day rolling horizon using exact state checkpointing (numerical drift $< 10^{-12}$, checkpoint size $73.6\text{ KB}$), enforcing strict seasonal water and nitrate-leaching guardrails.
- **Multiple-Choice Knapsack MILP Allocation:** Allocates constrained farm-level water and organic nitrogen budgets across zones in $0.18\text{ ms}$ ($P = 4$ zones) to $4.4\text{ ms}$ ($P = 64$ zones).

---

## 2. Key Verified Results

| Benchmark / Validation | Result | Reference Baseline / Scope |
|---|---|---|
| **Active Simulator Rollouts** | **420 / season** (630 total incl. baseline) | **66.7% reduction** vs. Exhaustive-Guarded-MPC (1,260 active / 1,470 total) |
| **TOST Statistical Equivalence** | **$\bar{d} = -12.67\text{ kg DM eq ha}^{-1}$**, $p = 0.00734$ | $N = 18$, $\text{df} = 17$, $90\%$ CI $[-164.69, +139.36]$ inside $\pm 250\text{ kg DM eq ha}^{-1}$ margin |
| **Nitrate Leaching Reduction** | **6.35 vs. 28.50 kg N ha$^{-1}$** | **77.7% lower** mean N-loss vs. Unguarded-GenAI (pooled $N = 18$) |
| **USDA-ARS Bushland MLWB Validation** | **NSE = 0.9873**, RMSE = 0.278 mm d$^{-1}$ | 4-layer van Genuchten–Mualem on held-out 2018 NE lysimeter (spatial SE NSE = 0.9826) |
| **CIRAD SNOMIN Mineralization** | **$R^2 = 0.903$**, RMSE = 1.84 mg kg$^{-1}$ | Out-of-sample organic amendment nitrate release |
| **Steady-State Decision Cycle** | **14.27 ms** per weekly epoch | Includes $0.18\text{ ms}$ MCK-MILP allocation ($P = 4$ zones) |

---

## 3. Repository Structure

```text
HMAOS/
├── hmaos_research/                       # Core codebase, verification tests, tools, and verified outputs
│   ├── src/hmaos/                        # Twin physics (farm_crop_twin.py), controller, policy, BM25 retrieval
│   ├── tools/                            # Manuscript table/figure builders & consistency scripts
│   └── output/                           # Verified simulation archives (verified_cea_results.json) & figures
├── Elsevier_CEA_Submission_Package/      # LaTeX source & submission-ready Elsevier package
├── HMAOS_related_papers_2024_2026/       # Literature corpus & citation metadata (2024–2026)
├── HMAOS_related_papers_2025_2026/       # Recent Q1 literature corpus (2025–2026)
├── HMOAS_Clean_Manuscript.docx           # Primary clean manuscript (37 post-2023 refs, native OMML)
├── HMOAS_Corrected_Manuscript.docx       # Marked manuscript with author verification notes
├── HMAOS_CEA_Manuscript_2026.md          # Synchronized Markdown manuscript source
├── HMAOS_CEA_Manuscript_2026.pdf         # Compiled PDF manuscript
└── revise_hmaos.py                       # Manuscript revision & consistency automation
```

---

## 4. Requirements & Environment Setup

### System & Hardware Requirements
- **OS:** macOS, Linux, or Windows (WSL2)
- **Python:** Python 3.10 or higher
- **Hardware:** Standard laptop CPU (all 4-zone, 18-episode benchmarks and 4-layer MLWB validations run locally without GPU acceleration; cold-start full-season setup ~14.85 s, steady-state decision step ~14.27 ms)

### Core Dependencies
- `pcse==6.0.13` (Python Crop Simulation Environment with WOFOST 8.1 / SNOMIN)
- `numpy`, `scipy`, `pandas` (numerical modeling, TOST equivalence & statistical tests, MILP solver)
- `matplotlib` (300 DPI publication figure generation)
- `python-docx` (native OMML manuscript generation and table formatting)
- `pytest` (unit, mass-balance, and checkpoint-drift verification suite)

### Installation
```bash
git clone [https://github.com/lalith996/HMAOS.git](https://github.com/lalith996/HMAOS.git)
cd HMAOS

python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate

pip install --upgrade pip
pip install pcse==6.0.13 numpy scipy pandas matplotlib python-docx pytest
```

---

## 5. Running Verification & Reproducing Results

### 1. Run Unit & Physics Verification Suite
Verify dimensional homogeneity, lateral catena mass balance ($< 10^{-10}$), checkpoint state fidelity ($< 10^{-12}$), and retrieval provenance gating:
```bash
pytest
```

### 2. Regenerate Manuscript Figures & Deliverables
Recompute all statistical checks, regenerate 300 DPI figures, and rebuild manuscript tables directly from `verified_cea_results.json`:
```bash
python3 hmaos_research/tools/build_cea_manuscript_figures.py
python3 hmaos_research/tools/build_cea_manuscript_deliverables.py
```

### 3. Manuscript Consistency & Citation Audit
```bash
python3 revise_hmaos.py
```

---

## 6. Public Validation Datasets

All physical, hydrological, and biogeochemical validations are grounded in open-access public repositories:

| Dataset | Domain / Validation Role | Identifier / Source |
|---|---|---|
| **CIRAD SOERE-PRO Sénégal** | Organic amendment C:N stoichiometry & SNOMIN mineralization ($R^2 = 0.903$) | `doi:10.18167/DVN1/CHZ81W` |
| **USDA-ARS Bushland Lysimeters** | 4-layer van Genuchten–Mualem MLWB & $ET_c$ validation (NSE = 0.9873) | USDA National Agricultural Library |
| **USDA-ARS Iowa Mollisol Archive** | Subsurface nitrate leaching & organic yield benchmarking | `doi:10.15482/USDA.ADC/31370134.v1` |
| **BonaRes IOSDV Rauischholzhausen** | Long-term organic nitrogen fertilization dynamics | `doi:10.20387/bonares-9vjf-7h07` |
| **Flanders 15-cm VWC Archive** | Daily volumetric soil water content & $ET_0$ sensor telemetry | `doi:10.48804/FQAAAM` |
| **USDA-ARS R.J. Cook Agronomy Farm** | Spatio-temporal soil water content across 42 field locations | `doi:10.15482/USDA.ADC/1349683` |
| **PCSE 6.0.13 / WOFOST 8.1 SNOMIN** | Reference mechanistic crop–soil simulation engine | Wageningen University & Research |

---

## 7. Manuscript & Submission Files

- **`HMOAS_Clean_Manuscript.docx`**: Final submission-ready manuscript for Elsevier *Computers and Electronics in Agriculture* (37 post-2023 references, native OMML equations, zero review markup).
- **`HMOAS_Corrected_Manuscript.docx`**: Marked-up copy retaining internal verification notes cross-referencing the simulation codebase.
- **`Elsevier_CEA_Submission_Package/`**: LaTeX source package and compiled submission assets.

---

## 8. Citation

If you use this codebase, benchmark archive, or manuscript in your research, please cite:

### BibTeX
```bibtex
@article{machavarapu2026hmaos,
  title   = {Provenance-Gated Agronomic Retrieval and Checkpointed Maximin Rollout Control for Multi-Zone Organic Crop--Soil Digital Twins},
  author  = {Machavarapu, Lalith and Vemana, Rakesh and Yaddanapudi, Kavya Sai and Deepthi, Y. P.},
  journal = {Computers and Electronics in Agriculture},
  year    = {2026},
  note    = {Submitted manuscript}
}
```

### Text Citation
> Machavarapu, L., Vemana, R., Yaddanapudi, K. S., & Deepthi, Y. P. (2026). Provenance-Gated Agronomic Retrieval and Checkpointed Maximin Rollout Control for Multi-Zone Organic Crop–Soil Digital Twins. *Computers and Electronics in Agriculture* (Submitted).
