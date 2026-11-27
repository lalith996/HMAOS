# HMAOS intervention handoff: prepared, not conducted

Status on 1 October 2026: no greenhouse or farm partner, no HMAOS intervention, no measured treatment outcomes. This handoff does not remove that limitation. A student can complete the archive replay and simulation locally; a measured farm-effect claim needs physical access and a responsible agronomic partner.

## Evidence needed before a crop-effect experiment

1. Secure a university greenhouse, teaching plot or partner site. Define the crop and cultivar, soil or substrate, area or container volume, irrigation delivery, drainage, planting and harvest dates. A container trial supports container-specific findings; do not generalize it directly to farms.
2. Supply actual unit identifiers in `docs/real_plots_template.csv`. Use paired or randomized blocks with both HMAOS and comparator units; do not fabricate identifiers to obtain outcomes. Keep crop, date, measured initial state, permitted amendments, observation schedule and maximum irrigation allowance comparable.
3. Have the partner document and approve a feasible comparator and fallback rule. Describe a fixed schedule or capped rule precisely. Label it standard practice only when its local use is documented.
4. Run a feasibility pilot to estimate variability, delivery accuracy, sensor reliability and dropout. Choose a primary outcome and calculate the confirmatory sample size from that evidence and a meaningful difference. No universal plot count is promised.
5. Validate crop response on an independent measured dataset or a separate development pilot before locking any policy that depends on the crop model. The current model's 2013 failure means its yield rankings cannot be used to justify benefit.
6. Freeze policy, evidence freshness, calibration, stopping rules, randomization and analysis before the confirmatory experiment. The two protocols already committed in this repository concern archive experiments, not an externally preregistered trial.

## Measurements and timing

Use the empty CSV headers in `docs/trial_templates/`. They contain no sample measurements.

- `daily_actions.csv`: one unit/date record with measurement and arrival timestamps, soil state and calibration source, weather information cutoff, recommendation, delivered irrigation, comparator setting, override and reason, allowed cap, labor and energy records.
- `harvests.csv`: close each crop cycle with measured mass, cropped area, marketable fraction, crop-specific moisture basis, measurement time, device or method, losses, and a later closeout. Record verified zero harvests, never turn missing harvest into zero.
- `costs.csv`: actual quantities, prices, units, labor, energy and irrigation expenses plus sales or declared sale assumptions. Mandi prices alone cannot identify realized revenue or profit.

The existing `hmaos pilot-plan` randomizes only user-supplied physical units. `hmaos pilot-ledger` creates an empty event database. `hmaos pilot-analyze` requires measured harvest and closeout on every assigned unit; it is not an efficacy result until a trial is conducted. See `FIELD_PROTOCOL.md` for the proposed analysis and release requirements.

## Analysis after collection

Analyze the randomized unit, not each daily record as an independent replicate. Report assignment, adherence, all overrides, missing data, delivered water and crop-specific yield by unit and block. Use intention-to-treat effects with an interval appropriate to the design. Record the declared primary outcome, then separate exploratory water, cost and margin outcomes. Repeated units or seasons need clustered or repeated-measure analysis. Measure and report failures and withheld advice.

A favorable measured result would support the tested crop, site, conditions and policy version. Independent sites and later seasons are required to establish broader performance. If a trial cannot be obtained, retain the evidence-sufficiency methods scope and remove causal crop-benefit claims.
