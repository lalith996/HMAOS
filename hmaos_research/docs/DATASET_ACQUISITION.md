# Data needed for the next HMAOS research steps

## Already available locally

| Source | Role | Status and limit |
|---|---|---|
| [CIMMYT eastern India wheat fields](https://doi.org/10.71682/10549424) | Field-level management, irrigation counts/timing, gridded weather features and measured grain yield | Downloaded 29 September 2026. 5,689 unique fields across 2016–17 to 2021–22; raw workbook and variable dictionary match repository MD5 values. CC0. No HMAOS decisions or on-farm soil moisture. The variable dictionary labels `IrrigationNumber` as `kg per ha` despite describing a count; resolve that metadata error before modelling. |
| [SOERE-PRO Sénégal trial](https://doi.org/10.18167/DVN1/CHZ81W) | Measured soil, management and crop harvest | Downloaded and benchmarked. Different country and crops; historical treatments are not HMAOS actions. |
| [USDA-ARS maize irrigation trial](https://doi.org/10.15482/USDA.ADC/1439968) | Measured water-state validation | Downloaded and benchmarked. One-step and long-horizon retrospective replay; no HMAOS policy test. |
| [USDA-ARS sunflower trial](https://doi.org/10.15482/USDA.ADC/28586066.v2) | Fixed-rule cross-crop transfer | Downloaded and benchmarked. Nine seasons at the same Colorado research farm as maize; source target-calibrated coefficients excluded. Open-loop transfer fails and updated-mode gain is uncertain across years. |
| [USDA-ARS Bushland soil water](https://doi.org/10.15482/USDA.ADC/1526332) and [sunflower water balance](https://doi.org/10.15482/USDA.ADC/1528081) | Different-site water-state transfer | Downloaded and benchmarked for 2009 and 2011. Two lysimeters at one Texas farm; uncalibrated temperature-based demand performs worse than persistence. |
| [NASA POWER daily weather](https://power.larc.nasa.gov/docs/services/api/temporal/daily/) | Dated gridded context for Senegal, Pune and Bushland | Downloaded and cached. Not an on-farm or instant-live sensor. |
| [Kaggle Indian mandi archive, version 1](https://www.kaggle.com/datasets/arjunyadav99/indian-agricultural-mandi-prices-20232025) | Historical Indian wholesale-price observations | Downloaded and audited. 737,392 rows from 6 June 2023 to 11 June 2025; 1,860 price-order/value problems. Pune tomato has 333 rows on only 69 distinct dates. Third-party uploader says it modified Agmarknet data, with no row-level extraction trail. |

The Kaggle market dates begin after the CIMMYT wheat field seasons end. Those files therefore cannot be joined into observed field-level wheat revenue outcomes.

## Optional official cross-check

The Kaggle archive is sufficient for a limited retrospective market-data test. If the [OGD India daily mandi-price resource](https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi) becomes available for manual download, an original government CSV would permit a useful record-level provenance cross-check. It is not required to continue the current exploratory analysis. Keep any official export unchanged, with its resource page link and download date. Neither source supplies orders, farm-gate prices or evidence of HMAOS profit.

Do not manually merge or edit pages. If an official file becomes available, the first import step will inspect actual column names, units, date span, missing values and duplicates before comparing it with Kaggle.

## Evidence that cannot be supplied by another public CSV alone

A CEA efficacy claim needs real HMAOS intervention logs and comparable control outcomes: plot IDs and area, dated soil-water measurements, irrigation volumes, other inputs, harvest mass, and an explicitly recorded decision/control assignment. No downloaded public dataset contains HMAOS actions. Operational claims for the inventory, cold-chain and demand roles also need actual stock, temperature, order and route records. These are future deployment requirements, not files to invent or relabel from government aggregates.
