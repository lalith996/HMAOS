# Smart Agricultural Technology: HMAOS evidence and submission review

**Review date:** 17 October 2026. **Decision:** HMAOS has an applied agricultural-computing topic, but the present package is **not a defensible claim of a superior farm decision system or a guaranteed SAT submission fit**. The new reserved-data test is valuable negative and mixed evidence. Keep it intact; do not retune and call these sites untouched again.

## Why this is relevant to SAT

*Smart Agricultural Technology* publishes applied smart-agriculture systems and algorithm work. A 2025 [SAT editorial](https://www.sciencedirect.com/science/article/pii/S2772375525001613) explicitly includes decision-support systems and algorithm development. The [publisher's agriculture-journals page](https://shop.elsevier.com/journals/subjects/life-sciences/agricultural-and-biological-sciences/agricultural-science/agricultural-computer-and-electronic-systems) describes SAT as the applied companion to *Computers and Electronics in Agriculture*. Relevance of the topic does not establish novelty, crop usefulness, or acceptance. Recent SAT irrigation examples report [commercial-farm testing](https://www.sciencedirect.com/science/article/pii/S2772375525000371) or [greenhouse deployment](https://www.sciencedirect.com/science/article/pii/S2772375525001182), a different evidence level from this offline replay.

## What was completed

- Prespecified a low-moisture **proxy-alert**, abstain, and delayed-record query problem in [the frozen protocol](SAT_RESERVED_ADVISORY_PROTOCOL.md). This is not a water-volume recommendation.
- Downloaded two previously unused public agricultural sensor archives: [Rothamsted wheat/arable](https://doi.org/10.6084/m9.figshare.28536032.v1) and [Virginia corn/cotton irrigation treatments](https://doi.org/10.13031/25371214.v1). Raw-file hashes, parser, policy, tests and protocol were pinned in [the freeze manifest](../results/sat_reserved/freeze_manifest.json) before numerical scoring. This was a local freeze, not registered preregistration.
- Recorded original file identifiers, selected channels, observed date ranges, units/depth uncertainties and daily transformations in the [source provenance ledger](SAT_SOURCE_PROVENANCE.md).
- Both source pages identify their datasets as CC BY 4.0. A public release should retain author credit, DOI, license and any upstream file notices.
- Used the first 35% of each series' calendar dates to fit a 25th-percentile alert label, scale, residuals and secondary query cutoff. The remaining dates were scored once. Today's daily target was hidden at the decision time. Delays of 0, 1 and 3 additional days were evaluated; one day was primary.
- Compared seven methods using the same observations, threshold and (where applicable) one-query-per-five-date cap: persistence, a cost-sensitive persistence rule, request-every-abstention persistence, cost-sensitive trend, request-every-abstention trend, calibration-selected query margin, and the **online 60-day residual adaptation** candidate. The declared loss is 2 per false alert, 4 per missed proxy-low day, 0.60 per abstention and 0.12 per request. These costs are study assumptions, not measured farm economics.
- Preserved individual [dated decisions](../results/sat_reserved/decisions.jsonl), [calibration](../results/sat_reserved/calibration.json), [source/series/year/delay results](../results/sat_reserved/report.json), and [independent row audit](../results/sat_reserved/independent_audit.json). The audit recalculated loss and checked source chronology, common targets, duplicate dates, stale evidence and request caps. It found zero violations across 12,215 decision rows.

## Primary observed result

Lower declared loss is better. All values below use the prespecified extra one-day observation delay and are **loss per date with a measured target**. Rothamsted contributes 173 measured evaluation dates; Virginia contributes 368 across five eligible treatment streams from one site and year. These are not 541 independent farms.

| Setting | Persistence | Request every abstention | Online candidate | Candidate coverage, all dates | Candidate requests | Paired 95% block interval for candidate's minimum advantage over all baselines |
|---|---:|---:|---:|---:|---:|---:|
| Rothamsted wheat, 2022 | 0.0462 | 0.0349 | **0.0160** | 97.7% | 3 | −0.0322 to 0.0222 |
| Virginia corn/cotton, 2021 | **0.1250** | 0.1660 | 0.1248 | 82.6% | 36 | −0.0674 to 0.0401 |

The online candidate has the smallest point-estimate loss at Rothamsted. In Virginia it is effectively tied with raw persistence. Both descriptive paired intervals cross zero; the **prespecified success criterion failed**. The interval resamples 14-day calendar blocks and keeps the Virginia streams in the same block. Seven Virginia blocks and thirteen Rothamsted blocks limit precision.

Results are heterogeneous within Virginia. On the corn full-irrigation stream, persistence made zero loss and the online candidate made 0.1584 per measured date. On cotton full irrigation, the candidate reduced loss against persistence (0.2303 versus 0.4054), but this stream is not an independent site. The five-stream breakdown and all seven primary methods are in [the report](../results/sat_reserved/report.json) and [figures](../results/sat_reserved/primary_loss_by_site.png), [treatment differences](../results/sat_reserved/virginia_treatment_differences.png).

**Exclusions:** Virginia cotton precision irrigation had fewer than 30 measured dates in calibration or evaluation. The Virginia corn precision stream failed the minimum 20-residual requirement for the 3-day sensitivity only. Both are retained in the report; the primary 1-day result includes corn precision. Rothamsted source numeric units are unresolved in the workbook's unit row. The Virginia `SM_1` depth mapping is unresolved. Thresholds are therefore defined separately for each series and are not pooled.

The Rothamsted archive description calls the dataset a three-month measurement, while the selected arable workbook channel spans 4 November 2021 to 27 July 2022 (266 calendar days). The [associated paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12177284/) discusses the April–June wheat/grass uptake period, whereas this replay's evaluation starts in February. That discrepancy needs clarification before treating all dates as one continuous wheat growth period. The replay uses the workbook timestamps as supplied and does not assert a crop-stage label for each date.

## Claim boundary for a SAT submission

| Can be stated from this project | Cannot be stated from this project |
|---|---|
| A reproducible retrospective comparison of evidence-aware proxy alerts under simulated sensor delays and request costs. | HMAOS improves measured crop yield, irrigation water use, profit, or plant stress. |
| A local frozen test on two previously unused agricultural settings; an apparent gain at Rothamsted and no reliable across-site advantage. | The adaptive policy consistently beats simple persistence or a query-every-abstention rule. |
| Dated source provenance, explicit missingness, exclusions, same-information baselines and negative results. | The 18-role hierarchy, retrieval prose, rotation planner or digital twin caused the proxy-alert result. |
| Software chronology and cap invariants passed the recorded audit. | Real-world telemetry reliability, actual archive-request delays, or a field-deployed decision benefit. |

The 25th-percentile label is a within-series numeric low-moisture proxy, **not** an agronomically validated deficit threshold. The delay and archive query are constructed replay conditions because the sources lack advice-time transmission logs. No HMAOS action was applied to a crop, and no crop response was measured. The older IPA manuscript remains a separate component-evaluation draft; its broad architecture and retrieval tables must not be silently presented as evidence for this SAT alert experiment. No manuscript was edited in this stage.

## What would change the readiness decision with laptop/public data only

1. **Define a crop-relevant target from independently documented site metadata.** Establish sensor units/depth and a crop/soil decision threshold from a source independent of the evaluation readings. Until then, keep the endpoint named a proxy alert. Do not select a threshold for the best test score.
2. **Develop a useful method on consumed data only.** The current online window helped one site but did not satisfy the two-setting criterion. A next method should model expected value of a record and its calibrated error, with query opportunity cost and abstention consequences. Derive the query rule on the consumed Karnataka, Germany, Rothamsted and Virginia data, and compare it with persistence and equal-access simple request policies. These sites then count as development evidence.
3. **Freeze before a third genuinely new agricultural setting.** Select a public dataset with explicit sensor depth/units and at least one full independent crop season. Write parser, split, costs, primary measure, acceptance/failure rule and source-level uncertainty plan before viewing new targets. Keep every exclusion and initial parser outcome. One new site cannot alone establish broad transfer; multiple distinct sites/seasons would be stronger.
4. **Evaluate operations if public logs permit.** Seek original observation and receipt timestamps, outages or request acknowledgments. Without them, label latency experiments as simulated. A public time-stamped sensor archive with both clocks would test the systems claim more directly.
5. **Prepare the submission only after the evidence is fixed.** Release code, source DOIs and hashes, result-generation instructions, individual decisions, missingness/exclusion ledger, and a numerical claim audit. Check source licensing before redistributing raw workbooks. Use a title and abstract that describe the actual component and endpoint; the 18-agent roster is implementation context.

If further independent tests still show no gain over the simple rule, the defensible output is a transparent case study/benchmark of failure modes, whose SAT acceptance remains uncertain. It would be scientifically wrong to manufacture a positive result by changing costs, windows, sites or thresholds after inspecting these scores.

## Reproduction

From the project root with project dependencies installed, `bash scripts/reproduce_sat_reserved.sh` verifies or downloads the public sources, protects the existing freeze and score, regenerates the audit figures, and runs focused tests. To check each stage separately:

```bash
PYTHONPATH=src .venv/bin/python tools/acquire_sat_sources.py --verify-only
PYTHONPATH=src .venv/bin/python tools/run_sat_reserved.py verify
PYTHONPATH=src .venv/bin/python tools/audit_sat_reserved.py
.venv/bin/python -m unittest tests.test_sat_advisory -v
```

On a fresh machine, omit `--verify-only` to download and verify the pinned public files. The already written score is deliberately protected against a second `evaluate` run. A full new study needs a separately named protocol and result directory.
