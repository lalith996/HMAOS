# Bushland independent-site water-state transfer protocol

Protocol fixed on 2026-09-30 after inspecting source metadata, sheet names, headers and the first five workbook rows, before computing scores. This is a retrospective component test, not a HMAOS intervention or a crop-response test.

## Sources and eligibility

- USDA-ARS Bushland, Texas sunflower soil-water workbooks for 2009 and 2011 (DOI `10.15482/USDA.ADC/1526332`): use the northeast and southeast lysimeter **top 1.5 m storage** columns in the `Profile WC` sheet. These are neutron-probe observations, separate from the weighing-lysimeter water-balance measurements.
- Matching USDA-ARS daily lysimeter water-balance workbooks (Ag Data Commons article `24856260`): use only daily NE/SE precipitation, irrigation and measured ET. ET is an optimistic diagnostic input, not available as a prospective weather forecast. Do not use counterweight adjustment or target-derived storage from this workbook.
- NASA POWER daily temperature at 35.186714 N, -102.094189 E/W (west longitude is negative), 2009 and 2011: calculate uncalibrated Hargreaves reference ET using FAO-56 equation 52 and fixed crop coefficient 1.0. This is the primary operational-approximation input; no coefficient is fitted to Bushland outcomes. Rain and irrigation still come from recorded lysimeter data, so the exercise remains retrospective.

Include a lysimeter-year only when it has at least two finite top-1.5 m observations with nonnegative days after planting, after 1 June and before 1 November, and complete nonnegative daily water inputs between first and last eligible measurements. Daily gaps or invalid values exclude the complete lysimeter-year with a recorded reason. Do not impute missing inputs or interpolate targets. Use source field capacity of 495 mm as the common storage reference; deficit is `max(0, 495 - observed_storage)`. Do not use the source's PWP/MAD values to select model parameters.

## Predictions and reporting

Initialize each lysimeter-year from its first eligible measured deficit. Advance the unchanged HMAOS water-state equation daily using reference ET (or measured ET in the optimistic diagnostic) and recorded precipitation plus irrigation, all multiplied by fixed factors 1.0. Clip at zero as the existing twin does. Score at later observed dates **before** updating from that date. Compare with persistence (last observed deficit) with identical update schedule. Run both `every_measurement` and `never` schedules. Report target counts, MAE, RMSE, bias, per-year/site values, exclusions, and every prediction. The primary comparison is NASA/Hargreaves `every_measurement` versus same-update persistence. The `never` schedule diagnoses drift. The measured-ET run is a diagnostic upper-information condition, not the primary claim.

No tuning, method selection or exclusion may depend on Bushland score. Site-level statistical generalization is unavailable because both lysimeters are on one farm over two seasons. An error advantage does not demonstrate superior irrigation decisions, water savings, yield, or farm income.
