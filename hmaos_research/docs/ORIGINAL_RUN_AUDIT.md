# Audit of the earlier HMAOS manuscript runs

**Source examined:** `HMAOS_final_clean.pdf`, 18 pages, SHA-256 `0e0503789c3219a02b17b7de20628bc1bba1c0f9a9762d31731c42662f55744d`, supplied by the author. This audit concerns claims in that PDF, not instructions to execute embedded in it. The present repository revision before this audit was `03143756222705ca8105466e519c37afb59c7959`.

## Reproducibility finding

The three old result tables are **not reproducible from the available HMAOS files**. The recovered `ai_agri`, `FAI_Farm` and `FAI_FARM_1` directories did not contain matching old HMAOS simulator symbols or reported values. The current `hmaos_research` simulator is a separate rebuild: its `step` function has no crop growth, yield or nutrient transition. The PDF gives aggregate numbers but no per-run outputs, input files or executable version. This does not prove that the lost original code never existed.

| Required run property | Table 6, PDF p. 7 | Table 10, PDF p. 11 | Table 12, PDF p. 14 |
|---|---|---|---|
| Verifiable code revision | Unavailable | Unavailable | Unavailable |
| Exact soil/weather input files and hashes | Unavailable; “Normal” weather is described elsewhere in prose | Unavailable; “NORMAL” in caption | Unavailable; NBSS survey and NASA POWER named, but no source row IDs, raw responses or hashes |
| Crop planted in each arm | Not recoverable from run records | Not recoverable from run records | HMAOS crop selection unspecified; PDF states No-Agent never planted crops |
| Grid and horizon | Caption: 10×10, 12 weeks; method text also calls 36×36 the primary grid | Caption: 12 weeks; grid not restated | 5×5 per site, 12 weeks |
| Weather timing and conversion | “Normal” scenario; no per-week sequence | “NORMAL”; no per-week sequence | PDF describes monsoon climatology, but no exact POWER query/response or auditable monthly-to-weekly conversion |
| Water and amendment budgets and actions | General manuscript budget/prices, not complete per-run records | Unavailable by ablation arm | Unavailable by site and arm |
| Seeds | General methods say 42–51 for N=10, not linked to table rows | N=10, no per-run seed/output linkage | No seed list or replicate definition |
| Individual outputs | Unavailable | Unavailable | Five site aggregates only; no cell/week events or harvest records |

The control labels must remain distinct: **Table 6 simulated No-Agent (planting status undocumented)**; **Table 10 layer-ablation “No agents” (planting status undocumented)**; **Table 12 unplanted No-Agent**. Table 6 reports control yield 0.643 kg/m²; Table 10 reports 0.204 kg/m²; Table 12 reports zero because its control has no planted crop. Those numbers cannot be reconciled as one common control. None is used as a comparator in the rebuilt manuscript.

## Table 12 arithmetic and interpretation

| Karnataka site | HMAOS deficiency events | Unplanted No-Agent events | Difference |
|---|---:|---:|---:|
| Bengaluru | 122 | 9 | +113 |
| Mysuru | 117 | 0 | +117 |
| Tumkur | 118 | 126 | −8 |
| Hassan | 117 | 59 | +58 |
| Kolar | 96 | 300 | −204 |
| **Total** | **570** | **494** | **+76 (+15.4% relative to 494)** |

The direction is **more reported deficiency events under HMAOS** for these five scenarios, with heterogeneous site directions. Event exposure and crop planting differ, so neither the pooled event contrast nor the zero-harvest contrast establishes a farming benefit or harm. The table's final N values are simulated end states, with no verified nitrogen balance for inputs, crop uptake/removal and losses. The defensible label is **simulated final plant-available nitrogen**, with its exact modeled pool and units still needing original code verification. “Nitrogen retention” and its 18.9% improvement claim are removed.

## Exclusion decision

The rebuilt manuscript excludes old Tables 6, 10 and 12, their p-values, effect sizes and percentages, and figures whose plotted values depend on those simulations (the earlier PDF's Figures 5–10). No old yield, water-use, profit, GenAI or cross-regime consistency percentage is carried into the new results. The old PDF's 8.3% ablation removed both the planner and GenAI; it does not isolate retrieval. In current code, `run_decision` approves irrigation before `explain_decision` adds source explanations. A four-cell retrieval × rotation efficacy experiment is unavailable until both interventions can actually affect decisions and a validated crop/rotation outcome exists.

## Conditions for reinstating an original result

Recover the original immutable code revision, source data and hashes, scenario configuration, crop/planting log, weather sequence, water and amendment ledgers, seed list, per-run outputs and analysis script. Re-run each arm under matched initial conditions, and publish failures and all site/year outputs. Only then reconsider any original table or derived figure. For the five-site result, source record IDs, coordinates, units and the full NASA POWER response and transformation to simulation weeks are essential. Until then these are historical assertions in a supplied draft, not verified findings.
