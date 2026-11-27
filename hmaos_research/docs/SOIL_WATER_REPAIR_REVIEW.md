# Soil-water model repair: results and decision

Executed 2 October 2026. No manuscript was written or edited. The model and inputs were frozen before scoring the reserved 2009 and 2010 experiments. Both years are now consumed test information.

## What changed

- The corrected balance calculates daily evapotranspiration before draining excess supply. This fixes a flux-order approximation in the older model; it does not by itself validate the model.
- Initialization uses the first measured deficit. Later state updates use only observations assumed to have arrived. Delayed updates reconstruct the subsequent state; saved earlier predictions are not revised.
- A simplified model with separate transpiration and surface evaporation was evaluated alongside a simpler single-coefficient balance. The simpler family was selected on development years 2011–2013 before reserved testing. This development-only amendment is recorded in the protocol.
- Persistence, the default balance, the fitted simple balance and the alternative physical model get the same dated measurements. Source manually adjusted canopy coefficients and source predicted deficit are excluded.

These are explicit approximations inspired by [FAO-56 chapter 8](https://www.fao.org/4/x0490e/x0490e0e.htm) and the source field dictionary. They are not AquaCrop, a complete dual-coefficient implementation, or new physical equations.

## Frozen, previously untouched test outcomes

| Experiment | Targets | Selected MAE, mm | Persistence | Default balance | Fitted simple balance | Evaporation model |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2009 | 168 | 6.955 | 11.938 | 8.576 | 7.507 | 6.989 |
| 2010 | 126 | 9.123 | 19.925 | 10.705 | 10.158 | 8.938 |

The main superiority criterion is **not met**. It required at least 10% lower MAE than every comparator in each year, together with a positive lower descriptive paired interval. That target was an internal research decision, not a journal acceptance rule.

## Paired comparisons under nominal updates

| Year | Comparator | Selected relative MAE improvement | Baseline minus selected 95% interval, mm | Criterion |
| --- | --- | ---: | --- | --- |
| 2009 | Evaporation model | 0.48% | [-0.711, 1.416] | Not met |
| 2009 | Fitted simple balance | 7.36% | [0.198, 1.058] | Not met |
| 2009 | Persistence | 41.74% | [2.093, 8.217] | Met |
| 2009 | Uncalibrated balance | 18.90% | [0.425, 3.213] | Met |
| 2010 | Evaporation model | -2.07% | [-0.440, 0.717] | Not met |
| 2010 | Fitted simple balance | 10.19% | [0.043, 1.370] | Met |
| 2010 | Persistence | 54.21% | [7.243, 14.204] | Met |
| 2010 | Uncalibrated balance | 14.78% | [-0.365, 2.481] | Not met |

The selected model improves on persistence in both years. Against the fitted simple balance it improves by 7.36% and 10.19%; against the evaporation model it improves by only 0.48% in 2009 and is 2.07% worse in 2010. The intervals comparing the two physical families cross zero. The 2010 default-balance comparison also has an interval crossing zero. This does not establish dependable superiority over all strong comparators.

Intervals use 2,000 seven-day calendar-block resamples with all treatments resampled together, seed 20261002. They describe variation conditional on these two experiments, not independent farms, model-selection uncertainty, reference error, or prospective performance.

## Measurement delays and drift

| Year | Update assumption | Selected MAE, mm | Persistence MAE, mm |
| --- | --- | ---: | ---: |
| 2009 | Next-day arrival | 6.955 | 11.938 |
| 2009 | Three extra days of delay | 7.564 | 11.522 |
| 2009 | No updates after initialization | 18.791 | 57.519 |
| 2010 | Next-day arrival | 9.123 | 19.925 |
| 2010 | Three extra days of delay | 8.707 | 19.105 |
| 2010 | No updates after initialization | 27.222 | 21.556 |

The 2010 no-update model remains worse than its equally informed persistence baseline. Measurement updates reduce drift; they do not prove autonomous full-season crop simulation. Occasional lower error with delayed updates also deserves investigation of measurement timing and error, rather than selecting a favorable delay.

## Source quality and scope

The public [USDA LIRF 2008–2011 archive](https://doi.org/10.15482/USDA.ADC/1254006) supplies measured 0–105 cm deficit, recorded irrigation/rain, station grass ETo, and planting dates. The archive contains four field replicates per treatment, but the scored deficit column is their treatment mean. Twelve year-treatment series across two years share **one research farm**. They are not twelve independent farms. The earlier-year tests are neither prospective validation nor an independent-site test.

The replay uses current-day recorded weather and original experimental irrigation. It estimates end-of-day state conditionally; it is not an operational morning weather forecast. Exact measurement clock times and delivery logs are absent, so end-of-day measurement timing and next-day arrival remain assumptions.

Blank rain/irrigation cells are conditionally treated as no logged event; that is not a source-confirmed zero. In the strict all-numeric intervening-management sensitivity, only six nominal 2009 targets and zero nominal 2010 targets remain. The uncertainty around missing-event conventions therefore remains a substantive limitation. Raw source files retain pinned MD5 and SHA-256 hashes.

Post-scoring wording clarification: the frozen protocol calls AC and AF source-predicted deficit columns. The dictionary identifies **AC and AE** as predicted columns; AF is measured active-root-zone deficit. The executable reads only AD measured fixed-profile deficit and reads neither AE nor AF. This corrects the description without changing the frozen protocol, code, model or numerical results.

## What is resolved and what is still open

| Blocker | Current finding |
| --- | --- |
| Water-balance accounting | Corrected and checked numerically; simplified process assumptions remain. |
| Assumed initialization | Replaced by measured initialization with the same input for all methods. |
| Current-target leakage | Scoring precedes assumed arrival; date and mutation checks pass. |
| Independent test of a revised model | Two previously unread experiments tested after freezing; both share the development farm. |
| Reliable superiority | Better than persistence; required superiority over all strong comparators is not established. |
| Full-season drift | Still fails in the 2010 no-update case. |
| Reliable input conventions | Blank-event and measurement-timing uncertainty remains. |
| Validated crop-response and HMAOS intervention effect | Not resolved by this water-state study. |
| Novelty and Q1 readiness | Known model components; publication readiness is not established. |

## Reproduction and verification

`sh scripts/reproduce_soil_water.sh` checks eight pinned public source files, evaluates the frozen models, runs the water-model tests, audits individual traces and rebuilds this research review and figure. It never runs development fitting or a manuscript builder. The raw daily trace is regenerated; the deterministic compressed trace is retained in the release.

The audit checked 21,780 daily method/schedule traces and 294 nominal measured targets. No future/current observation was assimilated before scoring, no numerical mass-balance violation was found, and reported MAEs agree with individual traces. Fifty repository tests passed, including five new tests for conservation, observation timing, delayed arrival, equal inputs, and open-loop independence.

The earlier [2011 crop-model water failure](BLOCKER_REPAIR_REVIEW.md) and Texas transfer failure remain unchanged. No HMAOS yield, water-saving or profit claim is supported.

## Next research decision

Preserve this model and the two new tests. Use the consumed years only for diagnosis: inspect measurement clock-time ambiguity, event logging, and profile-depth assumptions. Resolve these from source documentation or independent records before adding complexity. A future revision must reserve a genuinely new dataset before scoring; 2009/2010 cannot be reused as untouched tests. Independent-site maize water and crop-response validation is the next evidence requirement before optimizing an irrigation policy. Keep any simulation policy gains explicitly conditional until an intervention study becomes possible.
