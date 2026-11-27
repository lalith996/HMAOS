# HMAOS: SAT project and evidence review

Date: 22 October 2026. The reproducibility package is ready for technical inspection and development of a **narrow retrospective benchmark paper**. A claim of superior HMAOS advice or farm outcomes is unsupported. This is not a declaration of SAT submission readiness or acceptance.

## Completed in this stage

- Completed weather/irrigation model development on **6,330 plot-dates in eight already-inspected experiments**. Retained 19 configurations, including rejected request corrections and blend weights.
- Selected `flux_online_10_45` among four candidate configurations using equal-experiment development loss. Its development mean loss was 0.3132; the simple fixed-coefficient comparator achieved 0.3128. These are development figures, not independent validation.
- Froze the method, sources, thresholds, costs and primary failure rule before acquiring two unused 2023 soil-profile experiments. No tuning followed their results.
- Scored **683 unique plot-dates and 7,513 method-decisions**, using ten comparators. Audited all saved losses, common targets, delayed feedback and frozen hashes with zero violations.
- Refit the frozen model from raw development files and reproduced all 22 method/experiment metric sets. The comparison is a reproducibility check, not a new test.
- Added a separate immutable evidence interface and target-free advice service. The evaluator alone holds the current target. All 683 candidate decisions matched the frozen implementation within the stated numerical tolerance.
- The full project suite passed **103 tests**. The portable cotton package includes 12 focused tests; it does not claim to contain the entire research repository.
- Exported five figures in PNG/SVG/PDF, five detailed CSV tables, individual decisions, cost sensitivity, matched-coverage curves and a documented source screen. No manuscript or old test was rewritten.
- Extracted the local ZIP into a clean temporary folder and successfully ran its complete reproduction workflow and 12 focused tests. This used existing installed Python dependencies; a fresh dependency installation on another machine has not been tested.

## New reserved results

Lower loss is better. Loss weights are declared assumptions, not money. Success required at least 0.02 lower loss than the best comparator in **each** experiment.

| 2023 experiment | Plot-dates | Positive proxy targets | Candidate loss | Best comparator and loss | Candidate coverage | Criterion |
|---|---:|---:|---:|---|---:|---|
| IRATE | 383 | 75 | 0.2005 | query_abstain (0.1745) | 74.4% | Failed |
| TILL | 300 | 0 | 0.2027 | persistence (0.0480) | 74.0% | Failed |

IRATE compares almost equal coverage: the candidate issued advice on 285/383 cases and made nine false alerts; request-if-abstaining issued advice on 284/383 and made three false alerts, with 12 requests. Neither missed a positive target among issued advice. The candidate's additional errors outweighed its saved request costs under the primary weights.

TILL contains **no positive targets**. Persistence made no classification errors and abstained only on 24 initial missing-history cases. The candidate made seven false alerts and abstained on 78 cases. This identifies an unnecessary-alert/abstention failure in this observed regime; it cannot estimate detection sensitivity for drought or crop stress.

The secondary cost analysis changes some rankings. These panels remain sensitivity results; they do not replace the failed primary criterion. Matched-coverage curves are retrospective diagnostics, not operating guarantees. Both reserved experiments share Maricopa, a field identifier and 2023 weather, so their records are correlated and do not constitute 683 independent farms.

## What the architecture change accomplishes

The new service separates received evidence, inference, proxy alerts, source identity and evaluation. It rejects unavailable or invalid evidence, duplicated feedback, incomplete forcing and live-irrigation mode. Explicit method selection prevents a hidden switch to whichever method won the test. The original 18-role architecture remains implementation context; its contribution has not been established.

See [architecture](SAT_ARCHITECTURE_20261022.md), [frozen protocol](SAT_FLUX_PROTOCOL_20261022.md) and [paper claim/source map](SAT_PAPER_CLAIM_MAP_20261022.md).

## What still prevents a confident SAT recommendation

1. **Scientific contribution:** the new method failed the stated comparison. A transparent failure-mode benchmark can be scientifically useful, but its novelty and practical importance still need a convincing paper-level argument. More architectural complexity is not evidence of benefit.
2. **Agronomic endpoint:** 0.65 is extrapolated to a fixed 40–120 cm subprofile. It is not a validated crop-stress or whole-root-zone decision threshold. The paper must retain “proxy alert”, or a future study must independently justify a stronger endpoint before testing it.
3. **External and operational validity:** the new tests share one centre and year; receipt delay, instantaneous requests, prior-day management access and costs are assumed. A compatible different-region dataset or actual receipt logs would strengthen the corresponding claims. The screened Texas calendar provides irrigation dates but lacks amounts; this does not prove amounts are unavailable elsewhere.
4. **Submission completion:** the current release supplies project evidence, not a rewritten SAT manuscript. The old IPA drafts contain different studies. A focused benchmark manuscript needs a fresh sentence-level claim/reference audit, author-approved declarations and a permanent code/data release before submission.

No field trial is required to honestly report these retrospective measurements and software checks. Measured yield, delivered irrigation, water savings or profit improvements require different evidence. Neither software repairs nor a journal change can manufacture that evidence.

## Files to inspect

- `output/sat_flux_20261022/reserved_report.json`: source of all new primary results.
- `output/sat_flux_20261022/figures/`: five figures and explicit captions.
- `output/sat_flux_20261022/tables/`: method/experiment, per-plot, development, sensitivity and matched-coverage tables.
- `output/sat_flux_20261022/independent_audit.json`, `replication.json`, `service_verification.json`: checks and their limits.
- `output/sat_cotton_reserved/`: earlier failed cotton test retained for transparency.
- `scripts/reproduce_sat_flux.sh`: verify, reproduce, audit, test and regenerate figures without replacing the original reserved result.
