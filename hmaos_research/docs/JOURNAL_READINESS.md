# Publication readiness assessment

## Current update: 1 October 2026

The completed evidence replay, fair gated comparator, calibrated crop-response holdout and irrigation/retrieval factorial are reviewed in [OCTOBER_RESEARCH_REVIEW.md](OCTOBER_RESEARCH_REVIEW.md). They replace the earlier next-step status below: 7,360 natural decisions, 19.7% coverage, exact equivalence with the equally gated rule, failed crop-yield baseline comparison, and no retrieval advantage. The crop model is unvalidated for intervention planning. The main manuscript now addresses evidence sufficiency; a controlled farm/greenhouse intervention and independent agronomic labels remain unavailable. Earlier component findings below remain historical evidence, including negative transfer results.

**Current stage:** reproducible research prototype with public measured baselines. It is suitable for method development and prospective-study preparation. It does not yet justify a claim that HMAOS improves real-world farm outcomes or a prediction that *Computers and Electronics in Agriculture* will accept the paper.

## What can be reported now

- A traceable 18-role, six-layer design with executable irrigation coordination, a resource audit, and an explicit list of roles blocked by missing operational inputs.
- Public measured soil, management, fertilization and crop data with auditable source digests, documented units, missingness and a cross-file year discrepancy.
- Historical per-crop harvest prediction and same-depth soil prediction with time-separated tests, including negative findings.
- A counterfactual water-balance stress scenario using recorded daily NASA rainfall plus clearly stated assumed water parameters.
- An engineering constraint check on 31 days of dated gridded weather estimates near Pune, with explicit assumed soil state and ET. It does not measure agronomic effect.
- A retrospective USDA maize water-state replay showing that open-loop season estimates drift and measured-state updates improve within-site tracking. The update-cadence comparison is exploratory and uses source-derived canopy information.
- A fixed-rule sunflower transfer check over nine seasons at the same research farm. Open-loop prediction fails, and the updated-mode advantage over persistence is uncertain across years. This negative result limits any generalization claim.
- A fixed-rule Texas sunflower transfer check at a different research farm over two seasons and two lysimeters. The primary gridded-temperature approximation is worse than equal-information persistence, and observed-ET diagnostics are near parity. This rejects an unfitted transferable operational predictor.
- A 620-case controlled software comparison driven by observed Pune weather and synthetic evidence fixtures. The gate abstains on invalid fixtures and enforces budgets; valid-case action vectors exactly match a simple capped rule.

## Required before an efficacy-focused journal submission

1. **Actual intervention evidence:** run the registered field protocol or obtain a dataset containing real dated management decisions and outcomes. The SOERE data have no HMAOS intervention history.
2. **Calibrated dynamics:** measure plot water capacity, evapotranspiration, soil bulk density and response to locally permitted organic inputs. Until then, do not claim validated nutrient flux or harvest response from the twin.
3. **Fair comparisons:** hold crop, plot area, season, water/input budgets and sensor coverage constant. Include real standard-practice, fixed schedule and ablation baselines. Never use an unplanted zero-yield comparator to establish benefit.
4. **Independent policy validation:** the Texas transfer is a component check at another farm, but no site has received HMAOS-selected actions. A real comparison needs a later season and another farm or region, with plot-level clustered uncertainty and a declared primary endpoint. Report all missing and negative results.
5. **Operational modules:** collect real inventory, storage temperature, orders, routes and certification evidence before testing supply/market agents. A named agent with no valid input is disabled, not counted as a successful intervention.
6. **Claim reconciliation:** rewrite the supplied PDF around verified code, data and results. Remove numerical claims that cannot be reproduced from the original lost code/database. Update all tables, figures, units and data/code availability statements.

## Immediate next decision

With no current farm or agronomist access, position the current draft as a **methods and reproducibility study** with limited claims. The different-site Texas test is complete and negative for the unfitted operational approximation. The remaining laptop-only advance is a public dataset with independently measured soil water, real time-stamped decision inputs, actual actions and outcomes sufficient for a defensible offline policy evaluation; the present sources do not contain HMAOS decisions. Local crop-demand and water-state calibration should be validated against a simple persistence baseline before using twin projections for field advice. A public code release, complete author declarations and journal formatting remain publication-package tasks. None can replace a field deployment or establish a farm-outcome benefit by itself.
