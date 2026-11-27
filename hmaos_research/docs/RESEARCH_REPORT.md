# HMAOS rebuild: verified research status

## Current update: 1 October 2026

The completed evidence replay, fair gated comparator, calibrated crop-response holdout and irrigation/retrieval factorial are reviewed in [OCTOBER_RESEARCH_REVIEW.md](OCTOBER_RESEARCH_REVIEW.md). They replace the earlier next-step status below: 7,360 natural decisions, 19.7% coverage, exact equivalence with the equally gated rule, failed crop-yield baseline comparison, and no retrieval advantage. The crop model is unvalidated for intervention planning. The main manuscript now addresses evidence sufficiency; a controlled farm/greenhouse intervention and independent agronomic labels remain unavailable. Earlier component findings below remain historical evidence, including negative transfer results.

**Run date:** 30 September 2026. **Code revision:** use the current local Git commit. **Raw sources:** CIRAD SOERE-PRO Sénégal DOI [10.18167/DVN1/CHZ81W](https://doi.org/10.18167/DVN1/CHZ81W), [NASA POWER daily API](https://power.larc.nasa.gov/docs/services/api/temporal/daily/), and USDA-ARS maize irrigation trial DOI [10.15482/USDA.ADC/1439968](https://doi.org/10.15482/USDA.ADC/1439968). Exact source hashes are in the local raw manifests.

## What was actually measured

The source has 718 soil samples at their recorded depth bands, 196 fertilizer-application records, 28 management-schedule records, and 588 crop plot-cycle harvest records. Of the harvest records, 576 have the expected five tomato harvests or six carrot/lettuce beds without missing mass; 12 are excluded as incomplete. The usable crop counts are carrot 183, lettuce 204 and tomato 189. Each complete plot's total fresh harvest is divided by the documented 48 m² cropped area. The data contain no historical HMAOS decisions.

The source harvest workbook labels 21 lettuce C10 records as 2024, while the management workbook dates lettuce C10 to 2025. Both values are preserved; the analysis groups by the management-cycle year. This discrepancy should be disclosed in any paper using these results.

## Measured historical prediction

The crop mean and treatment-history model are evaluated by leaving out a whole calendar year. MAE is fresh kg/m²; lower is better. The treatment-history model uses only training-year treatment labels and a fixed shrinkage rule.

| Crop | Records | Crop mean MAE | Treatment-history MAE | Interpretation |
|---|---:|---:|---:|---|
| Carrot | 183 | 0.499 | 0.497 | Essentially no improvement; the year-block interval crosses zero. |
| Lettuce | 204 | 0.708 | 0.605 | Lower historical prediction error. |
| Tomato | 189 | 1.870 | 1.779 | Modestly lower historical prediction error. |

These are predictive associations with pre-existing fertilizer treatments. They are **not** gains caused by HMAOS. See the machine-readable results and interval estimates in `results/historical_prediction/benchmark.json`.

The separate rolling-year preplant test uses 30 days of NASA weather before sowing, the latest measured 0–10 cm soil sample before sowing, and the treatment label. It improves carrot MAE (0.409 versus 0.571 for treatment history) but is worse for lettuce (1.445 versus 0.528) and tomato (2.325 versus 1.561). This is a clear warning against claiming that more inputs or a more complex model automatically improve performance. The test is retrospective; NASA data may have been revised after their original release.

A later exploratory model-selection rule, trained only on earlier years, did not improve these outcomes overall: carrot MAE was 0.613 versus 0.571 for treatment history, while lettuce and tomato fell back to that baseline. Because the rule was designed after inspecting the ablation results, this public dataset cannot serve as an untouched confirmation of the revised predictor. The deployment `YieldPredictor` stays disabled.

## Measured soil prediction

For a 2023 forward test using the prior sample from the same plot and exact depth, historical-change prediction improves available P MAE from 13.34 to 12.28 mg/kg. It worsens pH, exchangeable K and organic C MAE versus simple persistence. Nitrate has no matched 2023 targets because the source values are missing. See `results/soil_prediction/soil_benchmark.json`.

## Simulated water scenario

The software runs an adaptive and a fixed irrigation rule on recorded September 2026 NASA rainfall with identical 8 mm/day maximum budgets. Initial soil water, 100 mm capacity and 4 mm/day ET are **assumed**. The run checks water balance and resource caps, but there is no measured soil-water or harvest outcome. Its numbers cannot establish farm benefit. Full assumptions and the daily trace are in `results/water_scenario/`.

## Independent measured water-state check

The USDA maize trial supplies recorded irrigation and precipitation plus intermittent soil-water deficits derived from measured soil water. A one-step water-balance rule was tested on **426 intervals in 2013**, after using **459 intervals in 2012** to fit an optional two-coefficient version. The measured 2013 deficit MAE was **23.67 mm** for carrying the last measurement forward, **13.02 mm** for the fixed unit-coefficient water balance, and **13.00 mm** for the 2012-fitted version. The fitted rule's 0.018 mm advantage over the fixed rule has a treatment-block 95% improvement interval of **−0.016 to 0.052 mm**, so it is not promoted as a meaningful improvement. The coefficient fit was corrected during review to refit at its constraint boundary using only 2012 data. This is retrospective one-step state estimation, using each interval's measured starting deficit and a source-derived canopy coefficient; it is neither free-running prediction nor a HMAOS yield or policy test. See `results/water_validation/water_validation.json`.

## Full-season water-twin replay

We replayed each of the 12 USDA 2013 treatment series from its first measured soil-water deficit, advancing daily with recorded irrigation, precipitation and the source's crop-demand covariate. The same 426 later measured dates were scored **before** any measurement update. Without updates, the fixed rule had **29.60 mm MAE**, worse than carrying the initial value forward (**23.77 mm**). Applying the 2012-fitted one-step coefficients raised open-loop error to **34.97 mm**. This identifies accumulated drift that the earlier one-step test could not detect.

When updated at every available measurement, the fixed rule had **12.91 mm MAE** versus **23.67 mm** for a persistence baseline with the same observations. A 7-day minimum update gap gave **11.05 mm** versus **21.12 mm**, but this and other cadence comparisons were explored after seeing 2013 data, so none establishes an independently optimized schedule. The source-derived canopy coefficient relies partly on interpolated measured canopy cover, and all treatment series share one Colorado site. These are retrospective state-reconstruction results, not future-weather forecasts or HMAOS farm-outcome evidence. See `results/digital_twin_replay/report.json` and `results/figures/digital_twin_replay.svg`.

## Cross-crop sunflower transfer

The second [USDA-ARS sunflower trial](https://catalog.data.gov/dataset/usda-ars-colorado-sunflower-water-use-and-productivity-dataset) covers 2008–2016 at the **same Colorado research farm**. We fixed the transfer test before scoring, excluded the source's deficit-calibrated crop coefficients, and used soil-water deficit to 135 cm derived from measured water content as the target. The source estimated and seasonally adjusted its field-capacity reference. Of 80 treatment-years, 79 passed the declared input screen and supplied 1,982 later measured targets.

With every available measurement update, the fixed water rule had **18.17 mm MAE** versus **20.63 mm** for persistence using the same updates. The paired year-block 95% interval for improvement was **−0.97 to 4.94 mm**, so a robust cross-season benefit is not established. With no updates, the twin's **62.92 mm MAE** was much worse than **25.86 mm** for initial-state persistence. The source's interpolated canopy cover is used as an uncalibrated demand proxy and draws on full-season cover measurements; this test cannot support an operational forecast. See `results/sunflower_transfer/report.json` and [the protocol](SUNFLOWER_TRANSFER_PROTOCOL.md).

## Different-site Texas water-state test

USDA-ARS Bushland, Texas sunflower neutron-probe measurements provide an independent **soil-storage target** for two lysimeters in 2009 and 2011. We fixed the protocol before scoring, then used recorded rain and irrigation plus an unfitted NASA-temperature evapotranspiration approximation. Across **28 later measured targets**, updated-state MAE was **26.64 mm**, worse than **17.03 mm** for carrying forward the last measurement. Open-loop MAE was **34.97 mm** versus **20.35 mm** for persistence. Supplying measured lysimeter ET retrospectively gave **16.96 mm** versus **17.03 mm**, near parity, but measured future ET cannot serve as an operational forecast. See `results/bushland_transfer/report.json` and [the protocol](BUSHLAND_TRANSFER_PROTOCOL.md). This result rejects an unfitted transferable water predictor; it does not evaluate irrigation decisions.

## Controlled decision comparison

Observed Pune daily gridded weather drove **620 software cases** with synthetic soil, ET, evidence records and four budgets. HMAOS abstained on all **496 deliberately invalid evidence cases** and stayed within budget. The uncapped rule violated the budget in **500** cases. A simple capped rule and a fixed schedule also stayed within budget. For the **124 valid-format synthetic cases**, HMAOS and the simple capped rule produced the **same water allocations**. This is a test of the input contract and cap arithmetic, not evidence of a better irrigation policy or farm outcome. See `results/decision_benchmark/report.json` and [the protocol](DECISION_BENCHMARK_PROTOCOL.md).

## Publication judgment

The rebuild has a credible, traceable basis for a bounded methods study. The Texas failure and simple-cap equivalence narrow the contribution further; they do not support a strong efficacy paper in *Computers and Electronics in Agriculture*. The six-layer architecture is preserved, but operational data for inventory, cold chain, logistics, market demand and certification are absent, so those roles are explicitly disabled. The [field protocol](FIELD_PROTOCOL.md) identifies the measurements and comparisons required to support the paper's intended claims. A journal decision cannot be guaranteed.
