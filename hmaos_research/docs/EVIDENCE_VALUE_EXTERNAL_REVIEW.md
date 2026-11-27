# Evidence-value policy: executed external review

**Status, 14 October 2026:** the new cost-sensitive advisory policy was implemented, frozen before external scoring, and compared against five equal-information baselines on two public observation sources. It **did not meet** its prespecified superiority criterion. This is a project review, not manuscript text or an acceptance claim.

## What was built

The policy combines a calibration-derived distribution of dated moisture prediction errors, age of the last arrived record, asymmetric declared error costs, abstention, the estimated value of one delayed past-record query, and a one-query-per-five-dates cap. The binary output means `request-positive`, `request-zero`, or `abstain` relative to a site-specific calibration quantile. It is **not** an irrigation depth, crop-water deficit estimate, or farm action. The 18-role HMAOS system remains implementation context; this experimental policy has not been promoted to the operating irrigation coordinator because superiority was not shown.

The exact rules, splits, declared costs and success criterion are in [EVIDENCE_VALUE_POLICY_FREEZE.md](EVIDENCE_VALUE_POLICY_FREEZE.md). The initial freeze manifest records the protocol, code, tests, source metadata and raw-file hashes. The dates and query opportunities are replayed from public historical measurements. Extra observation delays of 0, 1 and 3 days and the ideal archive query are **constructed scenarios**; neither source records operational arrival timestamps or HMAOS actions.

## Sources and populations

| Setting | Observed target | Calibration | External score | Experimental unit |
|---|---|---|---|---|
| Karnataka, India, [Rao v4](https://doi.org/10.5281/zenodo.22115379) | Daily mean of valid 15-minute VWC readings at the 15-cm point, ≥48 readings/date | 2022 | 2023–June 2025 | One field site, repeated dates |
| Germany, [Reitz et al. v1](https://doi.org/10.5281/zenodo.19134016) | Published daily VWC for the 0–15-cm layer in five managed-grassland plots | First 35% of each plot's calendar dates | Remaining dates, parts of 2021–2024 | One facility, five related plots, repeated dates |

Percent moisture was converted to volumetric fraction. The German layer and Karnataka point depth are different measurement supports; thresholds are estimated separately. These sources document moisture trajectories, not plant stress labels, irrigation need, yield, water savings, farmer practice or crop response.

## The parser amendment and preserved failure

The first frozen score produced Karnataka results but excluded Germany: a 2020 annual German workbook includes a `2021-01-01` boundary row and the initial parser rejected its year. The original incomplete report remains at `results/evidence_value_external/report.json`. A separately hashed, parser-only amendment skips rows outside each workbook's named year and then scores both sources. It changes no policy, baseline, loss, split, or source measurement. German metrics had not been generated before the amendment. Because the repair followed an external run, the German result is disclosed as **post-freeze amended evidence**, not an untouched confirmatory test. Karnataka's source results are byte-for-byte identical across the first and amended reports.

The first runner accidentally labels the German series `:10cm`; the underlying workbook and adapter use `Moisture - T1`, the **0–15-cm layer**. The immutable raw output retains that erroneous identifier. The audited year CSV corrects the *label only* to `:0-15cm-layer`; no number changes. See [EVIDENCE_VALUE_PARSER_AMENDMENT.md](EVIDENCE_VALUE_PARSER_AMENDMENT.md).

## Prespecified primary comparison: one extra observation-delay day

Declared loss is lower when better, under the fixed illustrative cost weights (false positive 2, missed dry target 4, abstention 0.60, query 0.12). It is not a measured agronomic or economic utility. Both sites have a 90% interval-stability and persistence comparison, but the strongest comparator here is querying every eligible abstention.

| Prespecified policy | Karnataka loss | Germany loss |
|---|---:|---:|
| Last-observation persistence | 0.1262 | 0.0684 |
| Age-≤1-day persistence | 0.6000 | 0.6000 |
| 90% empirical interval stability | 0.1358 | 0.0858 |
| Same cost policy, no query | 0.0726 | 0.0471 |
| Query every eligible abstention | **0.0713** | **0.0453** |
| Evidence-value query policy | 0.0726 | 0.0465 |

| Site | Measured / all test dates | Policy | Loss / measured date | Advice coverage, all dates | Queries | Missed low-moisture dates | False positive advice |
|---|---:|---|---:|---:|---:|---:|---:|
| Karnataka | 903 / 912 | Evidence value | 0.07265 | 92.7% | 0 | 24 | 13 |
| Karnataka | 903 / 912 | Query every abstention | **0.07127** | 93.8% | 23 | 20 | 14 |
| Karnataka | 903 / 912 | Same cost policy, no query | 0.07265 | 92.7% | 0 | 24 | 13 |
| Germany | 5,068 / 5,940 plot-dates | Evidence value | 0.04650 | 87.1% | 19 | 67 | 49 |
| Germany | 5,068 / 5,940 plot-dates | Query every abstention | **0.04530** | 87.4% | 73 | 58 | 49 |
| Germany | 5,068 / 5,940 plot-dates | Same cost policy, no query | 0.04710 | 86.9% | 0 | 70 | 49 |

The policy queries sparingly because its frozen rule requires at least 10 query-value calibration cases within an age band or 20 pooled cases. At the primary delay, Karnataka has only 6 eligible calibration cases. Four of five German plots also fall below the pooled support threshold; one has 22. This is a predeclared support rule, not a reason to change the threshold after seeing test scores.

The nominal 90% persistence interval covers 88.4% of scoreable Karnataka targets and 84.6% of scoreable German plot-dates at the primary delay. The uncertainty representation therefore also falls short of its nominal coverage in these settings; it should not be described as calibrated external uncertainty.

At zero extra delay the query methods equal the no-query policy, as no pending past record exists. At three extra days, the evidence-value policy has loss 0.1010 in Karnataka and 0.0757 in Germany; querying every abstention has 0.1010 and 0.0719 respectively. The complete six-method, three-delay results and each plot/year are saved in `report.json` and `primary_by_year.csv`. The age-≤1 baseline abstains on every date when the delay is at least one extra day; it is a deliberately simple comparator and does not drive the conclusion against the strong query baseline.

The paired 14-day calendar-block interval for the **minimum advantage over all five baselines** is −0.00550 to 0.00000 in Karnataka and −0.00228 to −0.00026 in Germany. The required lower bound above zero fails at both sites; the prespecified success flag is `false`. Five German plots are not five independent sites, and the bootstrap is descriptive for serially dependent dates.

## Audit and laptop-only operational check

The independent accounting audit passed 123,336 decision rows across 108 series × delay × method groups. It recomputed declared losses and source aggregates, checked that each cited observation predates its advice date, confirmed no more than one query per five dates, and verified the Karnataka first-run/amended-run equality. It did not independently validate source sensor calibration or the arbitrary cost weights.

Five offline replays on this laptop yielded median **0.119–0.185 ms per decision** across six series and the two query-capable policies, excluding loading and calibration. This measures local code execution only. It does not measure network retrieval, sensor delay, advice delivery, farmer response, or an intervention. No physical pot, farm or controlled sensor dataset could be collected under the available laptop-only constraint.

## Decision after reviewing the results

**Do not claim the new policy outperforms a simple query-every-abstention policy, improves irrigation, saves water, increases yield or is ready for *Computers and Electronics in Agriculture*.** Its value-aware query feature has not shown a benefit on these two settings. A new policy chosen in response to these results would be development work and needs fresh reserved test sites before an external superiority claim. Do not retune this report's thresholds or costs and call the same series independent validation.

With laptop-only access, the defensible near-term direction is a reproducible negative or mixed-result methods case study: dated evidence provenance, fair access, explicit abstention, strong baselines, measured public soil-moisture records, and full failures. A stronger positive CEA submission would require a genuinely novel policy that beats strong simple rules in new settings and stronger original controlled operating evidence. The [journal's stated scope](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699) places particular emphasis on technical innovation and treats public-dataset-only prototyping as preliminary, asking authors to collect a rigorous controlled dataset before submission. The offline replay does not satisfy that author-collected agricultural evidence expectation.

## Reproduce without editing a manuscript

After installing the project environment, run `python tools/acquire_evidence_value_sources.py` to verify the published archive checksums. The initial and amended outputs are deliberately immutable. Run `python tools/run_evidence_value_external.py verify` to check the original freeze, `python tools/audit_evidence_value_external.py` for independent score accounting, `python tools/plot_evidence_value_external.py` for two descriptive figures, and `python tools/measure_evidence_value_replay.py` for a new laptop-specific runtime measurement. The source data remain in `data/raw/evidence_value_external/`; review source rights before distributing raw German records. The figures and full decision ledger are under `results/evidence_value_external_parser_amendment/`.
