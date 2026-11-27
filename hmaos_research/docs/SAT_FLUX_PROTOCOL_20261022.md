# SAT later-experiment cotton alert protocol

Status: prospective local freeze for the two named 2023 soil-water tests; development choices were made using inspected data. This is not an externally registered preregistration. Date: 22 October 2026.

## Question and contribution boundary

Can a small weather-and-irrigation model improve selective cotton subprofile alerts over strong simple rules when soil observations arrive late? This is a public-data retrospective benchmark of a component available to HMAOS. It does not test an 18-agent advantage, generative retrieval, causal irrigation effects, crop stress diagnosis, harvest or profit. Practical novelty and journal acceptance require editorial assessment; a positive result is not guaranteed.

## Data and exposure ledger

USDA-ARS Maricopa archive, DOI 10.15482/USDA.ADC/33213621.v1, CC0. The eight inspected experiments 2002/2003 F105, 2009 F033, and 2014/2016/2019/2021/2022 F013B4 are development data. Earlier reserved negative results stay unchanged in output/sat_cotton_reserved/. The 2023 F013B4 IRATE and TILL soil-water outcomes have not been acquired or inspected at this freeze. Weather covering 2023 is already present in the common weather archive. These two new experiments share a research centre, field identifier and calendar year; they are not independent regions or independent weather-years. No replacement test is allowed if parsing or coverage fails.

Both 2023 experiments are evaluated once after hashing the protocol, code, tests, eight development sources, weather, development report and fitted model. A marker is written before target parsing, and a failed test must be logged rather than silently retried. The local time and hashes establish the order of this workflow; they are not an independent registration service.

## Target, information and timing

Reuse the frozen parser for complete 40–120 cm profiles. Depletion is (FC minus measured VWC)/(FC minus WP), with overlap-weighted soil layers and tube averages within plot-date. Exclude missing season dates, inconsistent years and incomplete/invalid profiles; publish counts. Crop dates are inclusive. Threshold 0.65 is an exploratory extrapolation of FAO-56 cotton depletion to this subprofile, not a validated whole-root-zone threshold. Do not translate alerts into irrigation doses.

At each archived measurement date, hide that day's measured target. The routine channel supplies past observations only after ten calendar days. A request may reveal the most recent strictly past pending observation at one in four plot decisions. Request opportunity is by measurement index, not calendar time. The hypothetical reporting delay and instant request are simulation assumptions, not observed communications data. All methods have the same permission to access dated plot irrigation, weather, soil properties and delayed observations, although some simpler rules do not use every variable.

The flux model accumulates daily original AZMET reference ET, rainfall and plot irrigation strictly between the earlier measurement date and the decision date. Exclude both boundary days because intraday ordering is unknown. Sum multiple recorded irrigations on the same day. Missing irrigation lists mean unavailable forcing, not zero irrigation. Within a documented nonmissing list, dates absent from the list are assumed zero irrigation; archive completeness and real-time entry timestamps are unverified. Missing/negative/nonfinite weather makes the forecast unavailable. All forcing used is from days before the decision. Static FC/WP are assumed available initially; their measurement/receipt timing is unverified. Thus the replay assumes ideal access to prior-day weather and management records; it is not an operational deployment audit.

## Models and development selection

Fit the two-parameter change model delta depletion = a*(sum reference ET/TAW) + b*(sum rain+irrigation/TAW), with TAW=800*(FC-WP) mm. Use ridge 0.001 through the origin, then clip a to [0,2] and b to [-1,0]. This is a clipped regression heuristic, not a solution to constrained least squares or a validated physical water balance. These are effective subprofile coefficients, not crop ET or infiltration fractions. Fit on adjacent development observations; normalize residuals by square-root elapsed days. Use the empirical residual exceedance distribution to estimate an alert probability. Empirical probabilities have no guaranteed calibration under site/year shift.

Compare four configurations: uncorrected flux, or an additive delayed-feedback correction with (shrinkage count, window days) of (10,45), (20,60), or (40,90). Online correction uses only forecast errors whose target date is at least ten days before the current decision. It pools earlier plots within the current experiment; it does not share targets across reserved experiments. Such feedback access is available equally to simpler policies, and no current target or unreceived target is used. No new coefficients are fitted on reserved outcomes.

Select the configuration with the lowest equal-experiment mean loss in leave-one-experiment-out development; lexicographic tie-break. All eight folds are development resampling: some training years follow the fold's year. This is not forward-time validation. Retain earlier exploratory request corrections and blend weights 0.25/0.5/0.75 in the development report; do not present these choices as planned before inspected outcomes.

## Comparators and primary endpoint

Comparators: persistence; cost-sensitive no-request; request-if-abstaining; request-all; near-threshold request; the earlier value-of-record policy; a simple fixed flux-coefficient rule (a=0.3,b=-0.3) with development residuals; the fitted flux model without selective abstention whenever a probability is available; a pooled development alert-frequency rule; and always abstain. The fixed coefficients are development-informed, not independently prescribed physics. All use the same crop/date/target and access permissions. Publish all predictions including abstentions.

Primary loss per plot-date: false alert 2, missed alert 4, abstention 0.6, request 0.12; correct advice 0. These are declared utility weights, not measured financial costs. Choose among alert, no alert and abstain by minimum expected loss. The fitted flux model without abstention uses the same false/missed costs. Missing-input abstention remains permitted for every method.

Success requires the selected candidate's loss to be at least 0.02 below the best comparator separately in each named 2023 experiment. No significance claim is based on the number of grid cells or plot-dates. Two same-site/same-year experiments cannot establish population-wide generalization; report descriptive paired effects, not spurious farm-level confidence intervals.

## Secondary results fixed before unblinding

Report every method's coverage, false alerts, missed alerts, positive targets receiving abstention, request counts, probability availability and Brier score on available cases. Brier denominators differ if inputs are unavailable; publish denominators. Rank-based error-at-matched-coverage curves use the common probability-available cases for cost, request-all, fixed flux and the selected candidate. Ranking uses probability alone. The curves use the full evaluation batch and are retrospective diagnostics, not deployable online coverage guarantees. Query fees are excluded from their classification-error curves and retained in the primary loss.

Run the nine stated no-request cost combinations: missed alert in {2,4,8}, abstention in {0.3,0.6,1}, false alert 2. Reissue advice using the frozen probabilities for cost, fixed flux and the selected model; never refit coefficients or select a new method from these results. Record sensitivity rather than choosing a favorable cost.

## Checks, failures and independent sources

Test current-target and future-target invariance, exact ten-day feedback availability, same-day order invariance, duplicate irrigation summation, missing logs, nonfinite forcing and exclusion of boundary-day forcing. After scoring, independently recalculate all counts/losses and check source/freeze hashes and chronology. Preserve all failed experiments and unavailable forecasts. Generate figures and tables directly from the result JSON.

A metadata screen of Bushland 2000 East cotton calendar (USDA file 44540243, DOI 10.15482/USDA.ADC/1529368) found dated irrigation descriptions without corresponding event amounts. That calendar alone cannot supply this model's quantitative irrigation input. No Bushland cotton numeric soil targets were opened in this stage. Obtaining complete compatible water inputs remains a separate external-transfer task; missing quantities must not be fabricated. The Georgia archive previously screened supplies shallow observations, which cannot validate this deep subprofile target.

## Reproduction

Use tools/run_sat_flux.py develop, then freeze; tools/acquire_sat_flux.py reserved; tools/run_sat_flux.py reserved. The freeze and once-only score refuse overwrite. Verification and audit do not retune the model. A fresh replication must identify itself as replication after publication, not as a new untouched test.
