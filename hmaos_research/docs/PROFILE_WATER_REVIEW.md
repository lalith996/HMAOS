# Reserved 2013 profile test: unavailable accuracy evaluation

The profile-depth revision and model selection were completed on consumed 2016/2018 observations. The soil table is externally published but calibrated from 1990, not independent per-tube hydraulic measurements. Eight point readings approximate means for assumed 20-cm cells over 0–1.6 m. The selected model was frozen before target access. No manuscript was edited.

**Zero eligible predictions were produced. No MAE, confidence interval, superiority or validation claim is available.** The station pressure column was missing throughout the year. The original strict weather adapter required recorded pressure, so every reconstruction interval was excluded. Preflight recorded this but lacked an adequate completeness stop; that workflow gap is now explicit.

Weather preflight: `{"missing_station_intervals": 35039}`.

| Schedule | No arrived initialization | Missing numeric forcing |
| --- | ---: | ---: |
| clock_minus_1h | 8 | 100 |
| delay10 | 16 | 92 |
| delay3 | 16 | 92 |
| fc_minus_0_02 | 8 | 100 |
| fc_plus_0_02 | 8 | 100 |
| nominal | 8 | 100 |
| open_loop | 8 | 100 |

Source soil accepted 108 complete profiles, but missing forcing prevented scoring. Zero prediction checks were exercised; absence of numerical violations in an empty trace is not proof of conservation or causality. All first-run input/output/code hashes and exclusions are preserved. The target profiles were accessed and are now consumed information.

A separately reserved 1994 candidate uses unchanged coefficients and an adapter permitting the FAO altitude-based pressure approximation, with an added metadata stop. Its primary test stopped before numeric soil-water access: neither side supplies usable measurement clocks. Recorded pressure is present throughout 1994, so that year does not exercise the fallback. Neither the original 2013 freeze nor its empty results are overwritten. See the [stage review](PROFILE_WATER_STAGE_REVIEW.md), [second reservation](PROFILE_WATER_SECOND_RESERVATION.md) and [second protocol](PROFILE_WATER_SECOND_PROTOCOL.md).

[Source soil properties and calibration pedigree](https://doi.org/10.1016/j.agwat.2016.08.009); [FAO-56 altitude pressure equation](https://www.fao.org/4/x0490e/x0490e07.htm). No crop or HMAOS intervention effect, independent-site superiority or Q1 readiness is established.
