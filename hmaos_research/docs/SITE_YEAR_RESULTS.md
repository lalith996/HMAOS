# Site and year results from the verified evidence snapshot

Generated from `docs/VERIFIED_RESULTS.json` by `tools/build_verified_results.py`. Errors are retrospective prediction errors, not HMAOS intervention effects.

## Senegal Sangalkam trial

| Crop | Holdout year | Plot cycles | Treatment-history MAE | Combined-model MAE | Comparator minus model |
|---|---:|---:|---:|---:|---:|
| carrot | 2019 | 21 | 0.432 | 0.322 | +0.111 |
| carrot | 2020 | 21 | 0.900 | 0.108 | +0.792 |
| carrot | 2021 | 21 | 0.668 | 0.604 | +0.064 |
| carrot | 2022 | 21 | 0.530 | 0.584 | -0.054 |
| carrot | 2023 | 21 | 0.473 | 0.635 | -0.162 |
| carrot | 2024 | 21 | 0.422 | 0.201 | +0.221 |
| lettuce | 2019 | 21 | 0.501 | 6.416 | -5.915 |
| lettuce | 2020 | 21 | 0.826 | 0.284 | +0.542 |
| lettuce | 2021 | 21 | 0.513 | 0.686 | -0.173 |
| lettuce | 2022 | 21 | 0.235 | 0.465 | -0.230 |
| lettuce | 2023 | 21 | 0.477 | 0.748 | -0.271 |
| lettuce | 2024 | 21 | 0.628 | 0.855 | -0.227 |
| lettuce | 2025 | 21 | 0.518 | 0.663 | -0.145 |
| tomato | 2019 | 21 | 1.810 | 1.855 | -0.046 |
| tomato | 2020 | 21 | 1.032 | 2.429 | -1.397 |
| tomato | 2021 | 21 | 1.121 | 1.006 | +0.115 |
| tomato | 2022 | 21 | 1.456 | 3.831 | -2.375 |
| tomato | 2023 | 21 | 2.041 | 3.402 | -1.361 |
| tomato | 2024 | 21 | 2.424 | 2.709 | -0.285 |
| tomato | 2025 | 21 | 1.040 | 1.045 | -0.005 |

MAE and differences are kg m⁻². Negative differences are failures against treatment history.

## Colorado maize farm

| Test year | Measured intervals | Fixed one-step MAE | Persistence MAE | Fixed open-loop MAE | Initial-state persistence MAE |
|---:|---:|---:|---:|---:|---:|
| 2013 | 426 | 13.02 | 23.67 | 29.60 | 23.77 |

All errors are mm. The open-loop model fails against persistence.

## Colorado sunflower farm

| Year | Targets | Updated MAE | Updated persistence | Open-loop MAE | Open-loop persistence |
|---:|---:|---:|---:|---:|---:|
| 2008 | 85 | 25.63 | 20.17 | 59.74 | 27.82 |
| 2009 | 28 | 18.08 | 13.29 | 77.03 | 42.42 |
| 2010 | 84 | 22.81 | 13.64 | 100.57 | 54.25 |
| 2011 | 138 | 16.41 | 19.97 | 74.44 | 19.36 |
| 2012 | 397 | 18.35 | 26.21 | 67.09 | 21.29 |
| 2013 | 324 | 20.22 | 22.93 | 47.92 | 24.22 |
| 2014 | 312 | 14.58 | 12.10 | 59.00 | 27.57 |
| 2015 | 328 | 16.04 | 20.49 | 65.02 | 28.51 |
| 2016 | 286 | 19.25 | 22.96 | 58.92 | 21.75 |

All errors are mm. These years share the same farm; they are not independent sites.

## Bushland Texas sunflower site

| Year | Lysimeter | Targets | Primary updated MAE | Equal-information persistence | Difference model minus persistence |
|---:|---|---:|---:|---:|---:|
| 2009 | NE | 7 | 22.87 | 22.73 | +0.14 |
| 2009 | SE | 7 | 25.59 | 19.10 | +6.50 |
| 2011 | NE | 7 | 29.80 | 17.94 | +11.86 |
| 2011 | SE | 7 | 28.31 | 8.36 | +19.95 |

All errors are mm. Positive differences are failures against persistence. Two lysimeters at the same site do not provide two independent farms.

## Pune water-state scenario

| Scenario period | Policy | Irrigation L | Low-moisture cell-days | Final mean storage mm |
|---|---|---:|---:|---:|
| 2025-02-01 to 2025-02-28 | hmaos | 224 | 92 | 0.0 |
| 2025-02-01 to 2025-02-28 | simple_capped_rule | 224 | 92 | 0.0 |
| 2025-02-01 to 2025-02-28 | fixed_daily_schedule | 224 | 92 | 0.0 |
| 2025-02-01 to 2025-02-28 | fixed_weekly_schedule | 32 | 100 | 0.0 |

Four simulated cells receive the same historical gridded weather. Storage, ET and crop response are not measured on a farm; harvest is not modeled.

## Interpretation

The Senegal analysis has mixed crop and year directions. Colorado open-loop performance deteriorates, and every Texas primary lysimeter-year has higher error than persistence. No row estimates an HMAOS-selected farming outcome. Random seeds, simulation cells, treatment rows and repeated measurements are not independent farms.

## October evidence replay

| Site:crop:year | Decisions | Sufficient | Coverage |
|---|---:|---:|---:|
| bushland_texas:sunflower:2009 | 174 | 14 | 8.0% |
| bushland_texas:sunflower:2011 | 190 | 14 | 7.4% |
| colorado_lirf:maize:2013 | 2112 | 438 | 20.7% |
| colorado_lirf:sunflower:2014 | 1608 | 324 | 20.1% |
| colorado_lirf:sunflower:2015 | 1692 | 340 | 20.1% |
| colorado_lirf:sunflower:2016 | 1584 | 323 | 20.4% |

HMAOS is identical to the same rule with the same gate in every natural case.

## October held-out maize crop response

| Treatment | Measured plots | Observed mean kg/ha | Model kg/ha | Absolute error kg/ha |
|---:|---:|---:|---:|---:|
| 1 | 3 | 15699.4 | 11236.2 | 4463.2 |
| 2 | 4 | 13076.0 | 11236.2 | 1839.8 |
| 3 | 4 | 15300.7 | 11236.2 | 4064.5 |
| 4 | 4 | 14848.3 | 11236.2 | 3612.1 |
| 5 | 4 | 13066.1 | 11236.2 | 1829.9 |
| 6 | 4 | 10600.2 | 11126.2 | 526.0 |
| 7 | 4 | 15099.0 | 11236.2 | 3862.7 |
| 8 | 4 | 13902.9 | 11236.2 | 2666.6 |
| 9 | 4 | 12119.8 | 11211.6 | 908.2 |
| 10 | 4 | 10898.3 | 11002.0 | 103.7 |
| 11 | 4 | 12064.1 | 10849.4 | 1214.7 |
| 12 | 3 | 8567.1 | 10444.2 | 1877.1 |

These are 2013 measured grain targets at 15.5% moisture from one Colorado farm. The crop model fails against the training-mean yield baseline. The planner simulations are unvalidated counterfactual mechanics, not farm effects.
