# Claim-to-evidence matrix for manuscript editing

## Current update: 1 October 2026

The completed evidence replay, fair gated comparator, calibrated crop-response holdout and irrigation/retrieval factorial are reviewed in [OCTOBER_RESEARCH_REVIEW.md](OCTOBER_RESEARCH_REVIEW.md). They replace the earlier next-step status below: 7,360 natural decisions, 19.7% coverage, exact equivalence with the equally gated rule, failed crop-yield baseline comparison, and no retrieval advantage. The crop model is unvalidated for intervention planning. The main manuscript now addresses evidence sufficiency; a controlled farm/greenhouse intervention and independent agronomic labels remain unavailable. Earlier component findings below remain historical evidence, including negative transfer results.

| Potential sentence | Evidence file | Allowed wording | Status |
|---|---|---|---|
| The package ingests public soil, treatment, harvest and weather records with provenance | `results/source_audit/source_audit.json`; raw manifests | State exact sources, counts, units and discrepancies | Supported |
| Historical treatment labels improve harvest prediction in some crops | `results/historical_prediction/benchmark.json` | Descriptive prediction only, crop-specific, with year-block intervals | Supported with limits |
| Weather and soil features improve future yield prediction | `results/preplant_prediction/preplant_benchmark.json` | Report mixed results; full model is worse for lettuce and tomato | Broad improvement claim rejected |
| A basic water-balance rule predicts measured maize soil-water deficit better than persistence | `results/water_validation/water_validation.json` | One-step 2013 treatment-level validation, measured starting state | Supported with limits |
| Calibration improves the water rule | Same file | Report 13.00 versus 13.02 mm and a treatment-block interval crossing zero | Material gain unsupported |
| The water twin runs accurately for a whole season without new observations | `results/digital_twin_replay/report.json` | Report open-loop 29.60 mm MAE versus 23.77 mm initial-state persistence | Rejected on this dataset |
| Measurement updates improve retrospective deficit tracking | Same file; `results/digital_twin_replay/predictions.jsonl` | Every-measurement 12.91 versus 23.67 mm equal-information persistence; one Colorado site and recorded future inputs | Supported as limited state reconstruction |
| Seven-day updating is optimal for deployment | Same file | Cadence analysis is exploratory after 2013 inspection; require new site or season | Unsupported |
| The fixed rule generalizes across crop and season | `results/sunflower_transfer/report.json`; [protocol](SUNFLOWER_TRANSFER_PROTOCOL.md) | Same-site sunflower test: 18.17 vs 20.63 mm with updates, year-block interval crosses zero; 62.92 vs 25.86 mm open-loop | Broad generalization rejected |
| The fixed rule transfers to another farm with operational weather inputs | `results/bushland_transfer/report.json`; [protocol](BUSHLAND_TRANSFER_PROTOCOL.md) | Texas Hargreaves updated-state MAE 26.64 vs 17.03 mm persistence over 28 targets; no-refit failure | Rejected |
| Measured future ET rescues the Texas water-state test | Same report | Diagnostic 16.96 vs 17.03 mm updated-state MAE; observed ET is not an operational forecast | Meaningful advantage unsupported |
| Adaptive HMAOS irrigation increases crop yield or profit | None | No claim | Blocked by absent intervention data |
| HMAOS restores soil carbon or nutrients | None | No claim | Blocked by absent intervention data and calibration |
| All 18 agents operate in the field | `src/hmaos/agents.py`; `src/hmaos/engine.py` | Roster of 18 roles; only irrigation decision subset is executable, other roles gated | Full-operation claim rejected |
| Retrieval makes advice agronomically correct | `src/hmaos/retrieval.py`; `docs/evidence.json` | Source-linked traceability only | Correctness claim unsupported |
| The 1 m² grid or multi-agent idea is new | [Prior-art scan](PRIOR_ART_AND_NOVELTY.md) | Do not claim this as standalone novelty | Rejected |
| Indian weather-driven software decisions respect a stated water limit | `results/india_reliability/report.json`; Pune POWER manifest | State 31 weather days, 8 raw-over-budget days, zero approved violations; soil and ET assumed | Supported as an engineering check only |
| The evidence gate refuses malformed inputs in controlled cases | `results/decision_benchmark/report.json`; [protocol](DECISION_BENCHMARK_PROTOCOL.md) | 496 of 496 faulted cases abstained; faults mirror the input contract and field evidence is synthetic | Supported as a software regression check |
| HMAOS allocates water better than a simple capped rule | Same report and `cases.jsonl` | Valid-case action vectors identical on 124 fixtures | Rejected |
| A planted HMAOS scenario improves crop yield or water state | `results/planted_comparison/report.json`; `daily_planted_trace.jsonl` | Four tomato-labelled cells receive the same weather, soil and cap; HMAOS, simple cap and equal-use fixed daily schedule have identical simulated water states; no harvest model | Farm benefit unsupported |
| Retrieval improves irrigation or rotation outcomes | `results/retrieval_effect/report.json`; `src/hmaos/engine.py` | Retrieval on/off changes citation links but leaves approved actions and water states identical; rotation planner unavailable | Agronomic effect unsupported |
| Original PDF Tables 6, 10 and 12 are reproducible HMAOS outcomes | [Original run audit](ORIGINAL_RUN_AUDIT.md) | Exclude all three and their dependent figures/percentages | Rejected pending original run records |
| OGD India mandi prices improved recommendations or revenue | No retrieved market records or HMAOS sales | No claim | Unsupported |
| The Kaggle archive provides a continuous daily Pune tomato series | `results/india_market_archive/audit.json` | 333 rows on 69 distinct dates; do not claim daily continuity | Rejected |

This matrix is a release gate: every numerical manuscript statement must link to the [verified results snapshot](VERIFIED_RESULTS.json), a saved result, source manifest and code digest. `tools/check_manuscript_results.py` checks the main tables and abstract anchors before Word export. A result from a counterfactual scenario must be labelled as such in its sentence, table and figure caption. The [site/year breakdown](SITE_YEAR_RESULTS.md) retains failures.
