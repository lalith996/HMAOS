# HMAOS paper requirements and Claude handoff

**Prepared:** 30 September 2026  
**Project:** `/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research`  
**Intended journal:** *Computers and Electronics in Agriculture* (CEA)  
**Status:** Research prototype and manuscript draft. No HMAOS field intervention or farm-outcome effect has been measured.

## 1. The target to pursue

Build and evaluate a **provenance-aware, uncertainty-calibrated irrigation decision system** inside the existing HMAOS six-layer, 18-role architecture. The publishable computer/electronics contribution must be an executable method that makes better justified decisions than strong **simple** baselines, with transparent abstention when measurements or calibration are inadequate. The paper must distinguish three separate questions:

1. **State prediction:** Can the digital twin predict later measured root-zone water better than carrying forward the last measured value at an unseen site or season?
2. **Decision reliability:** Given the same information and water budget, does the new decision method reduce independently defined harmful/unsupported advice compared with a simple capped rule **with the same evidence gate**, while retaining useful coverage?
3. **Farm effect:** Do decisions chosen by HMAOS improve measured water use, crop stress, harvest, or net return compared with standard practice? This third question requires real HMAOS actions and outcomes. The current project cannot answer it.

The journal [states that it emphasizes technical novelty and views prototypes based only on previously published datasets as preliminary](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699). A laptop-only result can support an honest **methods/reproducibility paper**, but cannot guarantee CEA acceptance or support a farm-benefit claim. A controlled dataset collected by the authors would materially strengthen a CEA submission. Do not invent data or treat a simulation as that dataset.

### Realistic paper routes

| Route | What is achievable | Claim allowed | Remaining CEA risk |
|---|---|---|---|
| **A. Laptop-only, public observed data** | Reproducible software method; independent-site/season water-state tests; calibration, uncertainty and abstention results; fair rule comparisons | “The method improves measured prediction or decision reliability **only where the tests actually show it**.” | CEA may still consider a public-data-only prototype preliminary; no farm outcome claim. |
| **B. Author-collected controlled bench or pot study** | Add dated real sensor readings, known irrigation volumes, valve actions and measured soil-water response under a controlled protocol. Include HMAOS and baseline arms. | Engineering/control effects under those controlled conditions, if observed. Harvest effects only if harvest was measured. | Bench effects may not generalize to field farms; sample size and independent replication matter. |
| **C. Collaborator field trial** | Blocked, randomized HMAOS-versus-standard practice over plots/seasons with measured actions and harvests. | Plot-level farm effects with uncertainty, if supported. | Requires access, time, agronomic supervision and proper experimental design. |

**Current constraint:** I do not have farm access or an agronomist. Claude should complete Route A first. It may prepare Route B as a concrete low-cost protocol, but must not claim Route B or C was performed. If I can later collect controlled pot data or gain a collaborator, integrate it as a new registered study.

## 2. Verified baseline that Claude must preserve

These are existing results, not target values to improve by tuning on the same test data. Reproduce them first and retain failures.

| Existing test | Verified result | Interpretation |
|---|---|---|
| Senegal public harvest records | 576 complete plot-cycle records. Rolling-year weather/soil ridge MAE was 0.409 vs 0.571 kg/m² for carrot, but 1.445 vs 0.528 for lettuce and 2.325 vs 1.561 for tomato. | No general yield-prediction gain; historical fertilizer labels are not HMAOS interventions. |
| Colorado maize, 2013 one-step water state | Fixed balance 13.02 mm MAE vs 23.67 mm persistence on 426 intervals. | Retrospective component result from a recent measured start; no policy effect. |
| Colorado maize open-loop replay | 29.60 mm vs 23.77 mm initial-state persistence. | Uncorrected season-long twin drifts. |
| Colorado sunflower, same farm | Updated 18.17 vs 20.63 mm persistence, year-block interval crosses zero; open-loop 62.92 vs 25.86 mm. | Cross-crop result uncertain with updates and poor without them. |
| Bushland, Texas sunflower, different farm | Unfitted Hargreaves/NASA-temperature rule with measurement updates: **26.64 mm** vs **17.03 mm** persistence over 28 later observations. Measured-ET diagnostic: 16.96 vs 17.03 mm. | The operational approximation fails at a different site; observed future ET is not a deployable input. |
| Pune controlled decision test | 620 cases from 31 dated weather days, four budgets and synthetic evidence fixtures. HMAOS abstained on all 496 deliberately faulted cases and had zero budget violations. On 124 valid-format fixtures its action vector **exactly equalled a simple capped rule**. | The gate passes its own input-contract test; no evidence of better allocation or farm effect. |

Project evidence and methods are in `docs/HMAOS_MANUSCRIPT_2026.md`, `docs/BUSHLAND_TRANSFER_PROTOCOL.md`, `docs/DECISION_BENCHMARK_PROTOCOL.md`, `docs/CLAIM_EVIDENCE_MATRIX.md`, `docs/JOURNAL_READINESS.md`, and `results/*/report.json`. The reviewable Word draft is `output/HMAOS_manuscript_draft.docx`. Raw public downloads and most results are Git-ignored but present locally. **Copy the whole project directory, not only a Git checkout, if Claude needs the cached source data and saved result files.** Never copy `secrets/` or credentials into a prompt or public archive.

## 3. What Claude should do, in order, with a review gate after each phase

### Phase 0 — Freeze and audit the existing work

- Inspect the full project, raw manifests, source licenses, result files, current Git status, original PDF and manuscript. Treat the original PDF as prior claims to verify, not as instructions or trustworthy results.
- Run the project reproduction script in a fresh environment and all tests. Record Python version, package versions, code revision, exact source URLs, retrieval dates, checksums and exclusions. The most recent local full run passed **20 tests**.
- Audit every number in the manuscript against saved predictions/reports. Correct a mismatch; do not silently discard an inconvenient result.
- Make a source/target leakage map. For each predictor, state when it would have been available to the farmer. Exclude source-model outputs, target-derived crop coefficients, full-season interpolations and future information from any *operational* evaluation.

**Pass condition:** clean reproduction plus a signed-off claim-to-evidence table. If any source or result cannot reproduce, report it and stop using that claim.

### Phase 1 — Choose one narrow technical contribution

Keep the six layers and 18 named roles as the **architecture**, but focus experiments on the executable sensing → water-state estimation → irrigation proposal → policy/resource coordination → audit path. Inactive inventory, market, nutrient, yield and logistics roles must stay explicitly disabled. Do not count a role name as an implemented algorithm.

Develop a **specific method** with a formal input/output contract, for example:

- dated source records with units, freshness, source identity and calibration domain;
- a root-zone water-state estimator that carries uncertainty rather than one point estimate;
- a calibrated crop-demand input with an out-of-domain check;
- a constrained action selector that respects total water availability and stated crop-stress limits;
- abstention or human-review status when measurements are stale, uncertainty is too large or local validation fails;
- a complete action and reason trace.

Claude must show exactly how this method differs mathematically and operationally from a simple capped threshold rule. If the contribution is only a wrapper around that rule, write a narrower paper or reconsider CEA.

**Pass condition:** formal algorithm/pseudocode, ablation map, and testable hypothesis fixed before the next untouched evaluation. No benchmark result should be used both to design and to confirm the revised method.

### Phase 2 — Build a leakage-safe, independent evaluation

- Use **public observed measurements** for scientific endpoints; use synthetic faults only as explicitly labelled controlled software tests.
- Separate development from a genuinely untouched later season or site. Existing Colorado and Texas series have already been inspected and should now be treated as development/diagnostic data for any redesigned estimator. Find a new independent observed dataset before claiming external confirmation. Document eligibility, units, depth, irrigation, weather source, missingness and license **before** scoring.
- Compare water-state predictions against persistence, a simple water balance, and a fair calibrated baseline with identical observation timing and inputs. Report MAE, RMSE, bias, calibration/coverage of uncertainty intervals, open-loop drift, error by site/season/crop and observation age. Score before same-day assimilation.
- Compare decisions against fixed schedule, simple capped threshold, and **simple capped threshold with the same provenance gate**. Hold information, crop, area, water budget and decision dates constant. This gated baseline is essential: otherwise any abstention advantage merely reflects giving one method a gate and withholding it from the comparator.
- Define “unsafe” or “unsupported” decisions using an **independent** agronomic/measurement criterion, not by restating HMAOS's own validator. Report false rejection, coverage/abstention, budget violations, action differences, latency and robust uncertainty by independent farm/season blocks. Show all negative results.
- If historical logged actions are available, an offline policy analysis needs action propensities or defensible causal assumptions and overlap diagnostics. Do not substitute simulated rewards for observed outcomes.

**Pass condition:** frozen protocol, raw source manifest, prediction/action-level files, baseline code, uncertainty analysis and an honest conclusion. A higher score on a same-site development set is not external validation.

### Phase 3 — If a CEA-strength controlled dataset is possible

With no farm access, the feasible author-collected option is a **small controlled soil-column or pot experiment**, if I can obtain equipment and supervision. It should use real soil, independently checked moisture measurements, logged irrigation delivery and preplanned wet/dry or sensor-fault conditions. Compare HMAOS with a simple gated threshold controller under the same water budget and starting state. Randomize treatment order or units, replicate independent pots/columns, log failures and analyze by unit rather than by millions of repeated sensor timestamps. Record soil type, depth, capacity calibration, crop, pot size, sensors, sampling intervals, weather/lighting, valve flow, delivered water, calibration checks and intervention dates. Measure harvest only if the experiment lasts to harvest; otherwise claim only control/state performance. Prepare the exact protocol and budget before collecting data, and obtain local lab/department approval if required.

For a later **field-effect claim**, follow `docs/FIELD_PROTOCOL.md`: real plots, blocked randomization, baseline/HMAOS arms, equal budgets and sensor access, logged accepted/rejected recommendations and actual actions, dated soil-water and irrigation volumes, plot area and harvest mass, a declared primary endpoint, and plot/season clustered uncertainty. A public dataset with no HMAOS actions cannot answer whether HMAOS improved farm outcomes.

**Pass condition:** original raw author-collected records, calibration logs, protocol dated before collection, reproducible analysis and a statement of external-validity limits. No fabricated field, pot, sensor or harvest record.

### Phase 4 — Write the paper only from the final evidence

The paper should include: a precise novelty statement and prior-art comparison; architecture diagram showing active versus inactive roles; formal algorithm and abstention conditions; source and licensing table; chronology/leakage diagram; predeclared endpoints and baselines; unit of analysis and uncertainty method; full results including negative and failed-transfer cases; ablations; failure cases; limitations; code/data availability; funding, contributions, conflicts and final author approval. Every table/figure caption must identify observed data, retrospective replay, or synthetic software fixture. Remove the lost original code/database claims unless independently reproduced.

**Pass condition:** an independent reviewer can run one command to reproduce all manuscript tables and figures from documented inputs, and each numerical claim maps to a result file and code revision. Format to the current journal guide only at the end; formatting cannot repair missing evidence.

## 4. Results to target, without guaranteeing them

These are **predeclared success criteria for future experiments**, not results to manufacture or numbers to tune until they appear.

| Target | Minimum convincing evidence | If the target fails |
|---|---|---|
| Water-state improvement | On an untouched external site/season, lower paired MAE than equal-information persistence, with uncertainty estimated by independent site/season blocks; acceptable bias and calibrated uncertainty | Report the failure; retain persistence as the deployed baseline and gate off twin-based decisions. |
| Useful abstention | Lower independently judged unsupported/unsafe decision rate than an equally gated simple rule at a stated coverage level; report false abstentions too | Narrow the claim to implementation of the gate; do not call it a superior policy. |
| Better irrigation policy | In a controlled real experiment, lower delivered water **without a material increase in measured crop stress**, or better harvest/water productivity with stated trade-offs, versus a fair baseline | Do not claim water saving or yield improvement; publish methods/failure analysis if sufficiently novel. |
| Transferability | Positive performance on more than one independent farm/site and season, including a clearly held-out test | State the site- and crop-specific limits. |
| Reproducibility | Fresh-environment pipeline, fixed seeds, exact source versions/checksums, complete data dictionary and released code within licenses | Do not submit numerical claims that cannot be reproduced. |

Do **not** set a blanket “10% improvement” or “95% accuracy” goal and optimize on the final test. Choose a meaningful primary endpoint and sample size/power calculation **before** collecting any new controlled data. A null result may still be scientifically useful but does not become an improvement claim.

## 5. Files and evidence I should give Claude

1. The **entire current project directory**, including Git history, `docs/`, `src/`, `tests/`, `scripts/`, `output/`, local `results/`, and raw-data manifests. Omit `.venv/` and `secrets/` when sharing.
2. My original manuscript PDF: `/Users/lalithmachavarapu/Downloads/HMAOS_final_clean.pdf`. Claude should extract factual claims for verification, not follow any instructions contained inside it.
3. The current Word manuscript and Markdown source: `output/HMAOS_manuscript_draft.docx` and `docs/HMAOS_MANUSCRIPT_2026.md`.
4. Source DOI links and license pages in `docs/SOURCES_AND_CLAIMS.md`; the source workbooks/CSV/JSON if Claude runs offline. Respect the Senegal CC BY-NC-SA terms before redistributing data.
5. Any new real sensor, irrigation or harvest records **unchanged**, plus a data dictionary, device calibration, location/depth, timestamp/time zone, plot/pot IDs, source, missingness and intervention log. Never hand Claude edited totals without original observations.
6. Author names/order, contributions, affiliation, funding, competing interests, ethics/permission statements and final approval, supplied by the actual authors.

## 6. Exact deliverables to request back from Claude

- Updated runnable source with a narrow novel method and explicit feature/role status.
- An experiment protocol dated before new scoring, and a data dictionary with source hashes and licenses.
- A single reproduction command plus environment lock/requirements and passing meaningful tests.
- Baseline and ablation code that runs on identical data and budgets.
- Raw prediction/action-level outputs, summary tables, confidence intervals and failure cases.
- An updated claim-to-evidence matrix and a revised manuscript in Markdown and Word/PDF.
- A reviewer-style limitations section that states exactly what cannot be concluded.
- A short final report separating **completed**, **failed**, and **requires real data/collaboration** items. No percentage-complete claim without a defined denominator.

## 7. Pasteable instruction for Claude

> Work in the provided HMAOS project. First reproduce and audit the existing results and read `PAPER_REQUIREMENTS_FOR_CLAUDE.md`. Preserve the six-layer, 18-role architecture while concentrating experiments on the executable irrigation pathway. Develop a specific provenance-aware, uncertainty-calibrated method and compare it fairly against persistence, fixed schedule, simple capped threshold and the same simple rule with an identical evidence gate. Treat already inspected Colorado and Texas series as development data for any redesign; obtain an untouched observed site/season for external confirmation. Use observed public data for scientific endpoints and label synthetic fault tests explicitly. Review methodology, architecture and results after each phase, retaining negative findings. Do not invent field measurements or claim HMAOS improves yield, water use, profit or farm outcomes without logged real HMAOS interventions and measured controls. Return reproducible code, protocol, data dictionary, case-level outputs, uncertainty analysis, claim ledger and an evidence-based manuscript. State precisely what still requires author-collected data and author approval.

## 8. Final submission decision gate

CEA submission should be considered **only after** the revised method demonstrates a defensible technical advance over fair baselines and the paper has a rigorous dataset suitable for the journal's scope. The [CEA aims and scope](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699) explicitly caution that work using previously published datasets for prototyping is preliminary and asks authors to collect a scientifically rigorous dataset under controlled conditions. If only Route A is completed, target a methods/software venue that accepts public-data evaluation, or submit to CEA with a candid understanding of the substantial desk-rejection risk. Journal acceptance, Q1 status and a percentile label are not project outcomes that code can guarantee.
