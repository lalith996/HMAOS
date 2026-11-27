# Selective cotton soil water alerts under delayed observations

Anonymous research manuscript • Prepared for consideration by Smart Agricultural Technology

## Abstract

Agricultural advice can appear reliable when uncertainty is handled by withholding difficult decisions. This study evaluates that trade-off through a reproducible retrospective benchmark of cotton soil-water alerts. Complete measured 40–120 cm subprofiles from the USDA-ARS Maricopa archive define a depletion-threshold proxy. Eight previously inspected experiments provide development data. A locally frozen weather-and-irrigation change model with delayed bias correction is compared with ten alternatives in two reserved 2023 experiments, comprising 683 plot-dates. The replay assumes a ten-day observation delay and explicitly priced abstention and historical-record requests. The selected model fails the prespecified improvement criterion in both experiments. In IRATE, its loss is 0.20052 at 74.41% coverage, versus 0.17452 at 74.15% for requesting a delayed record when advice would otherwise be withheld. In TILL, which contains no positive proxy targets, its loss is 0.20267 versus 0.04800 for persistence. Post hoc factorial comparisons show that abstention reduces the declared loss of each predictor, whereas bias correction has inconsistent effects. Delay and calibration diagnostics do not establish superiority. The contribution is an auditable evaluation workflow linking measurement support, information timing, advice availability and failure reporting. The results concern a partial-profile alert proxy under simulated receipt conditions; they do not establish irrigation effectiveness, field water savings or crop benefits.

Keywords: selective prediction; soil water; cotton; delayed observations; reproducible benchmark; decision support

## 1 Introduction

Agricultural decision systems increasingly combine observations, predictive models and software services. Recent work describes a greenhouse service architecture joining telemetry with retrieval-grounded language-model agents [1]. Other work connects crop models, interoperable digital twins and reinforcement learning [2]. Cotton soil-moisture forecasting has also been investigated using a minimal-input recurrent model [3]. These studies motivate careful evaluation of the link between prediction and issued advice. Their existence does not establish that a larger architecture will make better decisions in a different crop, measurement profile or information regime.

A useful prediction may still be unsuitable for advice if its inputs arrive late. Conversely, a system can obtain a low error rate by issuing very little advice. Selective prediction treats refusal to predict as an explicit choice and studies the relationship between risk and coverage [4]. For agricultural applications, that relationship must be accompanied by the number of withheld positive cases and the cost assumptions that make abstention preferable. Probabilistic confidence also needs checking: calibration concerns agreement between probabilities and observed frequencies [5], while proper scoring rules evaluate probabilistic predictions [6]. A single low error rate or Brier score does not settle all these questions.

We ask whether a small model using dated weather and irrigation improves selective subprofile alerts over strong simple policies when soil measurements are delayed. HMAOS supplies the project context, but the evaluated object is a bounded alert component. We do not attribute its performance to the earlier 18-role architecture or to retrieval. The benchmark records the evidence available at each decision, preserves a local development/test boundary, reports abstentions in the main denominator, and separates primary evaluation from later diagnostic analyses.

The contribution is an executable evaluation design and a documented negative comparison. In particular, the study shows how a method can improve on its own forced-prediction version while remaining inferior to a simpler policy. It also exposes the limits of a test regime with no positive events. We do not claim that selective prediction, clipped regression or empirical residual probabilities are new methods. The value of the work rests on the transparency and reuse of the agricultural evaluation, rather than a claim of algorithmic priority.

## 2 Materials and methods

### 2.1 Archive and exposure history

The source is version 1 of the Maricopa Precision Cotton Irrigation Research Data, 2002–2023, released through the USDA Agricultural Data Commons under CC0 [7]. Plot files supply crop-season dates, soil properties and dated irrigation records; soil-water files supply measurements; the associated AZMET file supplies rainfall and reference evapotranspiration. Source files, checksums, parser decisions and individual method outputs accompany the local reproducibility package.

Eight experiments had already been examined during project development. They are all treated as development evidence, including the earlier F105 and F033 experiments whose previous reserved comparison had failed. Leave-one-experiment-out resampling of these data supports model selection; because some training years follow a held-out development year, this resampling is not forward-time validation. The two 2023 experiments were acquired and scored after the local freeze. Both share a research centre, field identifier and calendar year. They therefore do not constitute independent geographic or climate replication. Table 1 gives their analysis units.

[[TABLE:1]]

### 2.2 Measurement support and proxy label

Only complete valid 40–120 cm measurement profiles within the documented planting-to-harvest interval are retained. Soil field-capacity and wilting-point values are averaged by their depth overlap with that interval. Valid tube observations are averaged within plot and date. Missing profile layers are not filled by fabricated measurements. The reserved parser retains 383 IRATE and 300 TILL plot-dates; it excludes 16 IRATE records outside the crop season. The retained experiments contain 16 and 12 plots, respectively. IRATE has one tube per plot; TILL contributes 36 tubes in total. Tube and repeated-date counts do not imply independent farms.

Let F and W denote the supported field-capacity and wilting-point averages, and theta the measured volumetric water content. The dimensionless depletion proxy is D = (F − theta)/(F − W). Its binary target is y = 1 when D is at least 0.65, and y = 0 otherwise. FAO-56 provides a cotton depletion fraction within a root-zone irrigation framework [8]. Applying that fraction to the available 40–120 cm interval is an explicit heuristic in this benchmark. The interval omits upper soil and may omit deeper active roots; the label is not a validated crop-stress diagnosis. Soil-property uncertainty is not propagated. No alert is converted into an irrigation dose.

### 2.3 Information timing and record requests

Each archived measurement date defines a decision case. Its current measured target is hidden until after the decision is logged. Routine access reveals an earlier soil record only after ten calendar days. An eligible request can reveal the latest strictly earlier pending record, never the current measurement. Request opportunities occur when the zero-based within-plot measurement index is divisible by four. All policies have the same access permissions; a policy may choose not to use a permitted variable or request.

These are simulated information conditions. The archive does not establish actual observation receipt times, request availability, retrieval latency or record acquisition cost. Requests are assumed to complete within the decision step. Static soil properties are assumed known initially. Prior-day weather and irrigation records are assumed accessible even though their original entry times are unavailable. Consequently, the experiment is a retrospective information replay, not a demonstration of a live advisory service.

### 2.4 Weather-and-irrigation change model

For an earlier soil observation at date s and a decision at date t, daily forcing is accumulated strictly between s and t. Both boundary days are excluded because intraday measurement and irrigation ordering is unknown. Duplicate irrigation events on the same day are summed. A missing irrigation list makes forcing unavailable; within a nonmissing list, an absent date is assumed to have zero irrigation. Negative, nonfinite or missing weather values also make forcing unavailable. The archive cannot independently confirm the completeness of every nonmissing irrigation list.

The model predicts a change in depletion as delta D = a E + b V, where E is accumulated reference evapotranspiration divided by TAW, V is accumulated rainfall plus irrigation divided by TAW, and TAW = 800(F − W) mm for the 800 mm profile interval. Adjacent development observations provide training transitions. A ridge penalty of 0.001 is applied to regression through the origin; the resulting coefficients are then clipped to 0 ≤ a ≤ 2 and −1 ≤ b ≤ 0. This procedure is a clipped regression heuristic, not a constrained least-squares solution or a validated physical water balance. The coefficients describe effective subprofile change and are not measured crop evapotranspiration or infiltration fractions.

For each training transition, the prediction residual is divided by the square root of its elapsed days. Given a current prediction m, elapsed age h and sorted residuals r_j, the alert probability is p = (1 + sum_j I[r_j ≥ (0.65 − m)/sqrt(h)])/(M + 2), where M is the number of residuals. The smoothing prevents probabilities of exactly zero or one. The age scaling and residual transfer are modelling assumptions; neither guarantees calibration in another experiment.

### 2.5 Delayed correction and policy selection

The online variant adds the sum of available historical forecast errors divided by n + 10, where n is their count. Only errors whose target date is at least ten days earlier are available. A 45-day window discards older target dates. Correction pools prior plots within the current experiment and does not transfer target feedback between the two reserved experiments. The feedback is based on the uncorrected forecast error. It changes an additive bias, without refitting the forcing coefficients on reserved outcomes.

Four candidate configurations were compared in development: uncorrected flux and three correction settings with shrinkage/window pairs (10,45), (20,60) and (40,90). The lowest equal-experiment mean loss selected (10,45), with lexicographic tie-breaking. The development report also retains earlier request and blend explorations; those analyses were not prospectively specified before the data were inspected. The selected candidate is not described as the best of every baseline. Its development mean loss, 0.31318, is slightly higher than the fixed-flux comparator's 0.31277.

[[FIG:1]]

[[ALG:1]]

### 2.6 Actions costs and comparators

Advice has three states: alert, no alert, or abstain. Expected losses are 2(1 − p), 4p and 0.6, respectively; the minimum determines advice, with issued advice preferred to abstention in a tie. A record request adds 0.12. These dimensionless values encode a declared preference, not measured currency, crop loss or farmer behaviour. For a forced decision with an available probability, the corresponding alert boundary is p ≥ 1/3. Missing inputs can still cause abstention in a forced arm.

The ten comparators are persistence of the last available depletion class; a cost-sensitive rule using empirical soil-change residuals; requests when that rule abstains; requests at every eligible opportunity; requests when the last depletion is within 0.1 of the threshold; an expected value-of-record rule; fixed flux coefficients (0.3, −0.3); fitted uncorrected flux without selective abstention; the pooled development event frequency; and unconditional abstention. The fixed coefficients are development-informed. Value of record averages expected post-request risk over 21 empirical residual quantiles and requests when estimated net value exceeds 0.05. These comparator definitions are preserved in code. The selected online-flux policy itself makes no requests; it is not a combined acquisition and prediction method.

### 2.7 Primary evaluation and statistical units

Before acquisition of the reserved soil outcomes, a local manifest recorded hashes of the protocol, code, development files and fitted model. This is a locally documented freeze, not an externally registered preregistration. The prespecified primary success condition requires the candidate's mean loss to be at least 0.02 below the lowest comparator loss separately in both named experiments. A failed or unscoreable experiment cannot be replaced with a more favourable test.

Mean loss equals (2 FP + 4 FN + 0.6 A + 0.12 Q)/N, with false alerts FP, missed alerts among issued advice FN, abstentions A, requests Q and all eligible plot-dates N. Coverage is (N − A)/N. We also report positive targets receiving abstention and Brier score on cases with a probability. The latter denominator is stated separately. Repeated plots and dates share weather, management context and, for online correction, historical feedback. We therefore report descriptive experiment-level contrasts rather than treating individual dates as independent farm replications or attaching misleading population confidence intervals.

### 2.8 Secondary analyses and implementation checks

The frozen secondary analyses include probability-ranked error at matched coverage on the common forecast-available subset and nine alternative loss settings. Ranking uses probabilities, but the coverage subset is chosen from the complete batch; it is not a live risk-control guarantee. Alternative cost panels reissue advice from frozen probabilities without retraining. Request fees are included in primary loss and excluded from the classification-only matched-coverage curves.

After the 2023 results had been inspected, we added a full correction-off/on by abstention-off/on comparison, ten-bin reliability diagnostics, and receipt-delay scenarios of 1, 3, 7, 10 and 14 days. These are explicitly post hoc. Delay changes affect both evidence receipt and correction feedback; model coefficients, residuals and policy costs remain fixed. A supplementary retrospective risk envelope uses observed labels to select attainable coverage and is therefore an upper-envelope diagnostic, not a deployable selection rule. These additions cannot replace the primary endpoint.

Timing and parsing tests check current-target isolation, feedback maturity, same-day ordering, duplicate events and missing forcing. Independent arithmetic audit and replay check the frozen outputs. A separate service interface excludes the current target from its input and reproduces all 683 selected-method decisions. These checks establish software consistency, not agricultural efficacy.

## 3 Results

### 3.1 Frozen primary comparison

Tables 2 and 3 report all methods. The selected method fails the required improvement in both experiments. Its loss exceeds the best comparator by 0.02601 in IRATE and 0.15467 in TILL. Neither experiment supports the proposed superiority claim.

[[TABLE:2]]

[[TABLE:3]]

[[FIG:2]]

IRATE illustrates why coverage must accompany conditional error. The selected model issues 285 decisions and request-if-abstaining issues 284, giving almost equal coverage. Yet their false-alert counts are nine and three. Their errors among issued advice are 3.16% and 1.06%, respectively. The comparator makes 12 requests; their cost is already included in its lower loss. The issued subsets differ, so this contrast is not a same-record matched comparison. It nevertheless provides no evidence that the selected model offers a better observed error–availability balance.

The selected model has no missed positive among its issued decisions, but it abstains on 22 of 75 positive IRATE targets, or 29.33%. Request-if-abstaining withholds 19 positive targets. Reporting only zero issued false negatives would conceal these unavailable positive advisories. They are not measured crop losses, because the alert threshold and utility weights are proxies.

TILL contains zero positive targets. Persistence issues 276 no-alert decisions without error and abstains on 24 initial unavailable cases. The selected model instead issues seven false alerts and abstains 78 times. Persistence's observed advantage is valid for this regime, but the experiment cannot estimate positive-event detection sensitivity. We retain this unfavourable regime rather than excluding it.

### 3.2 Probability quality and component effects

On 351 probability-available IRATE cases, the candidate's Brier score is 0.05443 versus 0.03741 for the cost rule. On 276 TILL cases, the corresponding values are 0.04740 and 0.02383. These comparisons favour the simpler rule. The post hoc bin diagnostics reveal additional differences between predicted and observed frequencies (Figure 4); small bin counts limit interpretation. In TILL all observed bin frequencies are zero, so the diagram cannot characterize discrimination between positive and negative events.

[[TABLE:4]]

[[FIG:3]]

The factorial comparison distinguishes a previously confounded contrast. With selective abstention enabled, correction increases IRATE loss from 0.19112 to 0.20052 and decreases TILL loss from 0.20933 to 0.20267. Without selection, correction reduces IRATE loss but increases TILL loss. Abstention reduces declared loss for both corrected and uncorrected forecasts in both experiments, while decreasing coverage. Thus a favourable comparison against forced predictions does not establish that correction helps or that the combined system beats a simpler comparator.

[[FIG:4]]

### 3.3 Delay sensitivity and reproducibility

Across all five post hoc receipt-delay settings, the selected model has higher loss than the cost rule in both experiments (Figure 5). At fourteen days its loss is 0.23499 in IRATE and 0.28467 in TILL. The cost rule's corresponding losses are 0.19269 and 0.19200. These simulated delays diagnose sensitivity to information age; they do not validate actual request service reliability. The supplement reports every evaluated delay and retains the original matched-coverage and cost-sensitivity panels.

[[FIG:5]]

The diagnostic implementation reproduces the common ten-day primary metrics without discrepancy. The expanded project test suite passes 107 tests. Frozen-source checks, arithmetic audit, replication and service equivalence are recorded with the package. Passing these checks makes the result traceable; it does not convert the negative comparison into evidence of operational benefit.

## 4 Discussion

### 4.1 What the benchmark establishes

The primary finding is that a modest forcing model with delayed correction does not reliably outperform simple selective alerts in the two reserved experiments. The IRATE comparison is particularly informative because the strongest request rule achieves almost identical coverage with fewer false alerts. In TILL, a stable negative class favours persistence. These outcomes show why model complexity, advice coverage and errors must be assessed jointly.

The ablation supplies a useful distinction. Abstention can be advantageous under the declared loss even when the predictor remains inferior to a simple alternative. Likewise, an online correction can help one arm or regime and hurt another. A manuscript that reported only the corrected selective model against uncorrected forced predictions would confound those effects. Separating them improves the explanatory value of a negative result without inventing a successful new method.

### 4.2 Relationship to agricultural systems research

The recent greenhouse-agent and interoperable digital-twin studies concern richer software and domain settings [1] [2]. The cotton forecasting study concerns a different measurement target and evaluation design [3]. Our results are not head-to-head comparisons with those systems. They contribute an explicit replay of evidence availability and abstention consequences for one cotton subprofile benchmark. Neither the number of software roles nor the presence of a language model is treated as an explanation of improved outcomes.

The relevant practical question is whether a chosen alert policy adds value under specified information and consequence assumptions. Answering it requires retaining simpler baselines and reporting withheld positive cases. The benchmark supports reuse of that evaluation structure. It does not establish that its threshold, costs or receipt assumptions should be adopted by an agricultural operator.

### 4.3 Limits of inference

The measured profile is incomplete relative to a whole-root-zone interpretation, and uncertainty in soil properties is not propagated. The binary threshold is not independently validated against plant stress. A predictive improvement on this target would therefore still fall short of agronomic benefit. Current results do not even establish that narrower predictive advantage for the selected candidate.

All reserved observations come from one centre and year. Two experiments offer different observed regimes but cannot establish geographic robustness. The actual action history was chosen by the source experiments, not by HMAOS. Retrospectively changing an alert does not change those measured trajectories. No causal conclusion about yield, delivered water, water productivity or profit follows from this replay.

Receipt and acquisition conditions are assumed. Missing irrigation-event amounts or incompatible observation depths would make other datasets ineligible for this exact model. Such gaps must be reported instead of filled with invented values. The local freeze documents workflow order but is weaker than independent registration. Following the first scoring, both 2023 datasets are consumed; using them to tune a revised policy would require a new, suitable untouched evaluation for a fresh superiority claim.

### 4.4 Reuse and next research decision

A reusable benchmark should expose its failure conditions as clearly as its successful checks. The package separates source records, parsing, prediction, policy decisions, scoring and reporting. It retains all comparator outputs and the earlier failed cotton comparison. Users can replace a policy while keeping the information contract and evaluation units explicit.

A next method study would need a justified objective, a locked revision and compatible external observations with positive and negative cases. A fixed-risk coverage claim additionally needs a prospective threshold-selection procedure and its own evaluation; the retrospective envelope is insufficient. An intervention study would be needed for measured management benefits. These are future research requirements rather than results supplied by the present study.

## 5 Conclusions

This study provides a reproducible benchmark for selective cotton subprofile alerts with dated evidence and explicit abstention costs. The development-selected weather-and-irrigation model fails its primary comparison against simple alternatives in both reserved experiments. Post hoc analysis attributes lower loss relative to forced predictions mainly to selective abstention, while correction has inconsistent effects. The benchmark supports a narrower contribution in evaluation and failure reporting. It does not support a superior operational advisory-system claim.

## Data and code availability

The source archive is publicly identified by DOI 10.15482/USDA.ADC/33213621.v1 and released under CC0. A versioned local package contains the focused code, input checksums, individual outputs, tables, figures and reproduction instructions. Public access to that code package, a permanent identifier and the authors' code licence have not yet been established. These items must be completed before describing the benchmark as an openly released software resource.

## References

[1] Pardo-Pina S, Germer J, Suay-Cortés R, Platero-Horcajadas M, Ferrández-Pastor FJ. An agent-Based service architecture for smart greenhouses: Telemetry analytics and decision support with RAG-grounded LLM agents. Smart Agricultural Technology. 2026;13:101872. https://doi.org/10.1016/j.atech.2026.101872

[2] Kallenberg M, Baja H, Ilić M, Tomčić A, Tošić M, Athanasiadis I. Interoperable agricultural digital twins with reinforcement learning intelligence. Smart Agricultural Technology. 2025;12:101412. https://doi.org/10.1016/j.atech.2025.101412

[3] Su Q, Lin Y, Rains GC, Velni JM. Transferable field-scale daily soil moisture forecasting in cotton with a minimal-input LSTM for irrigation scheduling. Smart Agricultural Technology. 2026;14:102178. https://doi.org/10.1016/j.atech.2026.102178

[4] Geifman Y, El-Yaniv R. Selective classification for deep neural networks. Advances in Neural Information Processing Systems. 2017;30. https://papers.neurips.cc/paper_files/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html

[5] Guo C, Pleiss G, Sun Y, Weinberger KQ. On calibration of modern neural networks. Proceedings of Machine Learning Research. 2017;70:1321–1330. https://proceedings.mlr.press/v70/guo17a.html

[6] Gneiting T, Raftery AE. Strictly proper scoring rules, prediction, and estimation. Journal of the American Statistical Association. 2007;102(477):359–378. https://doi.org/10.1198/016214506000001437

[7] Thorp K, Hunsaker D, French AN, Elshikha DE, Pinter P Jr, Barnes E. The Maricopa Precision Cotton Irrigation Research Data, 2002–2023. USDA Agricultural Data Commons; 2026. Version 1. https://doi.org/10.15482/USDA.ADC/33213621.v1

[8] Allen RG, Pereira LS, Raes D, Smith M. Crop evapotranspiration: Guidelines for computing crop water requirements. FAO Irrigation and Drainage Paper 56. Rome: FAO; 1998. https://www.fao.org/4/X0490E/x0490e0e.htm