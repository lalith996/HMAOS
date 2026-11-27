# Soil-water repair: locked evaluation plan

Written 2 October 2026, before downloading or reading numerical targets from the reserved experiments. This is a research protocol, not a manuscript or a registration with an external registry.

## Question and data boundary

Can a measured-state, evaporation-aware water balance predict later measured 0–105 cm maize soil-water deficit better than strong simple alternatives, using identical archived inputs and measurement arrival assumptions?

Development uses the already inspected Colorado LIRF 2011, 2012 and 2013 experiments. Their earlier failures remain recorded. Reserve **both 2009 and 2010** of USDA DOI [10.15482/USDA.ADC/1254006](https://doi.org/10.15482/USDA.ADC/1254006) before inspecting their numerical outcomes. Report both, without selecting the better year. Leave 2008 unconsumed. This is earlier-year transfer at one research farm, not prospective or independent-farm validation.

Pinned files: maize 2009 ID 44334617, MD5 14d06a0b56df9c0fab019d72d6a9ef94; weather 2009 ID 44334641, MD5 74a4e7d3ea767dfcaa8b091129f168b7; maize 2010 ID 44334623, MD5 34dec8da9d88e5a89c9c4552d3b43517; weather 2010 ID 44334647, MD5 af5de618c40f4930439b623570544eaa. Source field dictionary is the already inspected file 44334605. Measured deficit AD is the mean of four experimental replicates; it is not four independently available target records. Exclude source predicted deficit AC and AF, manually adjusted Kcb, modelled Ks, ET, rooting depth, and harvested yield from the predictor.

## Repairs and model comparisons

1. Correct the drainage accounting: calculate the day's ET and then drain only supply that exceeds the initial deficit plus ET. Retain a numerical water-conservation diagnostic.
2. Initialize at the first usable measured deficit, instead of an assumed 45 mm at planting. Assimilation is an explicit statistical state correction, not a physical rain input.
3. Primary model separates a simplified basal transpiration coefficient from a wet-surface evaporation store. Stress applies to transpiration. The coefficient stages remain a fixed calendar approximation (30, 40, 50, 50 days), not measured phenology. Initial/mid/final basal coefficients are 0.15/1.15/0.30. Surface total evaporable water is 12 mm; assumed residue reduces exposed area by a factor 0.75, and drip wetted fraction is min(1, 0.1 sqrt(gross irrigation)). These are explicit approximations informed by the source dictionary, not a full FAO dual-coefficient implementation or AquaCrop.
4. Baselines: last arrived measured deficit; uncalibrated corrected single-coefficient balance (TAW 200 mm, efficiency 1, scale 1); development-fitted corrected single-coefficient balance; and development-fitted simple nonnegative demand-minus-water balance. The original failed model is a development diagnostic only.
5. Grid for both calibrated physical models: TAW 150/200/250 mm; irrigation efficiency 0.6/0.8/1.0; demand scale 0.6/0.8/1.0/1.2; effective-rain fraction 0.8/1.0. These effective fitted parameters are not independent measurements of hydraulic properties. Select minimum mean of the three development-year MAEs, with deterministic parameter order for ties. Selection uses only the nominal measurement arrival condition. Fit the simple balance to consecutive measured development intervals, with two bounded coefficients (demand 0–2, gross-water 0–1) and equal total weight per development year.

## Timing and fair information

Primary evaluation is an **end-of-day conditional reconstruction**, given that day's recorded weather and original irrigation. It is not a morning forecast using unknown future weather. Assume measured deficit is dated at end of day; arrival is at the beginning of the next day plus a prespecified extra delay of 0 or 3 days. The archive does not provide historical measurement arrival timestamps. Score the current measured target before it can be assimilated. Delayed updates reconstruct from the latest arrived observation through the current day; no current/future deficit is read by the predictor. Track observation date and arrival date for each prediction.

Run nominal updates, extra three-day delay, and no updates after the initial measurement. All methods get the same observation release schedule. Persistence retains the same most recent released value. Begin scoring only after a released initial observation exists. Separate all three schedules; never select a winning cadence after testing. Report assimilation changes separately from physical fluxes. No irrigation policy or yield equation is optimized in this experiment.

Use grass ETo (weather Daily column R/index 17), never substitute tall-reference ETr. CropLog supplies planting date (unique Planting category date); score measured dates after that date. Source blanks in rain/irrigation remain a conditional no-logged-event assumption, explicitly counted. Do not turn this into a source-confirmed zero. Report the strict all-numeric-management sensitivity, even if it has no eligible intervals. Exclude invalid/nonfinite/negative measured deficits and nonfinite/negative weather or numeric water amounts; reject gaps in daily calendars. Above-cap observed states are clipped only for the physical model and counted, without removing their targets from other methods.

Pre-freeze source clarification after reading development 2011 only: its worksheets include an isolated unmeasured November note after harvest and many empty-string measured cells. Require a complete daily calendar **between first and last valid measured dates**, ignoring untargeted rows outside that span. Empty/whitespace measured cells are missing observations, not erroneous negative readings. This clarification precedes all reserved-year downloads or parsing and prevents irrelevant post-season notes from excluding the entire development experiment.

## Prespecified decision and uncertainty

Primary comparison: nominal updated primary model against **every** listed baseline on common scored targets. Require at least 10% lower MAE than each baseline separately in **each reserved year**, and a positive lower bound for the paired error-improvement interval for every comparison in each year. This is a research go/no-go criterion, not a journal's acceptance rule.

**Development-only amendment, before reserved file downloads:** the evaporation-aware candidate was worse than the fitted single-coefficient candidate in all three inspected development years. Select the physical family with the lowest equally weighted development-year nominal MAE (single or dual; ties prefer dual) before freezing. Compare the selected family against persistence, the default single balance, the fitted linear balance, and the other fitted physical family. Do not compare a method against itself. This changes the original dual-only primary hypothesis transparently before any reserved numerical outcomes are available; the separate evaporation-model results remain required and are not suppressed. It makes the main evaluation a test of development-selected water-state prediction rather than assuming that extra model detail must help.

Report MAE, RMSE, bias, number of targets, each treatment, calendar blocks and both years, plus delay and open-loop results. Compute descriptive 95% paired seven-day moving-calendar-block bootstrap intervals (2,000 draws, seed 20261002), resampling dates together across treatments. These are conditional within-experiment intervals, not independent-farm confidence intervals or correction for selecting parameters. Treatment averages are correlated and no cross-farm generalization is established. Retain every failure; do not retune after the reserved years are scored.

## Freeze and claims

Commit protocol and implementation, fit development, then freeze hashes of code, protocol, development inputs, parameters, and pinned unread test workbooks before evaluation. Evaluation must reject modified frozen inputs or code. Record split and source audit, individual daily predictions, and a reproducible report. Any source-schema problem requires an explicit documented amendment, not silent outcome-driven changes.

Even success would validate conditional water-state prediction only. It would not validate crop harvest, HMAOS-selected interventions, India transfer, farm profits, 18-role necessity, GenAI effects, novel water-balance equations, or Q1 acceptance. The prior 2011 water failure and Texas transfer failure stay visible.
