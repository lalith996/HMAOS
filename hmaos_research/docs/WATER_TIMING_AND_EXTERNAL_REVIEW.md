# Measurement timing, missing events and external-site water validation

Executed 2 October 2026. This is a research audit, not a manuscript. No manuscript or earlier frozen model/results were edited. The external outcomes have now been inspected and cannot serve as untouched tests of a later revision.

## Decision

**The different-site test was completed and does not establish reliable model superiority.** The selected Colorado-fitted balance is worse than persistence in both Texas maize years. Better documentation and numerical conservation do not establish a validated crop model or improved HMAOS farm outcomes.

## 1. Colorado measurement and event conventions

The original [USDA LIRF methodology](../data/raw/crop_repair/LIRF_Methodology.pdf), pages 7–12, describes soil-water observations on days before and/or after irrigation; exact measurement clocks are absent from these workbooks. Irrigation meters were logged every 20 minutes, but that raw meter stream is not included in the workbooks used here. CropLog is a miscellaneous operations log, not a source-certified complete irrigation ledger. Thus neither a universal end-of-day measurement convention nor blank irrigation = zero can be confirmed.

The 2009 Tmnt1 B95 comment describes 55 mm of rain including the following morning, with 15 mm runoff estimated partly from soil-water content and visual observations. The resulting 40 mm is net effective rain. Consequently this forcing is partly target-informed and aggregated across dates; it is not uniformly an independent raw gauge observation. The old frozen experiment remains preserved, but this additional limitation must accompany its interpretation.

The weather workbook has distinct DlyRain (raw gauge) and Precip (corrected) columns. An independent raw-gauge crosscheck of blank field-rain dates found:

| Year | Field-rain blank days | Raw weather gauge explicitly zero | Raw weather gauge positive |
| --- | ---: | ---: | ---: |
| 2009 | 68 | 60 | 8 |
| 2010 | 94 | 80 | 14 |
| 2011 | 107 | 85 | 22 |

These counts cover the experiment span, once per date using Tmnt1, rather than counting six duplicated treatment rain entries. Gauge zeros corroborate some blanks; positive gauge values show that a field blank cannot always be equated with no rain. Neither crosscheck proves plot rainfall or zero irrigation. The corrected weather Precip column itself contains many blanks.

### Consumed-data timing sensitivity

Start-of-day and end-of-day reconstructions below reuse the already inspected years and frozen coefficients. This is exploratory diagnosis, not independent timing validation. Both use only the preceding measurement and conditionally interpret blank events as no logged event. No favorable convention is selected.

| Year | Targets | Selected start-of-day MAE, mm | Selected end-of-day MAE, mm | Persistence MAE, mm |
| --- | ---: | ---: | ---: | ---: |
| 2009 | 168 | 7.021 | 6.955 | 11.938 |
| 2010 | 126 | 8.727 | 9.123 | 19.925 |
| 2011 | 168 | 7.331 | 7.291 | 16.150 |
| 2012 | 459 | 10.146 | 10.201 | 20.932 |
| 2013 | 426 | 13.619 | 12.976 | 23.675 |

## 2. Different-site test design

- Bushland, Texas, maize 2016 and 2018 were reserved before downloading/reading their outcome files. All coefficients were transferred from Colorado development years 2011–2013 without fitting to Texas. Bushland had previously been used for sunflower: this is untouched maize outcome testing, not a completely unknown research location.
- Source soil records provide field-calibrated neutron-probe volumetric water content, tube, depth, date and clock. A 0–105 cm profile is reconstructed from 10/30/50/70/90 cm observations weighted 200 mm each and 110 cm weighted 50 mm. The partial-layer approximation and uniform reference water content 0.33 are declared, not independently validated soil hydraulics.
- Weather and lysimeter-derived rain/irrigation have 15-minute timestamps. Explicit numeric zeros are kept; missing/error cells are never changed to zero. Any missing required forcing between the last arrived measurement and issue time excludes the prediction, equally for all methods.
- Measurements are aligned to the preceding quarter hour (less than 15 minutes difference). Source weather uses CST without daylight saving. Soil-clock timezone is not specified, so native-clock and prespecified minus-one-hour sensitivity are both retained.
- Measurement arrival is assumed to be midnight the following day, with a three-extra-day sensitivity; historical delivery timestamps do not exist. Predictions are saved before the current target is released. Recorded weather and original experimental irrigation up to issue time are conditional retrospective inputs, not a prior weather forecast or HMAOS intervention.
- The integration was changed to quarter-hour steps before target scoring to respect measurement clocks. Coefficients are unchanged; this is a new prespecified discretization, not an identical executable transfer. The FAO-56 hourly reference ET implementation is checked against published Example 19.
- The pre-scoring freeze was amended before any target parsing to join comparisons by exact timestamp as well as tube, preventing multiple same-day observations being mismatched. The initial and final manifests are both retained. There was no amendment after outcomes were scored.

## 3. Frozen external results

| Year | Targets | Selected MAE, mm | Persistence | Default balance | Fitted simple balance | Evaporation model |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2016 | 110 | 18.070 | 12.956 | 17.512 | 17.282 | 18.428 |
| 2018 | 100 | 13.484 | 12.671 | 12.408 | 13.796 | 13.770 |

The prespecified internal criterion—at least 10% less MAE than every comparator in each year with a positive lower paired interval—fails. It is a research decision threshold, not a journal acceptance requirement.

| Year | Comparator | Selected relative MAE improvement | Baseline minus selected 95% interval, mm |
| --- | --- | ---: | --- |
| 2016 | Evaporation model | 1.94% | [-2.599, 5.340] |
| 2016 | Fitted simple balance | -4.56% | [-2.411, 0.098] |
| 2016 | Persistence | -39.47% | [-9.734, 1.354] |
| 2016 | Default balance | -3.19% | [-4.620, 2.652] |
| 2018 | Evaporation model | 2.08% | [-3.018, 3.558] |
| 2018 | Fitted simple balance | 2.26% | [-0.816, 1.040] |
| 2018 | Persistence | -6.41% | [-5.569, 4.770] |
| 2018 | Default balance | -8.67% | [-4.458, 1.108] |

Intervals use 2,000 paired seven-day calendar-block resamples, seed 20261002; all tubes on a sampled date remain together. They describe variation within these experiments, not uncertainty across independent farms or uncertainty in profile reconstruction/reference field capacity.

### Prespecified timing and update conditions

| Year | Schedule | Selected MAE, mm | Persistence MAE, mm | Scored targets |
| --- | --- | ---: | ---: | ---: |
| 2016 | clock_minus_1h | 18.125 | 12.956 | 110 |
| 2016 | delay3 | 18.070 | 12.956 | 110 |
| 2016 | nominal | 18.070 | 12.956 | 110 |
| 2016 | open_loop | 28.561 | 27.405 | 100 |
| 2018 | clock_minus_1h | 13.578 | 12.671 | 100 |
| 2018 | delay3 | 13.484 | 12.671 | 100 |
| 2018 | nominal | 13.484 | 12.671 | 100 |
| 2018 | open_loop | 20.503 | 26.906 | 46 |

The one-hour clock sensitivity does not reverse the nominal failure against persistence. Three extra days of delay leave the effective observations and predictions identical in both years at the scored profiles; the weekly sampling does not create an information difference at those times. This is not evidence of robustness to information loss. The no-update test is worse than persistence in 2016 and better in 2018; both outcomes remain reported.

### Adjacent lysimeters, not independent farms

| Year | Lysimeter | Targets | Selected MAE, mm | Persistence MAE, mm |
| --- | --- | ---: | ---: | ---: |
| 2016 | NE | 26 | 18.427 | 10.820 |
| 2016 | NW | 28 | 15.030 | 13.162 |
| 2016 | SE | 28 | 19.788 | 11.060 |
| 2016 | SW | 28 | 19.061 | 16.630 |
| 2018 | NE | 30 | 13.301 | 11.082 |
| 2018 | NW | 20 | 10.163 | 16.601 |
| 2018 | SE | 26 | 17.876 | 11.470 |
| 2018 | SW | 24 | 11.721 | 12.686 |

NE/SE use subsurface drip; NW/SW use sprinkler irrigation. Calendar maintenance notes and source discrepancies are retained. There are four adjacent lysimeters and eight tube series each year on **one external farm**, not sixteen independent farms.

## 4. Eligibility and missing data

| Schedule | No arrived initialization | Missing numeric forcing |
| --- | ---: | ---: |
| nominal | 16 | 16 |
| delay3 | 16 | 16 |
| open_loop | 16 | 80 |
| clock_minus_1h | 16 | 16 |

Of 244 candidate tube profiles, two 2016 East profiles lack a measurement clock. The remaining 242 profiles yield 210 nominal scored targets after initialization and forcing exclusions. The missing-forcing exclusions are conditional on a gap anywhere since the last usable state; in open-loop mode one gap may exclude many later predictions. Exclusions must not be counted as independent farms or silently removed from reporting.

Source daily totals and summed 15-minute rain/irrigation differ by as much as 0.487 mm in 2016 and 1.113 mm in 2018. This was found in forcing-only preflight before target scoring. The prespecified primary analysis uses the 15-minute records and keeps these discrepancies visible; daily totals do not replace missing intervals. Full-year missing rain counts and explicit-zero irrigation counts are retained in report.json, separately from crop-window eligibility.

## 5. Remaining blockers and research decision

| Item | Current status |
| --- | --- |
| Colorado exact measurement time and complete event ledger | Not recoverable from these public workbook records. Source assumptions remain explicit. |
| External measurement clock and missing-event handling | Implemented, with timezone sensitivity and strict numeric forcing. Arrival logs still assumed. |
| Numerical water conservation / equal information | Verified for the saved traces; this does not validate physical accuracy. |
| Different-site superiority | Not established: selected model is worse than persistence in both nominal years. |
| Soil hydraulics and depth matching | Independently measured profile field capacity is absent; 0.33 reference and layer mapping remain approximations. |
| Crop response, yield/profit/water-saving intervention effect | Not established by soil-water reconstruction. |
| Q1 submission readiness | Not established. No acceptance probability is inferred. |

Next, develop a depth-aware soil-water model using independently reported layer thickness, field capacity, wilting point and root development where available. Validate water storage directly as well as deficit to separate dynamics from reference-field-capacity error. Use Colorado and these now-consumed Texas years only for development/diagnosis. Before selecting another model, reserve a new year/site and freeze the protocol. It must preserve equal observation availability, strict missing-input rules and strong persistence/linear/physical baselines. Never repeatedly tune these inspected tests and relabel them untouched.

## 6. Reproduction and provenance

`sh scripts/reproduce_external_water.sh` verifies/downloads fourteen pinned USDA files, evaluates the frozen external model, runs the five targeted tests, audits saved traces and rebuilds this review/figure. It does not fit a model or run manuscript tools. The Colorado consumed-source audit can be regenerated separately with `sh scripts/reproduce_water_source_audit.sh`; its pinned methodology PDF and old source workbooks are required.

Saved traces: **3,880** method/schedule predictions; **210** nominal measured targets. Exact timestamp alignment, equal target sets, previous-observation arrival, forcing cutoffs, reported MAEs and numerical conservation all pass the saved-output checks. The full repository suite passed **55 tests**, including five new targeted timing/ET/conservation/missing-input tests.

The source audit and figures derive their numbers from saved JSON/traces. The original frozen protocol, model, target-source hashes and compressed predictions are retained. Original field-calibrated neutron measurements are not treated as error-free truth. The simplified water balance is not AquaCrop or a complete crop-response simulator.

### Primary sources

- [USDA LIRF 2008–2011 archive](https://doi.org/10.15482/USDA.ADC/1254006); [local field methodology PDF](../data/raw/crop_repair/LIRF_Methodology.pdf).
- [Bushland maize soil water](https://doi.org/10.15482/USDA.ADC/1526332), [water balance](https://doi.org/10.15482/USDA.ADC/1526334), [calendars](https://doi.org/10.15482/USDA.ADC/1526331), [weather](https://doi.org/10.15482/USDA.ADC/1526433). Weather metadata version 2 is used; all exact files are hash-pinned.
- [Bushland data descriptor, Scientific Data (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11794518/).
- [FAO-56 reference ET, hourly equation and Example 19](https://www.fao.org/4/x0490e/x0490e08.htm).

### Exact external source files

| Source file | DOI | SHA-256 |
| --- | --- | --- |
| 2016_15-min_weather_SWMRU_CPRL_1.xlsx | 10.15482/USDA.ADC/1526433 | `6b9707b3b10d9cc01472f63a604f6145bd18fa7edca255e487cd658a27254759` |
| 2016_East_Maize_Calendar_0.xlsx | 10.15482/USDA.ADC/1526331 | `d8720cc3af72d5595f8392079cd17f4a820f08bcebcb428f84b8763e29535fb2` |
| 2016_East_Maize_Soil-water.xlsx | 10.15482/USDA.ADC/1526332 | `8db21576dbe1c545790e39ab6f45c22bd6fba46622c5457a18ecfea0dbc7b000` |
| 2016_Maize_water_balance.xlsx | 10.15482/USDA.ADC/1526334 | `c4c0cbc83802ac802e0c3649cf8a88aac9b4c30e10184f4a9c61dee4a4ec1fba` |
| 2016_West_Maize_Calendar_0.xlsx | 10.15482/USDA.ADC/1526331 | `38aa41191a31cd13d73f207382b952520338ce68ea8370afbaf251efb002cb38` |
| 2016_West_Maize_Soil-water.xlsx | 10.15482/USDA.ADC/1526332 | `1f146e28a422d27bb428dd420e33df1d832d2ff81f7b3f602f3741149c159bda` |
| 2018_15-min_weather_SWMRU_CPRL_1.xlsx | 10.15482/USDA.ADC/1526433 | `c718bc7ddf7092d0abaaad4029bed2b6a0fcfd5c3ad0c1d7687c84ccdf5d229c` |
| 2018_East_Maize_Calendar_0.xlsx | 10.15482/USDA.ADC/1526331 | `8d9bd7eeca2031ef948f76110a32ea010b8c455ba75ea682bf46bac9f5898228` |
| 2018_East_Maize_Soil-water.xlsx | 10.15482/USDA.ADC/1526332 | `98f918004460c4cebc2622c63f72526bcaa5fad041410d52e8dd3250c92dba88` |
| 2018_Maize_water_balance.xlsx | 10.15482/USDA.ADC/1526334 | `caa54a2362911d2bfa4e0105f77d32f6a4e0720988c867c20d9cc3349b52d4b9` |
| 2018_West_Maize_Calendar.xlsx | 10.15482/USDA.ADC/1526331 | `39314b27d1f827cf7143fa15230aa1f8eca80c56e8ab9b62855c875f24d4413a` |
| 2018_West_Maize_Soil-water.xlsx | 10.15482/USDA.ADC/1526332 | `25367b71e8f139f846d4e88e79bce38ac92e9fa717049d81c7e1dd41039c5247` |
| README_Evett.txt | 10.15482/USDA.ADC/1526332 | `7071ea06685a624c9f43e592ffe32975f6d620573a9776ef33102dc8ff54d2f4` |
| README_Standard_Quality_Controlled_Research_Weather_Data_Bushland_TX.pdf | 10.15482/USDA.ADC/1526433 | `ed617ecd9ec2469ae488ee0182f94a4d27c0017e56b75296a75a6a7e204c376d` |

LIRF methodology PDF SHA-256: `1f1b7fbbb2098992bf7ea589c3801786f6ef6b160ce0fcfb70599eaf159d915a`. Official file ID 44334608; pinned MD5 `d90a9d2bef4ec5bb97ff1c84a4691262`.
