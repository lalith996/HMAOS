# Research review after the October experiment

The laptop-feasible development and analysis are implemented. An actual controlled intervention is not conducted. The complete numerical record is `VERIFIED_RESULTS.json`; the manuscript is generated from that file. Results below use the executed protocol, not target gains.

## Step 1: question and architecture

The primary question is whether dated evidence supports an irrigation decision or requires abstention under a declared contract. The six-layer, 18-role structure is retained as context. The new executable archive pathway checks source metadata before gating and allocation. Rotation, nutrient response and market optimization remain unavailable; their old effects are excluded.

Review decision: use an evidence-sufficiency case study. Agent count is not evidence of novelty or superiority. The contract concerns software inputs and needs independent agronomic justification before field-advisory use.

## Step 2: harder observation replay

The committed protocol used natural measurement gaps in Colorado maize 2013, Colorado sunflower 2014–2016 and Texas sunflower 2009/2011. It produced 7,360 date-level cases in 52 treatment-year/lysimeter-year series from two sites. Observation dates precede decisions; original arrival logs are absent, so next-morning arrivals and added delays are explicit assumptions. Research sampling gaps are not classified as sensor failures.

Result: 1,453 packets satisfied the one-day input contract; 5,907 did not. Advice coverage was 19.7%, with a within-archive series-block interval of 19.0–20.3%. Both additional delay scenarios reduced coverage to zero. The six separate prespecified faults produced 8,718 fault packets, all rejected.

Review decision: low coverage is a substantive limitation, not something to hide. Oracle labels were separately implemented but remain the same declared input contract, not independent crop-safety truth. Controlled faults remain a separate synthetic scenario layer.

## Step 3: fair comparison

All methods receive the same observations and water cap. HMAOS and the identical rule with the identical gate have exactly the same primary actions and abstentions, zero cap violations and zero contract-defined unwarranted abstentions. Ungated rules and fixed schedules issue decisions without the required adaptive evidence. This classification does not prove a fixed schedule is unsafe or inherently needs daily soil measurements.

Review decision: reject a hierarchical allocation advantage. Frame the result as a reproducible protocol and case study; do not assign the gate's benefit to the agent architecture.

## Step 4: crop response and holdout

Implemented a one-layer FAO-56-inspired water-stress model plus fitted seasonal ET-to-grain response. This is not AquaCrop or a mechanistic crop-growth model. Twenty-seven water parameter combinations were compared using 2012 measured-deficit errors only. Grain response used 48 complete 2012 harvests, and evaluation used 46 complete 2013 measured harvests. Missing D31 and C46 harvests remain excluded and logged.

Result: primary yield MAE 2,300.8 kg/ha, versus 1,788.9 kg/ha for the training-mean baseline. Baseline-minus-model improvement interval −1,136.3 to 270.0 kg/ha. Water MAE 11.98 mm versus assumed initial-state persistence 19.75 mm on 438 targets. Water performance does not validate yield response. There is no independent-site crop-response validation. The earlier Texas operational water-transfer failure remains visible: 26.64 versus 17.03 mm MAE.

Review decision: the model does not pass the crop-prediction comparison. Its intervention-validation flag stays false. Do not retune against the failed holdout until it appears positive. A revised model must treat inspected 2013 data as development data and use a new held-out dataset.

## Step 5: planner and retrieval

Implemented a constrained three-day irrigation search using previous-seven-day weather estimates only. All policies share maize, planting date, starting state, information, 8 mm/day limit and seasonal allowances. At the primary 350 mm allowance, it changes actions on 80/174 days. Simulated grain is 11,188.9 versus 11,199.3 kg/ha for the capped rule; the planner uses 348 versus 350 mm. Discrete action choices can leave unused water. The model is unvalidated, so these are mechanics, not crop effects.

Independent retrieval-on/off tests give identical inputs from retrieved or static source knowledge and identical decisions. Shuffled crop/source metadata are rejected before acting. The factorial is irrigation planning × deterministic metadata lookup, not rotation × GenAI. Existing bibliographic retrieval remains context that the allocation rule does not read.

Review decision: no planner-benefit or GenAI-benefit claim. Preserve the complete 250/350/450 mm sensitivity results, including unfavorable directions. Equal caps are equal permissions, not guaranteed equal delivered water.

## Step 6: manuscript, reproducibility and future intervention

The new methods manuscript includes matched comparators, arrival assumptions, natural/fault distinctions, coverage loss, exact equivalence, held-out crop-model failure and unvalidated simulation tables. An archived copy preserves the previous component draft. Numerical text, tables and scientific figures derive from the central snapshot, with digests checked before Word export. A separate site/year supplement retains earlier negative findings.

Prepared `INTERVENTION_HANDOFF.md` and empty daily-action, harvest and cost CSV headers. The existing field protocol and assignment/ledger tools can support a university greenhouse or partner-site experiment once actual physical access exists. No measurements or completed intervention have been fabricated.

## What remains for stronger claims or submission

1. Independently justify freshness and abstention against expert judgments or measured crop-risk targets. The present input-contract oracle cannot provide that truth.
2. For crop-model claims, acquire independent measured crop-response data; frozen model revisions must beat suitable baselines on untouched site/year targets. Public soil/weather/market input records alone do not supply HMAOS outcomes.
3. For a measured farm-effect claim, conduct an actual controlled intervention, meter delivered water, collect complete harvests and costs, and analyze physical randomized units.
4. Expand and verify the full-text related-work comparison. Novelty over prior decision and abstention methods is not established merely by this implementation.
5. Before submission, confirm author declarations and contributions, select a journal appropriate to the narrower evidence, and deposit a versioned public software/data-availability package. No acceptance probability is established.

Protocol-freeze revision: `4316f2e`, recorded before new experiment scoring. This is an internal protocol after earlier component inspection, not externally preregistered research.

## Verification completed

The cached-input reproduction script completed successfully without API calls, regenerated all three new experiments and the manuscript evidence snapshot, and passed 27 tests. These include dated-observation rejection, matched-gate behavior, water conservation, remaining-budget compliance, exclusion of future weather from forecasts, and an adversarial holdout check: changing 2013 yield/water targets cannot change fitted 2012 parameters or grain response. The manuscript checker verified 33 generated result fields and 74 source/code/figure digests. Word content was checked against the generated abstract, every table and both figures; all ten rendered pages were visually reviewed. These are software/reproduction checks, not agronomic validation.
