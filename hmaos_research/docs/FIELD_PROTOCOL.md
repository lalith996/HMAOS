# Prospective field validation protocol (proposed; no field data collected)

## Research question

Does the deployed HMAOS decision process improve measured fresh crop yield per cropped m² and irrigation efficiency over a documented standard-practice decision process at equal crop, planting date, permitted inputs, sensor coverage, and water budget?

## Design before any intervention

1. Recruit actual cooperating farms. Record consent, field geometry, irrigation source, crops, management, certification status, and soil-sampling schedule. Do not use the SOERE trial plots for an intervention without site-owner agreement.
2. Define physical plots as experimental units, measure each cropped area, and stratify by farm, block and crop. Use `hmaos pilot-plan` on a CSV of real `farm_id,block_id,plot_id,crop,cropped_area_m2` with a registered seed. Balance HMAOS and standard-practice arms within each stratum. The pilot command creates assignments, never outcomes.
3. Run a feasibility pilot to estimate outcome variance, dropout and sensor reliability, then calculate the confirmatory sample size before final enrollment. A single farm or a few plots will not establish general performance.
4. Preregister primary outcome, exclusion rules, analysis plan, safety stop rules, costs, baseline policies and the exact HMAOS revision. Collect a prior-season baseline if practical.
5. Use equal irrigation and input limits in both arms. Standard practice must be an actual farmer/agronomist schedule, not an unplanted or zero-yield comparator. Record every override and adverse event.

## Measurements

- **Before planting and after harvest:** laboratory pH, nitrate, ammonium, available P, exchangeable K, organic C, sample depth and bulk density where nutrient stocks are claimed; plot coordinates and cropped area.
- **Daily:** irrigation volume measured by meter, on-site rainfall and temperature if available, sensor calibration status, crop stage, and decision/action timestamps. Cache NASA POWER as a separate contextual source.
- **At each harvest:** weighed total and marketable fresh mass, harvested area, crop, grading losses, price actually received, labor, energy and input costs. Record missing harvests as missing, not zero, unless independently verified as true zero.
- **Closeout:** after the final harvest from each plot, record a dated `harvest_closeout` event with the operator and source. A real zero harvest still requires a `fresh_mass=0 kg` event and explanation. The analysis tool refuses an effect estimate for any plot lacking both harvest and closeout.
- **Operational modules:** inventory lots, temperatures, shipping events, order demand, spoilage and certification records must exist before supply/market agents can be evaluated.

## Outcomes and analysis

- **Primary:** total observed fresh kg/m² cropped area by physical plot and crop cycle. Use an intention-to-treat comparison of randomized arms with farm/block/crop effects and uncertainty clustered by randomization unit.
- The supplied analysis script computes a plot-level, stratum-weighted arm difference and a fixed-seed randomization test once all assigned outcomes are closed. Register its code revision before field use; extend to multi-season and clustered models if plots repeat. A randomization p-value does not replace a confidence interval, effect-size interpretation, or a power calculation.
- **Secondary:** water m³/kg, irrigation volume, marketable yield, recorded net margin, soil chemistry changes, labor and energy use, decision latency, violations and override rate. Adjust multiplicity or mark these exploratory.
- **Ablations:** full HMAOS versus isolated scheduling, isolated nutrient advice, and a fixed schedule, using comparable input budgets. Run only where each module has the data needed to operate.
- **Transportability:** evaluate at least one independent site and a later season. Report failures and missing data, not only positive examples.
- **Simulation:** stress tests may vary rainfall, sensor dropout or budgets, but must remain separate from field efficacy claims.

## Release package

Archive signed protocol and code revision before assignments; publish a de-identified plot-level data dictionary, preprocessing script, source links/digests, assignment seed, analysis code, uncertainty estimates, and limitations. Respect source licenses and farm privacy. Have a local agronomist approve organic inputs and safety constraints; the software allowlist alone is insufficient certification.
