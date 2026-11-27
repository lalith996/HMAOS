# HMAOS crop and farm simulation stage review

Report completed 27 October 2026. Experiments and source screening were performed in the 26 October stage. Status: engineering reconstruction and development evidence, not submission readiness.

## Completed and checked

- Pinned PCSE 6.0.13 in a separate Python 3.13 environment. Existing research environment and frozen SAT evidence are retained.
- Reconstructed the upstream WOFOST 8.1 plus SNOMIN example, with 4 soil layers and actual crop growth/harvest states. Ran three 169-day action-response probes.
- Built typed evidence, action, resource-budget and proposal checks, and an exact finite maximin selector. The selector's utility vectors have software tests; they are not yet supplied by validated crop rollouts.
- Ran a local Qwen model before simulated irrigation in a full-season loop. Kept every action, prompt, response, date and water debit.
- Compared a capped rule, an unguarded GenAI controller and a post-hoc threshold-guarded controller under common inputs and a 240 mm cap. Kept unfavorable results and original source versions.
- Repaired above-threshold action permission. The repair cannot prevent the model from declining a permitted action.
- Audited Iowa management records: 191 operation cells, 140 header-year/month-day interpretations, 51 unresolved string entries. Raw outcome files were not acquired.
- Passed 115 software tests, including 8 new tests for the new policy components.
- Built a journal-style report with 7 original evidence diagrams/plots, 4 implemented algorithms, numerical tables, 9 checked sources and a claim-to-reference audit.

## Results that control the next decision

| Controller | Irrigation mm | Simulated storage dry matter kg/ha | Threshold disagreements | Above-threshold irrigation |
|---|---:|---:|---:|---:|
| Capped rule | 160 | 15164.9 | 0 | 0 |
| GenAI before repair | 240 | 16251.4 | 12 | 12 |
| GenAI with threshold guard | 100 | 13538.2 | 6 | 0 |

These are uncalibrated example results, not measured farm outcomes. The guarded arm was developed after inspecting the first run. It is not an independent test. Higher harvest with more water does not demonstrate water-use advantage. The model should not replace a numerical planner merely to preserve a GenAI claim.

## Next work in dependency order

1. **Complete input compatibility.** Decode compound management events and replanting; resolve amendment composition and mineral fractions, rates, cultivar, soil layers, initial states and daily weather. Confirm the NH4 initial-input mass convention against the model implementation. Do not infer missing parameters by maximizing held-out yield fit.
2. **Choose an eligible measured dataset.** Iowa is a candidate, not a ready-to-run validation set. Screen another setting (for example the BonaRes IOSDV long-term fertilization archive) using metadata first. Organic fertilization does not imply organic certification. If essential observations cannot be aligned, narrow the evaluated processes or change the dataset.
3. **Freeze a model-validation protocol before target inspection.** Specify development and test site-years, moisture-basis conversion, profile-depth and measurement-time operators, missing-event conventions, metrics and acceptable errors. Published aggregate Iowa findings have already been read; disclose this exposure.
4. **Fit and check the crop–soil model.** Use development data only. Check water and nitrogen balances, temporal trajectories and harvest simultaneously. Independently evaluate once. If it fails, retain failure and consume that test as development; do not relabel it fresh after repairs.
5. **Implement the candidate scientific method.** Couple evidence-filtered action menus and physically meaningful organic-mineralization uncertainty to the numerical planner. Evaluate GenAI as a candidate proposer, not as a substitute for threshold arithmetic. No algorithmic novelty has yet been established.
6. **Freeze and compare.** Use fixed schedules, the identical-gate capped rule, deterministic predictive control, random/systematic and surrogate-based search. Equalize information, action permissions and simulator budgets; additionally compare complete wall-clock cost. Factor retrieval off/on independently of GenAI, keeping the planner fixed.
7. **Report once.** Primary candidate: paired constrained-decision regret at a fixed simulation budget. Justify practical margins and sample size from development evidence. Report site-season effects and failures; do not count seeds as farms. If strong baselines prevail, narrow the paper rather than manufacture superiority.
8. **Submission assessment.** Only after the above, reassess CEA or SAT fit, complete author declarations, source licenses and an external scientific review. No acceptance or review-round promise is possible.

## Reproduction

Run `scripts/reproduce_cea_twin_stage.sh` from this repository. It rebuilds the audit, figures and report from saved outcomes and verifies consistency. It does not query Qwen or overwrite experiment outputs. The report builder requires the bundled document Python runtime; paths can be overridden with `HMAOS_TWIN_PYTHON` and `HMAOS_DOCUMENT_PYTHON`.

For new experiments, work in a separate run directory or copied project, use the supplied environment lock and preserve the first-run output files. `run_cea_closed_loop_demo.py --guarded` is a development replay and must not be described as a fresh independent evaluation.

## Exposure ledger

- Earlier Texas and 2023 cotton evidence: consumed development evidence.
- Upstream PCSE example and all runs here: development/engineering evidence.
- Iowa: catalog, paper abstract/aggregate conclusions, management and metadata inspected. Raw yield and nitrate target files not acquired. No frozen split exists yet.
- CIRAD and BonaRes candidates: metadata screening only; no target validation run reported.
