# HMAOS: execution sequence for the next research stage

27 October 2026. This is a research protocol and progress record, not a submission-readiness declaration or a new manuscript.

## 1. Finish and verify the inputs — in progress

Completed in this stage:

- Expanded all 191 Iowa operation cells into 256 dated events. Preserved original cell references, values, year conventions and annotations. Twenty-eight events have annotations. Parsing dates does not resolve every crop assignment, replanting consequence or fertilizer rate.
- Confirmed that PCSE 6.0.13 SNOMIN consumes initial ammonium and nitrate as **kg N/ha per layer** and internally converts these to kg N/m². The conflicting abbreviated provider documentation must not drive a molar conversion of values already expressed as N.
- Added explicit nitrogen-mass conversion and soil-profile depth matching. Missing or out-of-profile observations cannot silently become zero or be extrapolated.
- Downloaded CIRAD management and fertilizer inputs: 28 crop-management records, 62 characterization records and 196 amendment-amount records. No crop or soil outcome workbooks were acquired. The downloaded management table has no delivered-water records; fertilizer chemistry lacks measured NH4/NO3 fractions and has no samples for cycles C4/C5. These tables alone cannot validate the full water–nitrogen–crop simulator.
- Retrieved the German IOSDV trial metadata. Verified response identifiers against requested identifiers; one mismatched server response was retained and replaced for use by a matching retry. No measured target rows were opened.

Current preferred candidate: IOSDV Rauischholzhausen, initially **winter wheat under documented mineral and organic amendment treatments**. This is a model-validation case, not proof of organic certification or whole-farm automation. The source explicitly classifies the trial as conventional farming with organic-fertilizer treatment factors.

The user will download the original BonaRes CSV archive. Instructions and exact table names are in `output/cea_inputs_20261027/BonaRes_download_instructions.md`. Preserve the archive, README, metadata and units. Acquisition is not complete until file hashes, table identities, keys and record coverage have been checked.

### Input eligibility before any crop fit

For each candidate site–season–treatment, require: plot and treatment mapping; crop/cultivar; sowing/emergence and harvest conventions; daily weather variables and units; soil depths and supported hydraulic properties; initial water and mineral N; dated amendment amounts and mass basis; explicit management-event missingness; and observed yield moisture basis. For organic mineralization, record composition, mineral fractions and decomposition assumptions separately. Unsupported values must remain uncertain rather than being selected to improve reserved yields.

Also check: whether climate data are daily and complete; whether soil measurements cover the simulated root zone; whether irrigation is explicitly absent or merely unrecorded; and whether measured nitrate is a concentration, stock or drainage load. Profile loss is not automatically a tile-drain observation. Yield measurements alone cannot validate soil-water dynamics.

**Advance only when the available observations support the process being tested.** If only harvest is supported, evaluate harvest prediction with stated input uncertainty and do not claim soil-water validation. If the necessary inputs remain unavailable, change the validation dataset or narrow the claim.

## 2. Reserve outcomes before inspecting them — reservation recorded; model protocol not frozen

Provisional target: winter-wheat harvest prediction at IOSDV. Based only on the catalog's 1984–2020 extent, reserve **all 2016–2020 harvest-year outcomes** across every treatment and plot. Use 1984–2012 for model development and 2013–2015 for development-stage model selection. Assign winter crops by harvest year, not sowing year. Keep every treatment/replicate from a year in the same partition.

This is a local, timestamped reservation, not an externally preregistered study. Actual record availability is still unknown. Eligibility checks must use input completeness and record identifiers, not observed yield values. Document any coverage-based amendment before target values are exposed. Do not substitute a convenient year after seeing its error. Downloaded mixed archives may be stored intact, but the analysis loader must withhold reserved outcome columns. Schema and dates may be inspected without exposing target values.

Earlier Texas/cotton experiments, the PCSE example and all controller demonstrations remain development evidence. Iowa published aggregate results were already read. No dataset becomes a fresh independent test simply by changing its label.

## 3. Calibrate and test the crop–soil model — waiting for eligible records

1. Fix the observation operators: harvest dry-matter conversion, exact layer-overlap weights, sampling dates/times and allowable time tolerance. Unknown times require an explicit sensitivity analysis; choose no tolerance by minimum error.
2. Reconstruct measured management and continuously account for preceding-crop residues where relevant. Initial states and spin-up must not use future test measurements. Do not reset every season to an observed end-of-season state.
3. Establish uncalibrated-model and simple development-only prediction baselines. Soil and organic-material properties need source support. Calibrate a small, identifiable parameter set within independently justified bounds; determine that set from input availability and development diagnostics.
4. Check phenology, crop harvest and measured soil trajectories jointly where available. Check conservation of water and nitrogen and inspect failures rather than fitting harvest alone.
5. Before test release, freeze code, parameters, uncertainty distributions, exclusion rules, metrics and practical error tolerances. Numerical acceptance thresholds are **not yet finalized**; they must be justified using agronomic purpose, observation precision and development evidence.
6. Evaluate reserved outcomes once. Report RMSE, MAE and bias, errors by season/treatment, interval coverage and sample counts. Summarize uncertainty at the season/site level; repeated plots and days are not independent farms. Five reserved years alone provide limited evidence and cannot establish transfer across sites.

The model's applicability decision must remain separate from the later controller-superiority decision. Failure consumes the test; subsequent repairs belong to development.

## 4. Implement a defensible candidate method — specification, not an established novelty

Retain agents for provenance, crop/soil state, organic-input eligibility, resource allocation and explanation. Use numerical optimization for the action choice. The local language model may propose candidates and explain them, but cannot override resource constraints, supply missing field measurements or invent fertilizer permissions.

Candidate research contribution: allocate a finite crop-simulation budget among feasible actions while accounting for uncertainty in organic nitrogen release and the age/availability of observations. The existing maximin selector can rank joint plans, but its utilities must come from audited crop rollouts before an agricultural advantage can be tested.

Required implementation: event-time-safe observations; source-backed uncertainty scenarios; common crop/weather scenarios across compared actions; physically reconciled resource debits; explicit fallback/abstention; and a complete trace from evidence to proposal to simulator evaluation to chosen action. Real forecast information must be dated. Realized future weather may be used only for labelled retrospective/oracle experiments, never presented as operational forecast availability.

## 5. Freeze and compare fairly — waiting for Steps 3 and 4

Baselines: fixed schedule; capped rule; capped rule with the identical evidence gate; deterministic predictive control; random/systematic candidate search; and a suitable surrogate-based search if justified by the action space. Equalize information, permissions, crop, area and resource budgets. Compare both equal simulator-call budgets and total computational cost.

Prespecify paired constrained-decision regret at a fixed simulation budget as the candidate primary planning metric. Any oracle is an offline reference and is labelled accordingly. Keep feasibility violations, advice coverage, missed opportunities, queries/delays and simulated crop/resource outcomes as separate metrics. Practical superiority margins and adequate independent sample size remain to be justified from development evidence before the comparison is frozen.

Run retrieval off/on while keeping the planner fixed. Run GenAI proposal off/on separately. Compare flat and hierarchical orchestration only if that is a claimed contribution. More roles, more text or more simulator calls are not themselves evidence of a better method.

Use a genuinely new setting as well as reserved years. The current metadata candidates do not yet provide two eligible, independently validated sites. If baselines win, keep the result and narrow the contribution.

## 6. Prepare submission materials — after the evidence review

Rebuild tables, figures and abstract numbers from one verified results artifact. Maintain per-sentence source support, source licenses, failed experiments, input and model hashes, environment locks and executable reproduction instructions. Distinguish observed outcomes, model predictions and constructed software tests in every relevant caption.

Final author order, corresponding author, funding, competing interests, author contributions and all-author approval remain author decisions. A field-intervention claim is outside the current laptop-only evidence. A successful simulated comparison would support a bounded methods/simulation contribution; journal acceptance or review rounds cannot be promised.

## Evidence files and verification

`output/cea_inputs_20261027/iowa_normalized_events.json`, `nitrogen_unit_audit.json`, `cirad_input_screen.json`, and `bonares_metadata_identity_audit.json` contain this stage's auditable findings. `test_log.txt` records **121 passing tests**, including six new input/observation tests. These test software behavior, not scientific validity.

Rebuild the local input audit using `PYTHONPATH=src .venv-twin/bin/python tools/audit_cea_input_resolution.py`. It reads input records and metadata only, not measured crop target files. The 26 October experiment outputs and report were preserved.

## Primary sources

- IOSDV source and license metadata: https://doi.org/10.20387/bonares-9vjf-7h07
- CIRAD source data: https://doi.org/10.18167/DVN1/CHZ81W
- Iowa crop-code and yield-basis metadata: `data/raw/cea_twin_20261026/iowa/Metadata_Yield.csv`.
- Installed PCSE 6.0.13 `soil/snomin.py`: source hash and supporting lines in `nitrogen_unit_audit.json`.
