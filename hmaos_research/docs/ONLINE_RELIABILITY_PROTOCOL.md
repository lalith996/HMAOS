# Revised research protocol: online transfer and observation age

This is an experiment specification, not manuscript text. The Belgian first test failed to establish a transferable predictor/gate advantage; preserve that run (protocol 876adb7, frozen artifacts 6bafdc9). Its inspected targets now count as development information for revisions. Do not present a revised Belgian run as a new independent validation.

## Independent evaluation archive and target

Cook Agronomy Farm, DOI 10.15482/USDA.ADC/1349683, USDA-ARS/WSU, dataset file CAF_Sensor_Dataset_2.zip, public domain. Metadata inspected, daily measurement values not inspected when this protocol is frozen. Primary external evaluation: 2014 and 2015, 1 April–31 October, all 42 available monitoring locations, 30 cm soil-water channel. These are multiple sensors on one 37 ha research farm, not 42 farms. Crop identities and profiles differ from Belgian vegetable fields; neither archive is an HMAOS intervention.

Use published daily measured VWC, calibrated by source authors. Retain missing targets; reject outside 0–0.6, source quality flags and freezing soil if recorded. Audit quality flags before deciding their supported date/time semantics; document parsing repairs without changing predictive methods. Primary target is point-depth daily moisture, not root-zone storage or yield. Calibration may include source retrospective processing; report this limit.

## Revised architecture and temporal rules

Use a simple persistence predictor as the common controller input. This choice follows the Belgian transfer failure, and is fixed before external evaluation. It requires no unvalidated transfer of depth-dependent weather/soil coefficients. Every prediction is recorded even when the system abstains, allowing calibration from all subsequently observed targets without feedback selection bias.

At the beginning of day t, use only observations dated before t and arrived by t. Next-day arrival is assumed; controlled extra soil delays 0, 1 and 3 days. Evaluate a prequential online algorithm: past external outcomes can update a fixed rolling calibration rule **after they arrive**. Current/future targets cannot influence today's prediction or gate. This differs from a model that never adapts on test data; explain that distinction.

Methods, identical available observations and predictor:

- No gate; fixed freshness gates 1, 3 and 7 days.
- Online error-only: finite-sample 90% order statistic of last 30 arrived forecast absolute errors.
- Age-conditioned online gate: finite-sample 90% order statistic of last 30 errors divided by sqrt(their recorded prediction ages), multiplied by sqrt(current age).
- Age-binned online comparator: 90% error quantile of last 30 errors in the same fixed age bin (1, 2, 3, 4–7, 8–30).
- HMAOS path using the same age-conditioned policy and resource coordinator versus the same simple policy.

All online gates require 20 arrived scored forecasts; otherwise abstain. No artificial error labels, no daily interpolation, no retrospective current-day weather, no hyperparameter search. An age above 30 days fails common eligibility. Normalization is a testable heuristic, not a new proven physical law. Fixed window, quantile and warm-up values are not tuned to external results.

Primary issuance threshold: radius <=0.03 m3/m3; evaluate error event abs(error)>0.03. Descriptive 0.01/0.02/0.05 tolerance sensitivities keep the same error history rule and are not used to select a winner. No claim that a 90% rolling interval has distribution-free coverage under temporal dependence or environmental shift. No farm-safety guarantee.

All arms share the illustrative .25 VWC target, 150 mm depth conversion, 8 mm/day and 350 mm series-year caps from the initial protocol. Actions are recommendations only; they do not change observed future data. Water sums cannot establish savings or field efficacy.

## Analysis and review

Report all-date coverage and measured-target conditional error risk separately; retain cold start, exclusions, per-year and per-monitoring-location failures. Explain why risk cannot be measured on absent targets. Show intervals' empirical coverage/width, source flags and gate failures. Compare policies at frozen points; additional tolerance curves are descriptive. Error definitions depend on observed sensor targets, not the gate's requirements.

Uncertainty: describe spatial heterogeneity and paired location summaries. Any sensor-location resampling is conditional on this one farm; no independent-site population interval is claimed. Do not pool dates or probes as farms. Success requires value beyond simple gates, including the age-binned comparator; favorable delayed-input scenarios alone do not establish benefit on natural data. Negative or equivalent results remain part of the research record.

Freeze code and settings before scoring; log source/code hashes and arrival cutoffs. Verify that changing a future target cannot alter any earlier forecast, gate, resource balance or calibration radius. Verify that delayed outcomes cannot enter the current residual window.

Sources: [USDA dataset](https://doi.org/10.15482/USDA.ADC/1349683); [data-description paper](https://doi.org/10.1002/2017WR021307).

## Pre-score quality audit amendment

The conservative any-hour-flag-to-day rule leaves 173 of 17,976 targets. Most removals are source flatness warnings; these indicate nearly constant readings and do not independently prove sensor failure. Retain the conservative analysis as primary. Add a separately labeled sensitivity that excludes missing/range-invalid/freezing values but retains flats/spikes/breaks as advisory flags. No prediction errors were examined to make this amendment. Report the sensitivity and flagged subgroup risk without declaring those readings ground truth or replacing an infeasible primary comparison. Lack of primary calibration targets is a negative external-validation result.
