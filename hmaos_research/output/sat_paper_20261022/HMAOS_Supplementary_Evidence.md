# Supplementary evidence for selective cotton soil water alerts

Companion to the anonymous benchmark manuscript • 22 October 2026

## S1 Analysis status and reproducibility

The primary protocol and results are in output/sat_flux_20261022. The additional diagnostics are in output/sat_paper_20261022 and carry status post_hoc_diagnostics_on_consumed_2023_targets. Neither the selected method nor the primary results were overwritten. The earlier failed cotton comparison remains in output/sat_cotton_reserved. Historical Belgian, Cook Farm, Texas and retrieval evaluations concern different targets and are not pooled into the cotton results.

The focused package includes a local freeze, source hashes, raw input files, fitted model, individual decisions, arithmetic audit, replication output and a service-equivalence check. The current project suite passes 107 tests, including four additional checks for diagnostic delay equivalence, probability-bin boundaries, confidence ties and current-target isolation. Tests verify implementation behaviour; the scientific comparison remains negative.

To reproduce the frozen stage, use scripts/reproduce_sat_flux.sh from the included project root. To reproduce the labelled additions in an existing project environment, run tools/run_sat_diagnostics.py followed by tools/plot_sat_diagnostics.py. Build manuscript content with tools/build_sat_paper.py. Document rendering is a separate authoring step and is not required to reproduce numerical results. The dependency lock information and Python version supplied with the focused evidence package should be retained. A replication of the consumed test is not a new reserved experiment.

## S2 Development and frozen secondary analyses

[[FIG:S1]]

The development folds use equal experiment weighting. Their mean selected-candidate loss is 0.31318; fixed flux is 0.31277. Selection was restricted to the four named candidate configurations, and does not establish dominance over all comparators. Prior exploratory request corrections and blend weights remain visible in development.json.

[[FIG:S2]]

The common probability-available subsets contain 351 IRATE and 276 TILL cases. Equal coverage means equal issued counts on these subsets; it does not mean the same records are issued by different methods. Query fees are absent from this classification diagnostic but included in primary loss. Neither these curves nor selecting a favourable point on them provides a prospective error bound.

[[FIG:S3]]

The nine combinations vary missed-alert cost over 2, 4 and 8 and abstention cost over 0.3, 0.6 and 1; false-alert cost remains 2. No coefficient is retuned. The primary conclusion uses the original declared costs and is not replaced by whichever secondary panel looks best.

## S3 Probability calibration diagnostics

For equal-width bin b, let n_b be its count, p_b its mean probability and y_b its positive-target frequency. The descriptive expected calibration error is sum_b (n_b/N_available) abs(p_b − y_b). Brier score is the mean squared difference between probability and binary target. Missing probabilities have no Brier value. Fixed-bin ECE is sensitive to bin occupancy and cannot certify a risk guarantee.

[[TABLE:S1]]

Individual bin boundaries, counts, mean probabilities and observed frequencies are in calibration_bins.csv. The smaller ECE of one method does not imply that all aspects of its prediction improve: the selected model has worse Brier scores than the cost rule. TILL has no positive examples, so its diagram cannot evaluate performance in the positive class.

## S4 Receipt-delay scenarios

Only the assumed delay changes. Coefficients, residuals, costs, threshold and correction-window settings remain fixed. No scenario is an independently collected communications experiment. The selected method loses to the cost rule in both experiments at every evaluated delay.

[[TABLE:S2]]

## S5 Retrospective risk envelopes

The diagnostic sorts available probabilities by the smaller expected false-alert or missed-alert cost, retains confidence ties as complete groups and identifies the largest accepted prefix satisfying each observed error limit. Because the final prefix uses target labels, it is an observed upper envelope. It cannot be installed as an online policy or cited as evidence of guaranteed future risk. Error here is the unweighted fraction of incorrect issued classifications; it differs from the primary utility-weighted loss.

[[TABLE:S3]]

## S6 Review disposition and unresolved claims

The correction/abstention confounding has been addressed by a full factorial post hoc comparison. Probability calibration and delay sensitivity now have explicit diagnostics. Positive-target abstention, probability denominators and same-centre replication limits are prominent in the manuscript. These changes improve completeness without changing the negative primary result.

Hierarchy benefit, useful retrieval-driven decisions, whole-root-zone or crop-stress validation, geographic physical transfer, measured acquisition latency and intervention benefits remain unestablished. They are excluded from the paper's claims. A fallback or acquisition contribution is not attributed to the selected no-request predictor. Earlier interval and transfer failures are not described as repaired by a different task.

## S7 Author and release requirements

The author team has stated that the authors are not yet fixed. The manuscript therefore remains anonymous. Author order, affiliations, corresponding author, contributions, funding, competing interests and approval of the final text remain pending. No no-funding or no-conflict statement has been invented. The authors must review any proposed disclosure of AI assistance and verify all scientific claims before submission.

Before submission, deposit the permitted code and evidence files in a publicly accessible versioned repository, choose an appropriate code licence, record its permanent identifier, and check current journal instructions. Source data retain their original CC0 provenance. The local package is a preparation artifact and has not been publicly deposited. This manuscript is a benchmark submission draft, not a certification of journal acceptance or operational superiority.
