# SAT-oriented reserved advisory test: protocol before numerical source access

**Freeze date:** 17 October 2026. This is a local, time-stamped analysis freeze, not a public preregistration. The earlier Karnataka and German moisture series have already been inspected and are **development evidence**. No numerical moisture values from the two source files below were viewed to select this policy. Source metadata, workbook names, columns, file sizes and hashes were checked for eligibility.

## Question and scope

Does an online error-calibrated record-request strategy lower retrospective **low-moisture proxy-alert loss** against a strong simple request-every-abstention comparator at two new agricultural sites? Advice is `low-moisture alert`, `no alert`, or `abstain`. A query asks for one previously measured but delayed sensor record. Neither an alert nor a query is a water-volume command. The 18-role HMAOS architecture is contextual software; its hierarchy, retrieval prose, rotation and irrigation coordinator do not enter this experiment. The study tests an applied evidence-handling component, not farm efficacy.

## Reserved public sources

1. Rothamsted Research wheat/arable field, Zhang/Rickard et al., [Figshare DOI 10.6084/m9.figshare.28536032.v1](https://doi.org/10.6084/m9.figshare.28536032.v1), file `sensor moisture data.xlsx` (2,337,248 bytes). Select sheet ` Arable Summary`, column `Mean (15cm)`, 15-minute timestamps. Use a local-calendar daily mean if at least 48 distinct valid (0–100 in source units) readings exist. The workbook leaves the unit row empty, so report **source numeric units unresolved**; do not convert to volumetric fraction. The associated study describes an in-situ 15-cm wheat sensor. Bare-fallow and grass sheets are not used in the primary study.
2. Virginia corn/cotton under full, zero and precision irrigation, Budhathoki and Shortridge, [Figshare DOI 10.13031/25371214.v1](https://doi.org/10.13031/25371214.v1), file `SM_Data.zip` (4,562,697 bytes). Select the six `SM_Data/2021/` crop/treatment CSV files, `date` and `SM_1` channel. Use a daily mean if at least 12 distinct valid (0–100 in source units) hourly readings exist. The accessible source description identifies volumetric moisture but does not establish the depth mapping for `SM_1`; report **channel depth unresolved** and do not pool its threshold with Rothamsted. These six treatment streams are one agricultural setting, not six independent farms.

Exclude a source only for a documented schema failure or fewer than 30 measured dates in calibration or evaluation. Preserve all exclusions. A physical validity filter and the daily-count rule are fixed above. Preserve calendar dates with missing daily values; never interpolate targets. Copyright and license remain with the source authors; raw-file republication requires a separate check.

## Information clock and split

For every series, use the first 35% of sorted **calendar dates** for calibration and the remaining 65% for evaluation. Never use a test value to fit a threshold, residual, scale or query choice. At the start of date `t`, today's daily target is hidden. A reading dated `s<t` is nominally available on `s+1`; scenarios add 0, 1 or 3 whole days, with **one extra day primary**. A permitted query reveals only the newest valid past reading whose nominal availability has passed but whose delayed arrival has not. Query access is idealised from the archived series. No source supplies actual advice-time transmission logs. A record older than 30 days is unavailable for first-stage advice.

## Fixed methods and costs

Set a within-series low-moisture proxy threshold to the calibration 25th percentile, using the nearest-rank order statistic. This is not a crop-stress threshold. The first two thirds of calibration dates estimate signed, age-normalised (`sqrt(age)`) persistence and trend residuals. Each probability of the current target falling below the threshold uses the empirical residual count with one-count smoothing. The cost policy compares alert loss `2(1-p)`, no-alert loss `4p`, and abstention loss `0.60`; ties abstain. A query costs `0.12`, including on dates without a measurable target. Every requesting method has a shared design cap of **one query per five decision dates**, with its own identical token schedule.

The trend forecast is the last arrived value plus age times the difference between the two last arrived values divided by their date gap. Its daily slope is clipped to ±10% of the calibration interquartile range and its forecast is floored at zero. This modest trend adjustment was checked on the already inspected development settings and was worse than persistence overall; it remains an informative comparator, not the promoted candidate.

Methods, all with the same source observations and threshold:

- `persistence`: threshold the last arrived value whenever available.
- `cost_persistence`: empirical-residual cost rule, no query.
- `query_persistence`: the same cost rule; query every eligible abstention subject to the cap.
- `cost_trend`: trend-residual cost rule, no query.
- `query_trend`: the same trend rule with identical query access and cap.
- `calibrated_query` (secondary comparator): use the persistence-residual cost rule and query an eligible abstention only when the absolute last-value-to-threshold margin divided by the calibration interquartile range is at most a chosen cutoff. Choose the cutoff from the **fixed grid** `never, 0.01, 0.025, 0.05, 0.10, 0.25, 0.50, 1.0, 2.0, always` by minimum declared loss on the **last third of calibration dates only**. Ties favour fewer queries, then the smaller cutoff. The query cap is identical. This alternative was tried on development sources and did not consistently improve; it remains in the comparison.
- **`online_query` (primary candidate)**: use the persistence-residual cost rule and query every eligible abstention with the same cap as `query_persistence`. Before each decision, replace the static residual pool with residuals from the last **60 calendar days** only if at least **20** corresponding target records have already arrived. Each residual reconstructs the prediction that could have been made on its own date using earlier records; a label dated `s` enters at `s+1+delay`. Otherwise use the static calibration pool. The threshold and declared costs remain fixed. The online window was chosen after seeing development-source results but before seeing the two reserved sources. It is a drift-adaptation hypothesis, not a claim of a new mathematical theory.

## Outcomes and decision rule

Primary outcome is declared loss per date with a measured target: sum false-positive alert cost 2, missed low-moisture cost 4, abstention cost 0.60, and **all query costs including missing-target dates**, divided by measured evaluation dates. Report every method, source, Virginia crop/treatment, calendar year, and delay; show missing targets, all-date alert coverage, false positives, missed low-moisture proxy cases, requests and Brier score on available probability forecasts. Report calibration query-selection counts. Dates, streams and delayed scenarios are correlated, not independent farms.

Success requires `online_query` to have lower primary loss than **each of the other six methods at both source settings**, at least 30% all-date advice coverage, no token-cap violation, and a positive lower endpoint of a paired 95% interval for its **minimum** advantage over the six baselines at each setting. Use 2,000 paired resamples of 14-day calendar blocks, keeping all streams for a sampled block together, seed 20261017. This interval is descriptive under serial dependence and small site counts. A failure is retained. Any parser correction after a score must preserve the first report, be separately hashed and labelled amended evidence.

Measured crop yield, water use, profit, plant stress and an HMAOS-applied intervention are outside this experiment. Even a positive alert proxy result would not support those claims or guarantee acceptance by *Smart Agricultural Technology*.
