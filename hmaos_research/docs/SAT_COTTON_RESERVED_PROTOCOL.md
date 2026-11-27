# HMAOS cotton subprofile advice: local reserved-site protocol

**Frozen before reading reserved numeric soil-water outcomes:** 17 October 2026. This is a local protocol and is **not** a registered preregistration. The dataset's field sites are at one Arizona research center; they are spatially distinct fields, not different climates or farms.

## Question and endpoint

Can an empirical value-of-record policy reduce the stated cost of a *cotton 40–120 cm soil-water depletion alert* compared with simple equal-access rules when a prior neutron-probe reading is delayed? This is a retrospective alert replay, not a recommendation that was applied to cotton.

The observed volumetric soil-water content (`SWLD`, cm³/cm³), plot-specific field capacity at 1/3 bar (`SLFC1`) and wilting point at 15 bars (`SLWP`) come from the [USDA-ARS Maricopa cotton archive, DOI 10.15482/USDA.ADC/33213621.v1](https://doi.org/10.15482/USDA.ADC/33213621.v1). All overlap-weighted layers must cover **40–120 cm continuously**, with no imputation. The plot-date value is the mean of complete access-tube values attached to the plot. The depletion fraction is

`D = (integrated FC - integrated observed water) / (integrated FC - integrated WP)`.

The binary alert reference is `D >= 0.65`. FAO-56 lists an approximately 0.65 readily available water depletion fraction for cotton under its tabulated conditions ([FAO-56, Chapter 8, Table 22](https://www.fao.org/4/X0490E/x0490e0e.htm)). **Applying that value to the measured subprofile is a heuristic**, because the first 40 cm and variable rooting depth are omitted. It is crop-informed but not a validated plant-stress or irrigation-need label. Values outside [0,1] are retained rather than clipped. All dates are restricted to the same-year planting and harvest interval. A year mismatch is excluded and reported. No observed yield, profit, or water-saving outcome is inferred from the alert.

## Data division and metadata-only decisions

Development: F013B4 experiments 2014 ISOS, 2016 ITR, 2019 PIT, 2021 ISSWC, 2022 IRATE. These outcomes were inspected and used to select one request margin.

Reserved: F033 2009 RSIS, and F105 2002 FISE and 2003 FISE. Their schemas, layer depth ranges and measurement date ranges were inspected before freeze, **but numeric soil-water values and alert labels were not read**. F111 2007 has no `SLFC1`/`SLWP` in the inspected plot schema and is excluded. F033 2011 is excluded on metadata alone because its inspected soil-water dates fall in 2009, conflicting with the experiment year. F105 has a 30–40 cm measurement gap; this motivated the common 40–120 cm interval. These exclusions predate reserved scoring and must remain visible in the report. No other experiment may be silently added to the reserved set.

## Decision timing and methods

The decision clock is each measured plot-date. The current reading is hidden from every policy. A simulated **10-day receipt delay** allows routine use of only earlier measurements at least 10 days old. One optional request opportunity occurs on every fourth decision for a plot. A request instantly releases the latest strictly earlier reading that is less than 10 days old, if any, at fixed cost. The archive has neither original transmission timestamps nor query logs, so this latency and cost are model assumptions. Every method gets the same dated observations and request opportunities. No weather, intervention or future soil measurement enters a decision.

The development-only transition law is the empirical distribution of `(current D - previous D)/sqrt(days)` for consecutive same-plot observations. The probability of crossing 0.65 from an available reading is the smoothed empirical upper-tail frequency. At each decision, the available actions are alert, no alert, and abstain. The stated loss is 2 per false alert, 4 per missed alert, 0.60 per abstention, and 0.12 per request. These are decision-study weights, **not farm economic measurements**.

Six methods are frozen:

1. **Persistence:** threshold the last routinely arrived value, no request.
2. **Cost:** take the minimum expected-loss action using the empirical transition law, no request.
3. **Query abstain:** request on an available opportunity if the cost rule abstains; then reevaluate.
4. **Query all:** request at every available opportunity; then reevaluate.
5. **Near threshold:** request when the last available D is within 0.10 of 0.65; then reevaluate.
6. **Value of record (candidate):** calculate current Bayes risk and the expected Bayes risk after a hypothetical request by integrating over 21 fixed empirical transition quantiles. Request if estimated risk reduction exceeds request cost by a **0.05 conservative margin**. This margin was selected by the lowest equal-year mean loss **among active request policies** in leave-one-development-experiment-out comparisons over {0, 0.02, 0.05, 0.10, 0.20}; the 0.20 setting made no requests in any development year and duplicates the no-request cost rule, so it was ineligible as a proposed request method. The full grid, including that degenerate setting, is retained as development evidence. No reserved score was consulted. The formula and margin are in `src/hmaos/cotton_decision.py`.

## Analysis and failure rule

The primary metric is total stated loss divided by **all measured plot-dates**, including abstentions and first dates without history. Report each reserved experiment separately and aggregate by field site with plot-date weighting. Also report target prevalence, coverage, false alerts, missed alerts and requests. Raw plot-dates and plots are correlated; do not treat them as independent farms. The primary comparison is against the **best loss of all five baseline methods at each reserved experiment**, including query-all, not only persistence. A positive across-experiment result requires candidate loss at least 0.02 lower than the best baseline in **each of the three reserved experiment-years**; otherwise the superiority criterion fails. Also report the signed differences without masking reversals. This operational criterion does not imply statistical or causal proof.

Before scoring, record SHA-256 hashes of the protocol, parser, policy, runner, tests and all development archive members. Then download reserved members and score them once. Preserve individual dated decisions, source hashes, parser exclusions, failures, and an independent chronology and loss audit. No threshold, interval, cost, baseline, site or selection-rule change after scoring may be called a result of this reserved test. Any later method is a new development study.

## Claim boundary

Successful software and reserved-site results could support a **simulated-delay decision-reliability benchmark for a cotton subprofile alert**. They cannot show that HMAOS improved delivered water, yield, profit, actual communication performance, whole-root-zone water status or plant stress. The 18-role HMAOS architecture is context; these methods test a small advice component. SAT submission fit and acceptance require independent editorial judgment and cannot be guaranteed.
