# Response to review and changes to the HMAOS project

22 October 2026 • Working response for author review

## Overall response

The revised paper evaluates a bounded cotton alert benchmark. It no longer presents HMAOS as a superior operational agricultural system. The development-selected candidate failed both frozen comparisons; that finding is central to the abstract, results and conclusion. The new paper separates a reproducible retrospective contribution from unvalidated management claims.

## 1 Architectural benefit and simple baselines

The evaluated service is described as a modular alert component. No benefit is attributed to the 18-role hierarchy. Ten comparators remain in the main results, including persistence, the cost rule and request-if-abstaining. The candidate loses to a strong simple comparator in both reserved experiments. The hierarchy advantage remains unproved and is excluded from the contribution.

## 2 Availability versus decision quality

The manuscript reports all-date coverage, errors among issued advice, missing probabilities, queries and positive targets receiving abstention. In IRATE, the candidate withholds 22 of 75 positive targets despite having no false negatives among issued decisions. The primary comparison includes abstention and request costs. The matched-coverage panels are explicitly retrospective.

## 3 Confounded component comparison

A new post hoc factorial analysis crosses correction off/on with selective abstention off/on. It uses the same fitted model and the consumed 2023 data. With selection enabled, correction worsens IRATE loss and slightly improves TILL loss. Abstention improves the declared loss of both predictors, while reducing coverage. This resolves the reporting gap without changing the original primary endpoint.

## 4 Calibration and uncertainty

New reliability diagrams, ten-bin calibration tables, Brier scores and probability denominators are supplied. No calibration guarantee is asserted. Brier scores favour the simple cost rule in both experiments. TILL has no positive targets and cannot establish positive-event detection. The previous interval-coverage failure belongs to a different study and has not been relabelled as repaired.

## 5 Delay robustness and acquisition assumptions

The revised model is replayed at assumed delays of 1, 3, 7, 10 and 14 days with fixed parameters. The selected candidate loses to the cost rule in every scenario in both experiments. Actual receipt timestamps, query latency and record acquisition cost are unavailable. They remain explicit assumptions rather than measured service properties. The selected predictor does not request records, so no combined acquisition advantage is claimed.

## 6 Measurement support and physical transfer

The paper specifies complete measured 40–120 cm subprofiles, overlap-weighted soil properties and the partial-profile depletion label. The 0.65 threshold is an unvalidated extrapolation from a root-zone framework. The model is described as a clipped regression heuristic. Geographic physical transfer, whole-root-zone accuracy and soil-property uncertainty remain unresolved; they are excluded from the claims.

## 7 Retrieval and intervention benefits

Retrieval is not part of the evaluated cotton component, and no generative-AI effect is claimed. The source experiments' management actions were not chosen by HMAOS. No measured yield, water saving, water-productivity or profit benefit is asserted. The manuscript reports retrospective proxy-alert performance only.

## 8 Test exposure and statistical independence

The eight inspected experiments are development data. The original local freeze and negative results on the two 2023 experiments remain intact. Those outcomes are now consumed for future revisions. The additional diagnostics are labelled post hoc throughout. The paper does not treat plot-dates, tubes or two experiments at one centre in one year as independent farms or climates.

## 9 Reproducibility and references

The package includes model code, diagnostic code, individual primary outputs, numerical tables, eight figures across the main paper and supplement, source checksums and reproduction instructions. The full project suite passes 107 tests. Common ten-day diagnostic metrics match the frozen primary results. Every citation-bearing prose paragraph is mapped to the supported scope of its source in citation_claim_audit.json. The paper does not claim an exhaustive literature review or head-to-head superiority over unrelated systems.

## 10 Remaining author and publication decisions

The author list is not yet fixed, so the manuscript is anonymous. Author declarations, a code licence, a permanent public deposit and final journal-format checks remain pending. These require author decisions and cannot be honestly filled by the assistant. The work is a complete benchmark draft for author review; its scientific novelty and suitability remain subject to editorial and peer assessment. It is not certified submission-ready as a superior operational advisory system.
