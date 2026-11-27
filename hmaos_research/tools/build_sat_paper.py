"""Build manuscript content directly from frozen results and labelled diagnostics."""
from pathlib import Path
import json, shutil, hashlib, re
ROOT=Path(__file__).resolve().parents[1]; O=ROOT/'output/sat_paper_20261022'; P=ROOT/'output/sat_flux_20261022'
r=json.loads((P/'reserved_report.json').read_text());d=json.loads((P/'development.json').read_text());x=json.loads((O/'diagnostics.json').read_text());fit=json.loads((P/'fitted_model.json').read_text())
for p in (P/'figures').glob('*'):
 if p.suffix in ['.png','.svg','.pdf']:shutil.copy2(p,O/'figures'/p.name)
refs=[
('Thorp K, Hunsaker D, French AN, Elshikha DE, Pinter P Jr, Barnes E. The Maricopa Precision Cotton Irrigation Research Data, 2002–2023. USDA Agricultural Data Commons; 2026. Version 1.','https://doi.org/10.15482/USDA.ADC/33213621.v1','Archive identity, authors, version, CC0 licence and source records; not operational receipt times.'),
('Allen RG, Pereira LS, Raes D, Smith M. Crop evapotranspiration: Guidelines for computing crop water requirements. FAO Irrigation and Drainage Paper 56. Rome: FAO; 1998.','https://www.fao.org/4/X0490E/x0490e0e.htm','Cotton depletion fraction and root-zone framework; does not validate the present partial-profile threshold.'),
('Geifman Y, El-Yaniv R. Selective classification for deep neural networks. Advances in Neural Information Processing Systems. 2017;30.','https://papers.neurips.cc/paper_files/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html','Selective prediction and risk–coverage trade-off; no guarantee transferred to this benchmark.'),
('Guo C, Pleiss G, Sun Y, Weinberger KQ. On calibration of modern neural networks. Proceedings of Machine Learning Research. 2017;70:1321–1330.','https://proceedings.mlr.press/v70/guo17a.html','Probability calibration and bin-based diagnostic context; not evidence that HMAOS is calibrated.'),
('Gneiting T, Raftery AE. Strictly proper scoring rules, prediction, and estimation. Journal of the American Statistical Association. 2007;102(477):359–378.','https://doi.org/10.1198/016214506000001437','Proper probabilistic scoring; Brier score does not alone demonstrate a risk bound.'),
('Pardo-Pina S, Germer J, Suay-Cortés R, Platero-Horcajadas M, Ferrández-Pastor FJ. An agent-Based service architecture for smart greenhouses: Telemetry analytics and decision support with RAG-grounded LLM agents. Smart Agricultural Technology. 2026;13:101872.','https://doi.org/10.1016/j.atech.2026.101872','Publisher abstract supports layered greenhouse telemetry, agents and RAG. No claim of superiority over that system.'),
('Kallenberg M, Baja H, Ilić M, Tomčić A, Tošić M, Athanasiadis I. Interoperable agricultural digital twins with reinforcement learning intelligence. Smart Agricultural Technology. 2025;12:101412.','https://doi.org/10.1016/j.atech.2025.101412','Author institutional abstract supports interoperability, crop models and reinforcement learning.'),
('Su Q, Lin Y, Rains GC, Velni JM. Transferable field-scale daily soil moisture forecasting in cotton with a minimal-input LSTM for irrigation scheduling. Smart Agricultural Technology. 2026;14:102178.','https://doi.org/10.1016/j.atech.2026.102178','Publisher article supports cotton soil-moisture prediction; its shallow target differs from this subprofile.'),
]
# References are ordered by first appearance below; renumber their original IDs.
order=[6,7,8,3,4,5,1,2];mapping={old:new for new,old in enumerate(order,1)}
def renumber(s):return re.sub(r'\[(\d+)\]',lambda m:f'[{mapping[int(m[1])]}]',s)
labels={'flux_online_10_45':'Online flux (selected)','persistence':'Persistence','cost':'Cost rule','query_abstain':'Request if abstaining','query_all':'Request all eligible','near_threshold':'Near-threshold request','value_of_record':'Value of record','fixed_flux':'Fixed flux','flux_no_abstention':'Uncorrected flux forced','training_climatology':'Training frequency','always_abstain':'Always abstain'}
f=lambda v: '—' if v is None else f'{v:.5f}'
pct=lambda v:f'{100*v:.2f}'
main={'tables':{},'figures':{},'algorithms':{}}
main['tables']['1']={'title':'Data allocation and measurement support','headers':['Experiment','Role','Plots','Plot-dates','Positive targets'],'rows':[[e.replace('_CO_',' '),'Development',d['parser'][e]['plots'],m['persistence']['decisions'],m['persistence']['positive_targets']] for e,m in d['by_experiment'].items()]+[[e.replace('_CO_',' '),'Reserved',r['parser'][e]['plots'],m['persistence']['decisions'],m['persistence']['positive_targets']] for e,m in r['by_experiment'].items()],'note':'All records are from Maricopa. Reserved denotes status before the first 2023 scoring; these outcomes are now consumed. A plot-date is not an independent farm. Positive means the measured partial-profile proxy is at least 0.65.'}
for num,(exp,ms) in enumerate(r['by_experiment'].items(),2):
 main['tables'][str(num)]={'title':exp+' primary comparison','headers':['Method','Loss','Coverage %','FP / FN','Abstentions','Queries'],'rows':[[labels[k],f(v['loss_per_decision']),pct(v['coverage']),f"{v['false_alarms']} / {v['missed_alerts']}",v['abstentions'],v['queries']] for k,v in ms.items()],'note':'FP = false alert; FN = missed positive among issued advice. Loss includes abstention and request costs. Missing history is retained in the denominator. Rows reproduce the frozen primary result; they are not selected from the post hoc analyses.'}
main['tables']['4']={'title':'Post hoc factorial separation of correction and abstention','headers':['Experiment','Prediction / selection','Loss','Coverage %'],'rows':[[e.split('_')[-1],a.replace('_',' '),f(v['loss_per_decision']),pct(v['coverage'])] for e,z in x['by_experiment'].items() for a,v in z['metrics'].items() if a in ['uncorrected_forced','uncorrected_selective','online_forced','online_selective']],'note':'All arms use the same fitted coefficients and records. Forced arms still abstain when input is unavailable. These additions use already inspected targets and do not replace the primary comparison.'}
figs=[('01_methodology','Study design and information boundaries. Development precedes a local hash freeze and the first scoring of the two reserved experiments. The component is evaluated as a retrospective alert service; hierarchy and retrieval are not tested causes.'),('03_reserved_loss_and_coverage','Frozen primary results on all eligible plot-dates. Lower loss is better. The selected candidate fails the prespecified margin in both experiments. TILL has no positive proxy targets.'),('06_factorial_ablation','Post hoc component comparison on consumed outcomes. Arrows connect forced and selective advice from the same predictor. Abstention lowers declared loss while reducing coverage; online correction has inconsistent effects.'),('07_calibration','Post hoc reliability diagrams with ten fixed equal-width bins. Empty bins are omitted; bin counts are provided in the supplement. The diagonal is a calibration reference, not a fitted result. TILL contains no positive targets.'),('08_delay_sensitivity','Post hoc replay under five assumed receipt delays. Fitted parameters and policy costs remain fixed; both routine receipt and correction feedback use the stated delay. None of these curves measures observed network latency.')]
for i,(name,cap) in enumerate(figs,1):main['figures'][str(i)]={'path':str(O/'figures'/f'{name}.png'),'caption':cap}
main['algorithms']['1']={'title':'Dated retrospective alert replay','lines':['Input: frozen model; past observations; dated forcing; receipt delay L.','1. Sort cases by date, experiment and plot; keep current targets hidden.','2. Release earlier observations only when observation date + L <= today.','3. Release correction feedback under the same receipt rule.','4. Find the latest available observation and strictly interior daily forcing.','5. If required inputs are missing, abstain and log the reason.','6. Otherwise predict depletion and add the shrunken historical bias.','7. Convert the prediction to an empirical exceedance probability.','8. Minimise expected false-alert, missed-alert or abstention loss.','9. Log advice and its source dates before attaching the current target.','10. Score all plot-dates, including abstentions and any request cost.']}
main['text']='''# Selective cotton soil water alerts under delayed observations

Anonymous research manuscript • Prepared for consideration by Smart Agricultural Technology

## Abstract

Agricultural advice can appear reliable when uncertainty is handled by withholding difficult decisions. This study evaluates that trade-off through a reproducible retrospective benchmark of cotton soil-water alerts. Complete measured 40–120 cm subprofiles from the USDA-ARS Maricopa archive define a depletion-threshold proxy. Eight previously inspected experiments provide development data. A locally frozen weather-and-irrigation change model with delayed bias correction is compared with ten alternatives in two reserved 2023 experiments, comprising 683 plot-dates. The replay assumes a ten-day observation delay and explicitly priced abstention and historical-record requests. The selected model fails the prespecified improvement criterion in both experiments. In IRATE, its loss is 0.20052 at 74.41% coverage, versus 0.17452 at 74.15% for requesting a delayed record when advice would otherwise be withheld. In TILL, which contains no positive proxy targets, its loss is 0.20267 versus 0.04800 for persistence. Post hoc factorial comparisons show that abstention reduces the declared loss of each predictor, whereas bias correction has inconsistent effects. Delay and calibration diagnostics do not establish superiority. The contribution is an auditable evaluation workflow linking measurement support, information timing, advice availability and failure reporting. The results concern a partial-profile alert proxy under simulated receipt conditions; they do not establish irrigation effectiveness, field water savings or crop benefits.

Keywords: selective prediction; soil water; cotton; delayed observations; reproducible benchmark; decision support

## 1 Introduction

Agricultural decision systems increasingly combine observations, predictive models and software services. Recent work describes a greenhouse service architecture joining telemetry with retrieval-grounded language-model agents [6]. Other work connects crop models, interoperable digital twins and reinforcement learning [7]. Cotton soil-moisture forecasting has also been investigated using a minimal-input recurrent model [8]. These studies motivate careful evaluation of the link between prediction and issued advice. Their existence does not establish that a larger architecture will make better decisions in a different crop, measurement profile or information regime.

A useful prediction may still be unsuitable for advice if its inputs arrive late. Conversely, a system can obtain a low error rate by issuing very little advice. Selective prediction treats refusal to predict as an explicit choice and studies the relationship between risk and coverage [3]. For agricultural applications, that relationship must be accompanied by the number of withheld positive cases and the cost assumptions that make abstention preferable. Probabilistic confidence also needs checking: calibration concerns agreement between probabilities and observed frequencies [4], while proper scoring rules evaluate probabilistic predictions [5]. A single low error rate or Brier score does not settle all these questions.

We ask whether a small model using dated weather and irrigation improves selective subprofile alerts over strong simple policies when soil measurements are delayed. HMAOS supplies the project context, but the evaluated object is a bounded alert component. We do not attribute its performance to the earlier 18-role architecture or to retrieval. The benchmark records the evidence available at each decision, preserves a local development/test boundary, reports abstentions in the main denominator, and separates primary evaluation from later diagnostic analyses.

The contribution is an executable evaluation design and a documented negative comparison. In particular, the study shows how a method can improve on its own forced-prediction version while remaining inferior to a simpler policy. It also exposes the limits of a test regime with no positive events. We do not claim that selective prediction, clipped regression or empirical residual probabilities are new methods. The value of the work rests on the transparency and reuse of the agricultural evaluation, rather than a claim of algorithmic priority.

## 2 Materials and methods

### 2.1 Archive and exposure history

The source is version 1 of the Maricopa Precision Cotton Irrigation Research Data, 2002–2023, released through the USDA Agricultural Data Commons under CC0 [1]. Plot files supply crop-season dates, soil properties and dated irrigation records; soil-water files supply measurements; the associated AZMET file supplies rainfall and reference evapotranspiration. Source files, checksums, parser decisions and individual method outputs accompany the local reproducibility package.

Eight experiments had already been examined during project development. They are all treated as development evidence, including the earlier F105 and F033 experiments whose previous reserved comparison had failed. Leave-one-experiment-out resampling of these data supports model selection; because some training years follow a held-out development year, this resampling is not forward-time validation. The two 2023 experiments were acquired and scored after the local freeze. Both share a research centre, field identifier and calendar year. They therefore do not constitute independent geographic or climate replication. Table 1 gives their analysis units.

[[TABLE:1]]

### 2.2 Measurement support and proxy label

Only complete valid 40–120 cm measurement profiles within the documented planting-to-harvest interval are retained. Soil field-capacity and wilting-point values are averaged by their depth overlap with that interval. Valid tube observations are averaged within plot and date. Missing profile layers are not filled by fabricated measurements. The reserved parser retains 383 IRATE and 300 TILL plot-dates; it excludes 16 IRATE records outside the crop season. The retained experiments contain 16 and 12 plots, respectively. IRATE has one tube per plot; TILL contributes 36 tubes in total. Tube and repeated-date counts do not imply independent farms.

Let F and W denote the supported field-capacity and wilting-point averages, and theta the measured volumetric water content. The dimensionless depletion proxy is D = (F − theta)/(F − W). Its binary target is y = 1 when D is at least 0.65, and y = 0 otherwise. FAO-56 provides a cotton depletion fraction within a root-zone irrigation framework [2]. Applying that fraction to the available 40–120 cm interval is an explicit heuristic in this benchmark. The interval omits upper soil and may omit deeper active roots; the label is not a validated crop-stress diagnosis. Soil-property uncertainty is not propagated. No alert is converted into an irrigation dose.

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

The recent greenhouse-agent and interoperable digital-twin studies concern richer software and domain settings [6] [7]. The cotton forecasting study concerns a different measurement target and evaluation design [8]. Our results are not head-to-head comparisons with those systems. They contribute an explicit replay of evidence availability and abstention consequences for one cotton subprofile benchmark. Neither the number of software roles nor the presence of a language model is treated as an explanation of improved outcomes.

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

'''
main['text']=renumber(main['text'])+'\n\n'.join(f'[{i}] {refs[old-1][0]} {refs[old-1][1]}' for i,old in enumerate(order,1))
# Supplement: all diagnostics are populated from machine outputs.
supp={'tables':{},'figures':{},'algorithms':{}}
supp['tables']['S1']={'title':'Probability quality with explicit denominators','headers':['Experiment / method','Available','Brier','ECE','Mean p','Event rate'],'rows':[[e.split('_')[-1]+' / '+a.replace('_',' '),v['available'],f(v['brier']),f(v['ece']),f(v['mean_probability']),f(v['prevalence'])] for e,z in x['by_experiment'].items() for a,v in z['calibration'].items() if a in ['cost','query_abstain','uncorrected_selective','online_selective']],'note':'ECE uses ten fixed equal-width bins and is descriptive. Missing probabilities are omitted from probability metrics, but their decisions remain in primary loss. Calibration does not follow from ECE alone.'}
# CSV tables preserve exact column labels and rows.
import csv
for key,name,title in [('S2','delay_sensitivity','Post hoc receipt-delay results'),('S3','retrospective_risk_envelope','Retrospective observed-risk envelope')]:
 rows=list(csv.reader((O/'tables'/f'{name}.csv').open())); supp['tables'][key]={'title':title,'headers':rows[0],'rows':rows[1:],'note':'Post hoc diagnostic on consumed outcomes. The complete precision CSV is included. The risk envelope uses target labels and is not a prospectively deployable rule.'}
# Keep the full precision CSV; print selected compact columns for readability.
rows=sorted(csv.DictReader((O/'tables/delay_sensitivity.csv').open()),key=lambda v:(v['experiment'],int(v['delay_days']),v['method']))
supp['tables']['S2']={'title':'Post hoc receipt-delay results','headers':['Experiment','Days','Method','Loss','Coverage %','Positive abstentions'],'rows':[[v['experiment'].split('_')[-1],v['delay_days'],v['method'].replace('_',' '),f(float(v['loss_per_decision'])),pct(float(v['coverage'])),v['abstained_positive_targets']] for v in rows if v['method'] in ['cost','query_abstain','persistence','online_selective']],'note':'Four focal methods shown; all nine diagnostic arms and exact values are in delay_sensitivity.csv. No model retuning.'}
rows=list(csv.DictReader((O/'tables/retrospective_risk_envelope.csv').open()))
supp['tables']['S3']={'title':'Retrospective observed-risk envelope','headers':['Experiment','Method','Risk limit','Issued','Errors','Coverage %'],'rows':[[v['experiment'].split('_')[-1],v['method'].replace('_',' '),v['empirical_risk_limit'],v['issued'],v['errors'],pct(float(v['coverage_all_dates']))] for v in rows if v['method'] in ['cost','online_selective']],'note':'Two focal methods shown; all arms are in retrospective_risk_envelope.csv. Selection uses target labels. These are not guaranteed operating points.'}
# Report the compact schema.
print('delay headings',supp['tables']['S2']['headers']);print('risk headings',supp['tables']['S3']['headers'])
for i,(name,cap) in enumerate([('02_development','Development loss on already inspected experiments. All 19 configurations remain in the source JSON; this panel shows a readable subset.'),('04_matched_coverage','Frozen secondary matched-coverage analysis on common probability-available cases. Advice subsets can differ at equal counts; this is a batch diagnostic, not a live error guarantee.'),('05_cost_sensitivity','Frozen secondary cost sensitivity. Advice is reissued from fixed probabilities under nine utility settings. Positive differences favour the selected model. These utilities are not financial measurements.')],1):supp['figures']['S'+str(i)]={'path':str(O/'figures'/f'{name}.png'),'caption':cap}
supp['text']='''# Supplementary evidence for selective cotton soil water alerts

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
'''
for name,m in [('Benchmark_Manuscript',main),('Supplementary_Evidence',supp)]:
 (O/(name+'_model.json')).write_text(json.dumps(m,indent=2,ensure_ascii=False))
 (O/('HMAOS_'+name+'.md')).write_text(m['text'])
audit=[]
for block in main['text'].split('\n\n'):
 if block.startswith('['):continue
 nums=re.findall(r'\[(\d+)\]',block)
 if nums:audit.append({'paragraph':block,'references':[{'id':int(n),'url':refs[order[int(n)-1]-1][1],'supported_scope':refs[order[int(n)-1]-1][2]} for n in nums]})
(O/'citation_claim_audit.json').write_text(json.dumps({'status':'manual_claim_scope_check_with_verified_primary_sources','limitations':'Not a systematic review. Abstract-only sources support only the bounded statements identified. Every citation-bearing prose paragraph is mapped below.','paragraphs':audit},indent=2,ensure_ascii=False))
(O/'AUTHOR_AND_RELEASE_CHECKLIST.md').write_text('# Author and release decisions pending\n\nThe author team confirmed on 22 October 2026 that authors are not fixed. Keep the manuscript anonymous until authorship is agreed.\n\n- Confirm author list, order, affiliation, corresponding author and contributions.\n- Supply funding and competing-interest declarations; none have been inferred.\n- Review the manuscript, source interpretations and AI-assistance disclosure.\n- Approve a code licence and a permanent public deposit; local files are not a public release.\n- Check current SAT author instructions and article type before submission.\n- Do not change the negative primary endpoint or describe consumed 2023 targets as untouched.\n')
print('Manuscript words',len(main['text'].split()),'citation-bearing paragraphs',len(audit))
