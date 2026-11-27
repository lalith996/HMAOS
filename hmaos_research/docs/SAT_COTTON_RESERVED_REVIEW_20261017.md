# Smart Agricultural Technology: cotton alert reserved-test review

**Date:** 17 October 2026. **Submission decision:** The crop-relevant endpoint and independent field-site replay improve the project, but the tested HMAOS advice component has **no demonstrated advantage over strong simple comparators**. It is not yet a defensible paper claiming superior advice, better farm outcomes, or SAT readiness. This is a completed negative test and must stay in the research record.

## What was done

The [frozen protocol](SAT_COTTON_RESERVED_PROTOCOL.md) defined a 40–120 cm cotton soil-water depletion alert using measured volumetric water content and archive field-capacity and wilting-point profiles. The threshold 0.65 is informed by [FAO-56's cotton depletion fraction](https://www.fao.org/4/X0490E/x0490e0e.htm); applying it to this partial soil profile remains an **unvalidated heuristic**. The [USDA-ARS Maricopa archive](https://doi.org/10.15482/USDA.ADC/33213621.v1) supplied plot, crop-season, soil-property and neutron-probe readings. Five F013B4 experiment-years were used for development. F033 2009 and F105 2002–2003 were held back for a one-time test. These are two fields at one research center under one regional climate, not two independent farming regions.

Six policies faced the same past observations and simulated 10-day receipt delay, with the same opportunity to request one delayed past reading every four decisions. The candidate integrated estimated post-request Bayes risk across development transition quantiles. The five baselines included persistence, a cost-sensitive no-request rule, request-if-abstaining, request-all, and a simple threshold-neighborhood request. All costs were declared study weights, not measured money or farm effects.

The [freeze manifest](../output/sat_cotton_reserved/freeze_manifest.json) records SHA-256 hashes of the protocol, parser, policy, runner, tests and ten development archive members before reserved numeric scoring. The [development review](../output/sat_cotton_reserved/development_review.json) includes leave-one-development-experiment-out results and every inspected request margin. The [reserved report](../output/sat_cotton_reserved/reserved_report.json), [15,438 individual method-decisions](../output/sat_cotton_reserved/reserved_decisions.jsonl), and [independent audit](../output/sat_cotton_reserved/independent_audit.json) are preserved. The audit found **zero chronology, common-target, request-opportunity or loss-accounting violations** across 2,573 unique plot-dates. All 94 project tests passed.

## Prespecified primary result

Lower stated loss per plot-date is better. The table names the strongest baseline **within each experiment**, as required by the protocol. The candidate had to beat that baseline by at least 0.02 in every reserved experiment-year; it did not do so in any.

| Reserved experiment | Plot-dates | Alert prevalence | Candidate loss | Best simple rule and loss | Candidate advantage | Candidate requests |
|---|---:|---:|---:|---|---:|---:|
| F033, 2009 | 344 | 51/344 (14.8%) | 0.3800 | Request all, 0.3638 | −0.0162 | 11 |
| F105, 2002 | 1,014 | 496/1,014 (48.9%) | 0.4039 | Cost rule, 0.4022 | −0.0018 | 45 |
| F105, 2003 | 1,215 | 503/1,215 (41.4%) | 0.4907 | Cost rule, 0.4792 | −0.0116 | 47 |

The [result figure](../output/sat_cotton_reserved/reserved_loss_by_experiment.png) shows all six methods. The candidate beats unqualified persistence in each season, but that is not sufficient because the stronger cost-sensitive and request policies use the **same** evidence and often perform better. F033 favors requesting every permitted delayed record, whereas both F105 years favor no request under the stated fee. The expected-value approximation did not generalize across those regimes. The loss weights are assumptions, so this result cannot be called an economic loss or water saving.

A post-score paired decomposition localizes the difference. In F105 2002, all of the candidate's 1.80 total excess loss over the no-request cost rule came from its 45 requested decisions; in F105 2003, its 47 requests added 14.04 total loss. On F033 2009, the request-all baseline made 57 requests the candidate skipped, and those decisions accounted for the candidate's 5.56 total excess loss. The methods were identical on the other paired decisions. This diagnoses request valuation as the weak component; it is **not** a prespecified subgroup success claim.

## Data and design limitations that matter for SAT

1. **No measured intervention benefit.** All policies are replayed against observed soil profiles; none issued an action that changed the original cotton crop. Yield, delivered irrigation, profit, and water productivity cannot be attributed to HMAOS.
2. **Partial soil profile.** F105 has no 30–40 cm measured layer. The common 40–120 cm window omits the upper 40 cm and does not follow time-varying roots. The FAO whole-root-zone depletion criterion is not validated for this derived target.
3. **Unverified decision-time availability.** The archive does not identify when its static plot-specific `SLFC1` and `SLWP` measurements became available to a decision maker. The replay assumes them known. The 10-day receipt delay, instant request and request price are simulated; no communications log validates them.
4. **Narrow external validity.** F033 and F105 are separate fields at the same Maricopa research center. Three experiment-years and many correlated plot-dates are not three independent regions or 2,573 farms. No precision interval over plot-dates would cure that design limit.
5. **Source exclusions.** F111 2007 lacks plot-level field-capacity and wilting profiles in the inspected schema. F033 2011 was excluded before scoring because its inspected soil-water dates were in 2009. For F105, four plots per year lacked usable planting or harvest dates; one access-tube profile per year was incomplete or invalid. The [parser counts](../output/sat_cotton_reserved/reserved_report.json) keep these exclusions visible.
6. **HMAOS scope.** This test evaluates a small advice and record-request component. It does not validate the 18-role hierarchy, retrieval, rotation planner or original digital twin. Recent SAT cotton work has examined [field-scale soil-water forecasting and interseason transfer](https://doi.org/10.1016/j.atech.2026.102178); HMAOS would need a clear decision benefit beyond forecasting or architecture description.

## Research decision

Keep this reserved test fixed. The next algorithmic work can use **all inspected Maricopa years only as development data** and investigate whether irrigation-event history, crop stage, weather available on the decision date, and more realistic record-value calibration explain the different F033/F105 behavior. Any revised method needs a **new, independently reserved source**, preferably a cotton site in a different climate with dated soil profiles, soil water retention properties and management records. Before that new test, freeze its parser, units/depths, target, timing, strong baselines, costs and failure criterion. If no external source supports the whole profile and timing, preserve the narrower proxy-alert claim.

Public data can support an offline decision-reliability study. They cannot establish that HMAOS irrigation increased measured crop yield or saved water without an intervention experiment. A transparent negative benchmark may still have research value, but SAT acceptance cannot be inferred from topical scope alone. [Elsevier's companion-journal description](https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699) identifies applied smart agricultural technology as relevant; it does not waive the need for a supported contribution.

## Reproduce and inspect

Install the project with the optional cotton and figure dependencies. The one-time reserved score is protected against being rerun into the same result directory. Verify the freeze and saved result with:

```bash
PYTHONPATH=src .venv/bin/python tools/run_cotton_reserved.py verify
PYTHONPATH=src .venv/bin/python tools/audit_cotton_reserved.py
PYTHONPATH=src .venv/bin/python -m unittest discover -s tests -q
```

On a fresh copy with no frozen result, the source acquisition commands in `tools/acquire_cotton_archive.py` fetch only the named public GeoJSON members. First acquire development members and freeze; then acquire reserved members and evaluate once. All raw member SHA-256 hashes are in the manifest or reserved report. The archive is CC0 according to its [Data.gov record](https://catalog.data.gov/dataset/the-maricopa-precision-cotton-irrigation-research-data-2002-2023); retain DOI attribution when redistributing derived material.
