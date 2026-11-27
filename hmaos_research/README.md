# HMAOS research rebuild

This is a new, auditable implementation of the manuscript's **spatial digital twin, six-layer 18-agent roster, coordinator, organic-input audit, and retrieval-grounded explanations**. It uses public, measured field-trial data and dated NASA weather. It does **not** reproduce the old paper's claimed yield, profit, or simulation results.

**Current status, 22 October 2026:** The [SAT project review](docs/SAT_PROJECT_REVIEW_20261022.md) documents the completed weather/irrigation extension, two newly reserved 2023 experiments, and a target-free [advice-service architecture](docs/SAT_ARCHITECTURE_20261022.md). The selected model failed against the strongest simple comparator in both experiments. All 103 project tests passed; the saved-decision audit and model replication passed. The [evidence viewer](output/sat_flux_20261022/index.html) provides five figures and detailed result tables. A local reviewer package is available in `output/sat_flux_20261022/HMAOS_SAT_evidence_20261022.zip`. These support a bounded retrospective benchmark, not a superior-advice or farm-outcome claim. See the [paper claim map](docs/SAT_PAPER_CLAIM_MAP_20261022.md) before using any older manuscript. Reproduce this stage with `sh scripts/reproduce_sat_flux.sh`.

Start with the [October research review](docs/OCTOBER_RESEARCH_REVIEW.md) for the current findings and remaining evidence needs. The main research question is evidence sufficiency and abstention; the role roster is context.

The [SAT readiness review](docs/SAT_READINESS_REVIEW_20261017.md) records a locally frozen, once-scored proxy-alert study on previously unused Rothamsted and Virginia agricultural sensor archives. The adaptive policy did not meet its declared across-site superiority criterion, so this package does not support a superior irrigation or farm-outcome claim. The report includes the full per-series results, exclusions, individual decisions, source hashes, timing audit, and next independent-study requirements. No manuscript was changed for this SAT stage.

The newer [cotton reserved-site review](docs/SAT_COTTON_RESERVED_REVIEW_20261017.md) defines a crop-informed 40–120 cm depletion alert from USDA-ARS soil profiles and tests a value-of-record policy at separate held-back Maricopa fields. The prespecified advantage failed in all three reserved experiment-years against the best simple rule. The frozen protocol, source hashes, dated decisions, audit and figure are retained in `output/sat_cotton_reserved/`. This is an offline alert result under simulated reporting delays; it does not demonstrate better yield, irrigation or profit, and no manuscript was revised for this stage.

The latest [evidence-value external review](docs/EVIDENCE_VALUE_EXTERNAL_REVIEW.md) documents a frozen cost-sensitive advice policy tested with public soil-moisture observations in Karnataka and Germany. The policy does **not** beat the strongest simple query baseline under the prespecified criterion. The German annual-workbook parser repair and the unchanged first-run Karnataka result are preserved separately. These are offline advice-reliability results, not measured irrigation or crop outcomes; no manuscript was edited in this stage.

The [replacement-site and novelty review](docs/REPLACEMENT_SITE_AND_NOVELTY_REVIEW.md) screens independent soil-retention inputs at 30 public site identifiers, preserves the lack of eligible 160 cm profiles, and adds a frozen external agricultural citation-search test. Standard BM25 improves source-document hit at the first chunk from 26.5% to 44.9% across 98 usable questions. This is a component improvement; physical validation, action benefit and scientific novelty remain unresolved. Run `bash scripts/reproduce_replacement_screening.sh` and `bash scripts/reproduce_external_retrieval.sh` to replay this stage without manuscript generation.

The [independent reliability research review](docs/RELIABILITY_RESEARCH_REVIEW.md) adds Belgian held-out prediction targets and an external Cook Farm online-calibration study. Both retain transfer/coverage failures and strong simple comparators. Install `pip install -e '.[reliability]'` and run `sh scripts/reproduce_reliability.sh` to reproduce this research without generating or editing a manuscript. The results do not establish a transferable selective-advice or hierarchical advantage.

The [blocker repair review](docs/BLOCKER_REPAIR_REVIEW.md) adds a frozen Spanish tomato forecast test, manual-reference sensor calibration, a joint allocation policy routed through the existing coordinator, and a conditional 2011 maize yield-model check. Small prediction gains, delayed-observation failures and water-model failure are retained. Run `sh scripts/reproduce_repairs.sh` after installing the reliability dependencies to reproduce these additions with pinned public downloads and no manuscript edits. These are research improvements; Q1 submission readiness and farm-outcome superiority remain unestablished.

The [soil-water repair review](docs/SOIL_WATER_REPAIR_REVIEW.md) adds corrected drainage accounting, measured initialization, identical dated updates for all comparators, and a frozen test on previously untouched 2009 and 2010 maize experiments. The development-selected balance beats persistence but does not meet the declared superiority criterion against all strong comparators. The 2010 no-update failure remains visible. Run `sh scripts/reproduce_soil_water.sh` to reproduce this stage without refitting or editing a manuscript.

The [execution plan and stage reviews](docs/EXECUTION_PLAN.md) record the methodology and architecture changes made after each result review. `scripts/reproduce.sh` reruns the complete public-data analysis after `pip install -e '.[figures]'`.

The [India source review](docs/INDIA_DATA_REVIEW.md) explains the official mandi feed and a software reliability check driven by dated gridded weather estimates near Pune. The market feed has not yet returned observations in this project.

The [data acquisition list](docs/DATASET_ACQUISITION.md) shows which public sources are already downloaded. The user-supplied Kaggle mandi archive is now cached and audited, so no manual file is required for the limited historical market check. The [sunflower transfer protocol](docs/SUNFLOWER_TRANSFER_PROTOCOL.md) records the fixed cross-crop test and its metadata amendment.

The [Texas transfer protocol](docs/BUSHLAND_TRANSFER_PROTOCOL.md) and [decision benchmark protocol](docs/DECISION_BENCHMARK_PROTOCOL.md) document the independent-site and controlled software checks. The [original run audit](docs/ORIGINAL_RUN_AUDIT.md) explains why the older manuscript tables are excluded. The [verified results snapshot](docs/VERIFIED_RESULTS.json) and [site/year breakdown](docs/SITE_YEAR_RESULTS.md) support the [revised manuscript](output/HMAOS_manuscript_draft.docx).

## October extension: executed experiments

- Natural evidence replay: 7,360 decisions, 1,453 sufficient packets, 19.7% advice coverage. HMAOS and the same rule with the same gate are exactly equivalent.
- Crop response: calibrated on 2012 measured water/harvest records and tested on 2013 harvests. Yield MAE is 2,300.8 versus 1,788.9 kg/ha for the training-mean baseline; intervention validation remains false.
- Constrained planner: decisions use only trailing weather information; 80/174 actions differ at the primary allowance. Outcome tables are unvalidated simulation mechanics, not benefits.
- Retrieval before decisions: trusted source/crop metadata checks precede actions. Equally informed on/off arms have zero differences; this is deterministic lookup, not GenAI.
- Intervention: [handoff and empty measurement templates](docs/INTERVENTION_HANDOFF.md) prepared. No greenhouse or farm trial has been conducted.

The previous component manuscript is archived in `docs/HMAOS_MANUSCRIPT_2026_COMPONENT_ARCHIVE.md`. The current manuscript is generated from `docs/HMAOS_MANUSCRIPT.template.md` and `docs/VERIFIED_RESULTS.json`; direct numerical edits are blocked at export.

## Current evidence and scope

| Component | Implemented | Evidence status |
|---|---|---|
| Field-trial ingestion | Soil, fertilizer and three crop harvest workbooks | Measured observations from [SOERE-PRO Sénégal](https://doi.org/10.18167/DVN1/CHZ81W) |
| Weather ingestion | NASA POWER daily point API with raw response cache | Near-real-time gridded estimates, not a farm sensor |
| Independent water-state test | USDA-ARS Colorado maize irrigation field trial | One-step and season-long measured-state replay in 2013; no HMAOS intervention |
| Harvest prediction | Leave-one-calendar-year-out crop mean versus historical treatment mean | Historical prediction only; no agent-policy causal effect |
| Soil prediction | 2023 forward holdout, same plot and exact depth | Historical prediction only |
| Spatial digital twin | Cell state, conservative daily water balance, optional lateral exchange | Simulated; soil water and ET need local measurement/calibration |
| Measured-state water twin | Daily treatment-level deficit state, dated measurement updates and provenance | Open-loop season replay drifts in maize and sunflower; updates remain retrospective |
| Cross-crop water transfer | USDA-ARS Colorado sunflower 2008–2016 measured deficit series | Every-measurement advantage over persistence is uncertain across years; open-loop transfer fails |
| Different-site water transfer | USDA-ARS Bushland Texas sunflower neutron-probe and lysimeter workbooks, 2009 and 2011 | Unfitted temperature-based rule is worse than equal-information persistence; no transferable operational predictor shown |
| Decision benchmark | Pune dated weather crossed with synthetic evidence faults and water budgets | Evidence gate abstains on faulted cases; valid-case allocation is identical to a simple capped rule |
| Agent architecture | The exact 18 roles in six layers; operational status and missing-input gates | Most supply/market functions disabled until real operational data exist |
| Coordinator | Water/organic resource caps and amendment allowlist | Software behavior, not a certification decision |
| Water policy comparison | Adaptive vs fixed schedule on actual NASA rainfall | Clearly labelled counterfactual; no yield or profit claim |
| Matched planted water-state scenario | Tomato-labelled 2×2 cells, same February 2025 Pune weather and 8 L/day cap in every arm | HMAOS, simple capped rule and equal-use fixed daily schedule have identical simulated water states; no crop-response model |
| Citation retrieval | Deterministic source-linked evidence notes | Traceability, not an LLM accuracy claim |
| Retrieval toggle check | 28 matched Pune decisions with empty versus populated retrieval evidence | Citation count changes; approved actions and simulated states do not; rotation planner remains unavailable |
| Prospective trial design | Blocked assignment from real user-supplied plots | Planning only, no fabricated outcomes |

The field-trial's soil unit is a **plot/depth sample**, not the paper's 1 m² sensor grid. Each plot has six cropped beds of 8 m². Complete fresh harvest totals are divided by **48 m²** to report kg/m². Some lettuce/carrot bed values in the source were derived by the dataset authors from plot-level records; the source README describes this. No spatial adjacency is inferred between field-trial plots.

## Quick start

Python 3.10+:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
hmaos download-soere
hmaos prepare
hmaos benchmark
hmaos soil-benchmark
hmaos download-usda
hmaos water-validation
hmaos twin-replay
hmaos download-sunflower
hmaos sunflower-transfer
hmaos download-bushland
hmaos bushland-transfer
hmaos fetch-weather --start 20160101 --end 20250531
hmaos preplant-benchmark --weather-file data/raw/nasa_power/power_20160101_20250531.json
hmaos fetch-weather --start 20260901 --end 20260915
hmaos water-scenario --weather-file data/raw/nasa_power/power_20260901_20260915.json
hmaos fetch-weather --site pune --start 20250801 --end 20250831
hmaos india-reliability --weather-file data/raw/nasa_power/pune/power_20250801_20250831.json
hmaos decision-benchmark --weather-file data/raw/nasa_power/pune/power_20250801_20250831.json
hmaos download-kaggle-mandi
hmaos audit-kaggle-mandi
pip install -e '.[figures]'
hmaos figures
hmaos evidence-replay
hmaos crop-response
hmaos planner-benchmark
python3 tools/build_verified_results.py
python3 tools/build_extension_figures.py
python3 tools/build_verified_results.py
python3 tools/render_manuscript.py
python3 tools/check_manuscript_results.py
python -m unittest discover -s tests -v
```

If using the included raw workbooks, `download-soere` writes a digest manifest without redownloading. For a fresh checkout it obtains the six source files from their Dataverse file IDs. The POWER command writes the untouched JSON response and a URL, retrieval time and SHA-256 manifest. POWER is [daily and near-real-time](https://power.larc.nasa.gov/docs/services/api/temporal/daily/), so this project does not describe it as instant live data.

`hmaos pilot-plan --plots /path/to/real_plots.csv --seed 20260929` requires a CSV with `farm_id,block_id,plot_id,crop,cropped_area_m2`. It assigns only supplied real plots, creates **no** field measurements, and refuses strata smaller than two plots. See [field protocol](docs/FIELD_PROTOCOL.md).

To request official Indian mandi observations, place your API key alone in `secrets/data_gov_in_api_key.txt` (this directory is Git-ignored), or configure `HMAOS_DATA_GOV_IN_API_KEY` locally. Then run `hmaos fetch-india-mandi --state Maharashtra --commodity Tomato`. The command writes the untouched API response and a manifest without the key. Its returned latest **arrival date** determines freshness. Portal/API access may be temporarily unavailable. Market prices do not activate the order-based demand agent or justify a profit claim.

`hmaos pilot-ledger --assignments results/prospective_pilot/assignments.csv` initializes an empty SQLite event ledger tied to those plots. `PilotStore.add_event` records later measured values, units, source, actor, observation time and entry time. No example observations are preloaded.

`hmaos pilot-analyze --database results/prospective_pilot/field_events.sqlite` refuses to estimate a treatment effect until every assigned plot has a measured `fresh_mass` harvest (including a verified zero if applicable) and a later `harvest_closeout` event. This analysis route is **unrun on real trial outcomes**, because no farm trial is currently available.

## Results written locally

- `data/processed/`: measured records with explicit nulls, depths and source DOI.
- `results/historical_prediction/`: predictions and per-crop MAE with year-block bootstrap intervals.
- `results/soil_prediction/`: matched depth predictions and 2023 MAE.
- `results/water_validation/`: 2012-trained, 2013-tested soil-water deficit forecasts on a separate controlled USDA trial.
- `results/digital_twin_replay/`: 2013 season replay with dated measurement updates, equal-information persistence baselines and the open-loop failure retained.
- `results/sunflower_transfer/`: no-refit 2008–2016 sunflower transfer check with year-level uncertainty and the open-loop failure retained.
- `results/bushland_transfer/`: independent-site Texas replay with primary Hargreaves approximation and measured-ET diagnostic; both predictions and exclusions are saved.
- `results/decision_benchmark/`: controlled case-level budget and evidence-gating comparisons with simple rules.
- `results/preplant_prediction/`: rolling-year crop forecast using only earlier years and pre-sowing weather/soil features. It performs worse than the simple baseline for some crops; those failures remain in the report.
- `results/water_scenario/`: dated daily trace, assumptions, resource use and water-balance residual.
- `results/planted_comparison/`: four matched tomato-labelled policies, daily action/state trace, weather provenance and explicit no-harvest limitation.
- `results/retrieval_effect/`: matched retrieval-on/off decisions and citation counts; no rotation outcome ablation.
- `results/figures/`: SVG and PNG figures generated from saved result files.
- `results/india_reliability/`: Pune weather-driven resource and invalid-input software checks, with assumed soil and ET.
- `results/india_market_archive/`: source-integrity and coverage audit of a third-party historical Kaggle snapshot. It is separate from the official OGD connector.

The cached data and results are local research artifacts. `scripts/reproduce.sh` rebuilds the verified numerical snapshot and checks the manuscript against it. Check the [source and claims ledger](docs/SOURCES_AND_CLAIMS.md) before citing results.

## Reproducibility and release

The dataset is credited to Vermeire and coauthors, CIRAD Dataverse, DOI [10.18167/DVN1/CHZ81W](https://doi.org/10.18167/DVN1/CHZ81W), under **CC BY-NC-SA 4.0**. Review its terms before redistributing raw or derived data. Code and dataset licensing must remain distinct. NASA POWER data retain source URL, query dates, site coordinates, retrieval time and SHA-256. Random bootstrap and pilot assignment seeds are fixed and recorded. There are no credentials or paid APIs.

## Scientific boundary

The [soil-property and profile-depth stage review](docs/PROFILE_WATER_STAGE_REVIEW.md) records redevelopment on consumed Bushland 2016/2018 observations using an externally published, partly calibrated soil table and matched 0–160 cm geometry. The frozen 2013 test produced zero eligible predictions because of missing pressure. A separately reserved 1994 dataset failed metadata eligibility because measurement clocks are absent; numerical soil-water outcomes remain uninspected. No revised-model accuracy or superiority claim is available. Run `sh scripts/reproduce_profile_water.sh` for the original unavailable test, or `sh scripts/reproduce_profile_preflight.sh` for metadata-only eligibility and the research audit, without refitting or manuscript generation.

The latest [measurement-timing and external-site review](docs/WATER_TIMING_AND_EXTERNAL_REVIEW.md) audits Colorado event conventions and tests frozen coefficients against timestamped Bushland maize observations. The selected model is worse than persistence in both external years; this failure is retained. Run `sh scripts/reproduce_external_water.sh` to reproduce that evaluation without fitting or generating a manuscript. The consumed-source audit has a separate `scripts/reproduce_water_source_audit.sh` entry point.

This is a research prototype and baseline, **not yet a complete Q1 journal validation**. A defensible claim that HMAOS improves farm outcomes requires a prospectively measured comparison on real farms or a well-identified historical policy evaluation with documented actions and confounding controls. The source trials contain no HMAOS decisions. We therefore do not transplant the original manuscript's performance figures into this project. The Texas test shows that an unfitted operational water-demand approximation does not transfer reliably, and the software comparison shows no numerical allocation gain over a simple cap. The next study should follow [field protocol](docs/FIELD_PROTOCOL.md) and calibrate water dynamics locally before testing policy effects.

## Local archive extension without API access

After the three USDA download commands above, the new experiments need no API key or live data. Run `hmaos evidence-replay`, `hmaos crop-response`, then `hmaos planner-benchmark`. The result reports and individual traces are in `results/evidence_replay/`, `results/crop_response/` and `results/irrigation_planner/`. Public observed inputs remain separate from labeled faults and simulations. Full historical acquisition and reproduction are in `scripts/reproduce.sh`; it may need internet access for older NASA and market sources.

The Word builder additionally needs `python-docx` and Pillow (or the Codex bundled document runtime). Scientific figures require the `figures` optional dependency. Build Word only after the snapshot, figures, manuscript render and checker complete. No Q1 acceptance or measured farm outcome is asserted by this package.

For a repeat run with cached observations and no API calls, activate the project environment and run `scripts/reproduce_extension.sh`. It reruns the new experiments, rebuilds the numerical snapshot and figures, generates manuscript text and checks the test suite. Earlier component reports must already exist, or be generated with `scripts/reproduce.sh` first. Word export is a separate document step.


## SAT benchmark manuscript and completed diagnostics

See [completion record](docs/SAT_PAPER_COMPLETION_20261022.md) and [anonymous manuscript](output/sat_paper_20261022/HMAOS_Benchmark_Manuscript.docx). The selected candidate failed both primary comparisons. New factorial, calibration and delay diagnostics are explicitly post hoc. The combined local package includes the manuscript, supplement, review response, figures, numerical outputs and reproducible code. Authorship and a permanent public release remain pending.
