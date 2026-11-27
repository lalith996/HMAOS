# Supplementary evidence for advisory availability

The supplementary material retains unsuccessful physical-model and retrieval diagnostics from the original HMAOS study. These experiments do not validate the new exploratory policy benchmark. Source protocols, exclusions and prior failures remain unchanged.

## Original conditional water and retrieval methods

### 2.7. Soil-water model selection, conditional tests and transfer

The first repaired model uses a simplified water balance informed by established crop evapotranspiration and depletion concepts in FAO-56 [1]. It is not a complete FAO-56 implementation, AquaCrop or a new physical model. Development uses Colorado 2011–2013 records; earlier 2009 and 2010 experiments are reserved for scoring. Earlier-year testing is not prospective temporal validation.

For deficit D, capacity C, rain fraction f, irrigation efficiency η and supply S = fP + ηI, a bounded stress factor modifies potential demand. Actual evapotranspiration cannot exceed available water. Drainage is max(0, S − D − ET), and Dₜ₊₁ = Dₜ − S + ET + drainage. A depletion parameter p is clipped to 0.1–0.8 after adjustment for potential demand. The selected single-reservoir parameters are C = 150 mm, demand multiplier 0.8, f = 1 and η = 1. Default, dual-coefficient, fitted linear and persistence comparators receive the same available information.

Observed current-day weather drives conditional end-of-day reconstruction. These results are not morning forecasts based only on available weather predictions. State updates assume next-day arrival; delayed corrections replay the state without rewriting previously saved forecasts. Three-day delay and open-loop conditions expose sensitivity to observation updates. The nominal treatment of blank management cells assumes no logged event, but the source does not establish that every blank equals a measured zero. A strict numeric-management sensitivity is therefore reported.

The declared decision criterion requires at least 10% lower nominal MAE than every comparator and a positive lower paired calendar-block interval in both reserved years. It is an internal research threshold, not a journal acceptance requirement. The unchanged frozen model is then transferred to Bushland 2016 and 2018 maize data. The legacy transfer uses a 105-cm measurement operator and an imposed reference profile. Four lysimeters and multiple tubes at this location are subsamples of one external farm. Failed transfer is retained.

### 2.8. Profile-depth revision and reserved-data eligibility

After the failed Texas test, 2016 and 2018 outcomes are consumed development data. A revised model represents eight 20-cm cells over 0–160 cm, centred at the observed depths 10, 30, …, 150 cm. Point measurements are treated as cell means, so reconstructed storage is W = 200 Σθᵢ mm. Complete valid depth profiles are required; missing depths are not interpolated. Figure S2 and Appendix Table S5 distinguish measurement centres, cell support and published horizons.

Hydraulic estimates are taken from Table 2 of Anapalli et al. [2]. That study's profile combines nearby measurements, pedotransfer and inverse refinement; it does not provide independently measured hydraulic parameters for every later neutron tube. Rounded printed horizons are interpreted as contiguous boundaries at 0, 15, 41, 74, 112 and 189 cm. Thickness-weighted overlap supplies cell field capacity, wilting point and saturation. Integrated 160-cm values are 414.270, 275.400 and 646.380 mm, respectively. Saturation and field capacity must not be treated as measured targets at each current tube.

Rain enters the top cell; East subsurface drip enters the second cell, and West sprinkler irrigation enters the top. Above-saturation excess cascades downward. Water above field capacity is released at rate 1 − exp(−kΔt), constrained by receiving-cell space. Soil evaporation is limited by top-cell water above wilting point; transpiration is allocated by assumed rooting depth and stress. Root depth increases from 0.2 m by 0.02 m/day to at most 1.4 m. No lateral or upward flow, runoff, interception or hypoxia is modelled. Outflow at 1.6 m is a model boundary flux, not observed deep lysimeter drainage.

A development grid has four demand multipliers, four drainage rates and two root-weight profiles, giving 32 candidates. Selection uses equally weighted year-by-lysimeter storage MAE. The selected demand multiplier is 0.8, drainage rate 0.1 day⁻¹ and uniform root weights. Selection performance is development performance. Reserved 2013 evaluation fails the complete-forcing requirement because pressure is absent from the required weather input. A further 1994 reservation fails usable soil-clock requirements before numerical soil targets are examined. Neither run supplies a valid accuracy result.

Replacement-site screening uses the Sustainable Corn CAP archive and its source dictionary [3]. Measured field capacity at 33 kPa, wilting point at 1500 kPa and bulk density are grouped by site, plot and year. Saturation would be estimated from bulk density and an assumed particle density of 2.65 g cm⁻³; it is not a measured source variable. A 160-cm target requires compatible independent profile parameters and complete forcing/timing conventions. Numeric candidate sensor, evapotranspiration and harvest outcomes remain uninspected during this metadata screen. A shallower model would require a newly specified target and protocol, not an unnoticed substitution for the 160-cm test.

![Figure S1](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_S1.png)

Figure S1. Evaluation and revision sequence. Repository freezes are internal traceability records; a revised model requires new reserved evidence.

![Figure S2](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_S2.png)

Figure S2. Profile-depth measurement operator. Horizon properties are thickness-weighted into 20-cm cells; point-to-cell reconstruction and hydraulic estimates remain assumptions.

Algorithm S1. Profile-matched water reconstruction and scoring eligibility

```text
Input: complete eight-depth anchor, layer estimates, quarter-hour forcings.
1. Map depth-centre VWC to eight 200-mm cells; W_i=200*θ_i.
2. Project horizon FC/WP/saturation by thickness-weighted overlap.
3. Require valid source clocks and every forcing interval from anchor to issue.
4. If a required field/interval is missing, exclude all methods with the reason.
5. Add surface rain and depth-specific irrigation; cascade saturation overflow.
6. Move first-order gravitational release above FC into available lower space.
7. Remove bounded surface evaporation and stress-limited root-weighted uptake.
8. Log bottom outflow and verify each interval mass balance.
9. Save absolute storage prediction before accessing the target profile.
10. Score matched target support; retain delay/no-update and input failures.
Output: conserved simulated trajectory or explicit eligibility failure.
```

### 2.9. External retrieval experiment

The corpus and benchmark are pinned to AgriAdviceQA repository commit f1b9c91f21507918daa7949d0b15f14cbd41b30a. Its source study provides the benchmark context [4]. The implementation retains 3,385 documents and constructs 32,565 chunks of 250 words with 20-word overlap. The benchmark contains 100 questions. Two questions are excluded because their author-reference document identifiers are absent from the corpus; they are not relabelled to a convenient document. There are 98 eligible questions associated with 72 distinct reference-document groups, split equally between advice and information questions.

The initial HMAOS method lowercases text, extracts unique alphanumeric query terms longer than two characters and scores the presence of each term as a substring. A cached implementation preserves this scoring and lexical tie-breaking. The comparator uses conventional BM25, an established probabilistic relevance method [5]. Parameters are fixed at k₁ = 1.2 and b = 0.75. Unique alphanumeric query terms of all lengths are retained. Both methods index the same title and chunk text, rank only positive scores and break ties by chunk identifier. The comparison therefore assesses two complete frozen lexical pipelines, including their different token handling, rather than isolating only the scoring formula.

For document frequency df(t), corpus size N, term frequency tf(t,d), chunk length |d| and mean length L, the BM25 term contribution is log(1 + (N − df(t) + 0.5)/(df(t) + 0.5)) × tf(t,d)(k₁ + 1)/(tf(t,d) + k₁(1 − b + b|d|/L)). This is a standard comparator, not a new HMAOS retrieval algorithm. Model parameters are not tuned against question labels.

Only question text is available to ranking. Benchmark answers, contexts, titles and author-reference identifiers are masked until predictions are written and their code/source hashes are frozen. Ranking units are chunks. A hit occurs if any of the first k chunks has the benchmark's parent reference-document identifier. Repeated chunks from one document occupy repeated rank positions; results are not deduplicated document rankings. Hit@1, Hit@3, Hit@5 and reciprocal rank truncated at five are computed. The labels identify one author-reference document per question and are not exhaustive judgements of every relevant document. Figure S3 shows this separation.

![Figure S3](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_S3.png)

Figure S3. External retrieval protocol. Reference IDs are unmasked only after predictions are frozen; parent-ID matches do not establish answer or action quality.

Algorithm S2. Masked external retrieval and paired document-cluster audit

```text
Input: pinned documents and question text; BM25 k1=1.2, b=0.75.
1. Create 250-word chunks with 20-word overlap and parent document IDs.
2. Hide benchmark answers, contexts and author-reference labels from ranking.
3. Rank shared title+chunk text with fixed substring and BM25 pipelines.
4. Save positive-score chunk rankings; lexically resolve tied chunk IDs.
5. Freeze predictions/code/source hashes, then unmask author-reference IDs.
6. Exclude only the two reference IDs absent from the pinned corpus.
7. Compute parent-ID Hit@1/3/5 and reciprocal rank truncated at 5.
8. Resample 72 reference-document groups together, paired across methods,
   2,000 draws with seed 20261003; record 95% percentile differences.
9. Recompute per-case metrics and verify the frozen hashes.
Output: scores and intervals; no answer-quality or farm-outcome label.
```

## Original component outcomes

### 3.4. Water-model performance and transfer failure

In the Colorado nominal tests, the selected single-reservoir model had MAE 6.955 mm on 168 targets in 2009 and 9.123 mm on 126 targets in 2010. It outperformed persistence, but its comparison with the dual-coefficient model did not meet the declared 10% criterion in either year. The paired intervals against the dual comparator included zero. The prespecified requirement against every comparator failed in both years; a favourable comparison with persistence cannot replace that requirement.

Open-loop sensitivity further limited interpretation. In 2010, selected-model MAE was 27.22 mm, compared with 21.56 mm for persistence. Strict numeric management left six nominal targets in 2009 and none in 2010. Consequently, much of the nominal reconstruction depends on the unconfirmed blank-event convention. Table S1 reports every nominal method, Table S2 gives paired comparisons, and Figure S4 retains both farms and years. Appendix Figure S8 shows the state-update sensitivity.

At Bushland, the unchanged legacy model had MAE 18.070 mm in 2016 and 13.484 mm in 2018, compared with 12.956 and 12.671 mm for persistence. It was worse in both years. Measurement-depth mismatch, assumed profile properties and different irrigation configurations are plausible concerns, but the experiment does not isolate which caused the error. The subsequent 160-cm layered revision cannot be claimed to resolve this failure: its reserved-year tests yielded no eligible accuracy estimates.

**Table S1 Nominal soil-water error for every comparator**

| Site / year | Method | Targets | MAE mm | RMSE mm | Bias mm |
| --- | --- | --- | --- | --- | --- |
| Colorado 2009 | Selected single | 168 | 6.955 | 9.582 | -0.940 |
| Colorado 2009 | Persistence | 168 | 11.938 | 15.216 | -2.442 |
| Colorado 2009 | Dual coefficient | 168 | 6.989 | 9.147 | 0.774 |
| Colorado 2009 | Fitted linear | 168 | 7.507 | 10.092 | 0.036 |
| Colorado 2009 | Default single | 168 | 8.576 | 10.835 | 3.732 |
| Colorado 2010 | Selected single | 126 | 9.123 | 11.328 | -0.386 |
| Colorado 2010 | Persistence | 126 | 19.925 | 23.292 | -2.122 |
| Colorado 2010 | Dual coefficient | 126 | 8.938 | 11.210 | 0.486 |
| Colorado 2010 | Fitted linear | 126 | 10.158 | 13.407 | 0.978 |
| Colorado 2010 | Default single | 126 | 10.705 | 14.450 | 5.353 |
| Texas legacy 2016 | Selected single | 110 | 18.070 | 21.106 | -5.201 |
| Texas legacy 2016 | Persistence | 110 | 12.956 | 16.120 | -3.047 |
| Texas legacy 2016 | Dual coefficient | 110 | 18.428 | 22.879 | 1.448 |
| Texas legacy 2016 | Fitted linear | 110 | 17.282 | 20.786 | -2.547 |
| Texas legacy 2016 | Default single | 110 | 17.512 | 22.147 | 2.987 |
| Texas legacy 2018 | Selected single | 100 | 13.484 | 16.388 | -9.198 |
| Texas legacy 2018 | Persistence | 100 | 12.671 | 15.805 | -1.814 |
| Texas legacy 2018 | Dual coefficient | 100 | 13.770 | 16.169 | -2.042 |
| Texas legacy 2018 | Fitted linear | 100 | 13.796 | 16.683 | -7.091 |
| Texas legacy 2018 | Default single | 100 | 12.408 | 15.403 | -1.931 |

Colorado conditional end-of-day reconstruction and Texas legacy 105-cm operator; no comparison to the new 160-cm model. Rows from the same farm are dependent.

**Table S2 Colorado paired nominal comparisons against selected model**

| Year / comparator | Relative MAE change % | Baseline−selected interval mm | Criterion met |
| --- | --- | --- | --- |
| 2009 / Dual coefficient | 0.48 | -0.711 to 1.416 | False |
| 2009 / Fitted linear | 7.36 | 0.198 to 1.058 | False |
| 2009 / Persistence | 41.74 | 2.093 to 8.217 | True |
| 2009 / Default single | 18.90 | 0.425 to 3.213 | True |
| 2010 / Dual coefficient | -2.07 | -0.440 to 0.717 | False |
| 2010 / Fitted linear | 10.19 | 0.043 to 1.370 | True |
| 2010 / Persistence | 54.21 | 7.243 to 14.204 | True |
| 2010 / Default single | 14.78 | -0.365 to 2.481 | False |

Positive change favours selected. Criterion requires ≥10% gain plus a positive lower paired 95% calendar-block bound against every comparator in both years; not achieved.

![Figure S4](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_S4.png)

Figure S4. All nominal water-model comparators. The selected model fails the declared all-comparator requirement in Colorado and is worse than persistence in both Texas years. The Texas panel uses the legacy 105-cm operator.

### 3.5. External retrieval improvement

The external benchmark retained 98 questions after the two source-ID exclusions. The original substring method recovered the author-reference document at rank one for 26 questions; BM25 did so for 44. Hit@1 increased from 26.53% to 44.90%, a difference of 18.37 percentage points. The paired 95% reference-document-cluster interval was 4.50–33.67 percentage points. Hit@3, Hit@5 and truncated reciprocal rank also increased, with positive lower interval bounds under the declared cluster resampling.

Table S3 and Figure S5 present all four measures and their paired intervals. Information questions showed larger descriptive differences than advice questions; Appendix Table S6 and Figure S6 retain both groups. At Hit@5, BM25 recovered the reference document for 61.22% of questions, leaving a substantial unresolved fraction. A non-hit does not establish misinformation: an alternative relevant source may be unlabelled, while a hit does not establish that the retrieved passage is the correct evidential snippet. Appendix Figure S7 shows paired question outcomes without assigning such interpretations.

This is a component result against a weak but faithfully preserved project baseline. BM25 is an established method, and the benchmark was not constructed by HMAOS. The result supports adopting and further evaluating a stronger retriever. It provides no measured GenAI, irrigation, yield or profit effect. The retrieval labels are now consumed; further tuning against these labels requires new independent evaluation data.

**Table S3 External author-reference retrieval with paired cluster intervals**

| Measure | Substring | BM25 | Difference | 95% difference interval |
| --- | --- | --- | --- | --- |
| Hit@1 | 0.2653 | 0.4490 | 0.1837 | 0.0450 to 0.3367 |
| Hit@3 | 0.4082 | 0.5816 | 0.1735 | 0.0291 to 0.3333 |
| Hit@5 | 0.4286 | 0.6122 | 0.1837 | 0.0354 to 0.3441 |
| RR@5 | 0.3294 | 0.5162 | 0.1867 | 0.0505 to 0.3344 |

98 questions / 72 author-document clusters. Chunk ranks; single author-source labels; 2,000 paired cluster draws. Fractions and RR are unitless. No generated-answer or action evaluation.

![Figure S5](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_S5.png)

Figure S5. External author-reference-document retrieval. Hit differences are percentage points; RR differences use score ×100. Intervals are paired across 72 reference-document clusters.

### 3.6. Eligibility limits and auxiliary diagnostics

The profile-matched 2013 test produced zero eligible predictions under its frozen forcing contract. The 1994 preflight found no usable soil clocks before inspecting numerical soil-water targets. Sustainable Corn CAP metadata supplied 30 site identifiers, none with a complete primary 160-cm hydraulic profile. Nine sites had at least one supported 0–60-cm plot-year hydraulic profile. This result identifies a possible shallower study, not a successful replacement-site validation. Table S4 and Appendix Figure S9 report eligibility rather than invented accuracy scores.

The auxiliary processing-tomato evaluation covers seven control points on one farm; its adaptive prediction component did not establish the primary advantage over persistence. A separate hypothetical allocation diagnostic changed allocations in 207 of 252 scenarios and improved its declared minimax objective in 207, with no cap violations. This tests a chosen mathematical objective rather than measured crop response. Appendix Figure S10 retains the scenario-level distribution.

A conditional crop-response diagnostic used 24 plots in the Colorado 2011 experiment. Plot yield MAE was 1,904.84 kg ha⁻¹, compared with 3,476.32 for a development-mean baseline, but water-state MAE was 35.38 mm versus 21.71 for persistence. Treatment-level errors were markedly unequal (Appendix Table S7 and Figure S11). No HMAOS action was applied, and improvement over a weak yield baseline cannot validate counterfactual intervention planning.

**Table S4 Profile and replacement-data eligibility outcomes**

| Candidate | Required support | Observed eligibility | Accuracy status |
| --- | --- | --- | --- |
| Bushland 2013 | Complete dated 160-cm profiles and full forcing | Pressure absent from required weather input; 0 predictions | No estimate |
| Bushland 1994 | Usable observation clock before target inspection | No usable soil-time values in preflight | Numeric VWC unread; no estimate |
| Corn CAP / 30 identifiers | Complete independent 0–160-cm hydraulics | 0 eligible site profiles | Metadata-only; numeric outcomes unread |
| Corn CAP shallow alternative | Complete 0–60-cm hydraulic plot-year group | 9 sites with ≥1 supported group | New target/protocol required |
| Bulindi alternative | Accessible source and verified support | Source access unavailable in screening | Not scored |

Failed source access does not imply poor data quality. Saturation inferred from bulk density is not measured saturation.

## Original auxiliary results

### A.1. Hydraulic properties and reference support

Table S5 records the literature-horizon values projected into the layered model. These values are supporting estimates, not observed outcomes. Profile depth and point-to-cell reconstruction assumptions remain part of the measurement operator.

**Table S5 Published horizon estimates used for 160-cm geometry**

| Horizon cm | Field capacity VWC | Wilting point VWC | Saturation VWC |
| --- | --- | --- | --- |
| 0–15 | 0.28 | 0.185 | 0.442 |
| 15–41 | 0.28 | 0.185 | 0.442 |
| 41–74 | 0.267 | 0.181 | 0.396 |
| 74–112 | 0.248 | 0.157 | 0.404 |
| 112–189 | 0.244 | 0.167 | 0.377 |

Anapalli et al. (2016), Table 2. Printed ranges made contiguous by stated rounded-boundary convention. Integrated to 160 cm: FC 414.270 mm; WP 275.400 mm; saturation 646.380 mm.

### A.2. Retrieval subgroups and paired outcomes

Table S6 separates advice and information questions, with 49 questions per group. These subgroup values are descriptive; no subgroup tuning or independent subgroup superiority claim is made. Figures S6 and S7 report both groups and the paired Hit@1/Hit@5 outcomes.

**Table S6 External retrieval by benchmark question type**

| Type / method | Questions | Hit@1 | Hit@3 | Hit@5 | RR@5 |
| --- | --- | --- | --- | --- | --- |
| advice / bm25 | 49 | 0.3673 | 0.4286 | 0.4694 | 0.4048 |
| advice / hmaos_substring | 49 | 0.2041 | 0.3878 | 0.4082 | 0.2840 |
| information / bm25 | 49 | 0.5306 | 0.7347 | 0.7551 | 0.6276 |
| information / hmaos_substring | 49 | 0.3265 | 0.4286 | 0.4490 | 0.3748 |

Descriptive subgroups; no subgroup-tuned parameters.

![Figure S6](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_S6.png)

Figure S6. Descriptive external retrieval subgroups. Advice and information each have 49 questions; no subgroup-specific tuning was performed.

![Figure S7](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_S7.png)

Figure S7. Paired question outcomes for reference-ID recovery. Neither-hit cases are unlabelled failures to recover the author source, not established misinformation.

### A.3. Water-state updates and replacement support

Figure S8 reports the selected water model and persistence under nominal and open-loop conditions. Figure S9 reports available hydraulic support for the replacement-site metadata audit. A supported shallow profile is not labelled an eligible 160-cm validation site.

![Figure S8](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_S8.png)

Figure S8. Colorado observation-update sensitivity. Removing updates reverses the selected model versus persistence comparison in 2010.

![Figure S9](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_S9.png)

Figure S9. Replacement-site hydraulic metadata support. Counts are plot-year groups within source sites, not validated sensor outcomes or farm interventions.

### A.4. Auxiliary allocation and conditional crop diagnostics

Figure S10 reports the hypothetical allocation objective under shared resource caps. Table S7 and Figure S11 show conditional crop-model errors by treatment and water-state error. None of these diagnostics measures an HMAOS intervention. The supplementary evidence is retained to prevent favourable yield-baseline performance from obscuring failed water-state prediction.

![Figure S10](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_S10.png)

Figure S10. Hypothetical allocation diagnostic on 252 scenarios. A positive difference improves the selected minimax objective; no yield, delivery or economic effect is measured.

**Table S7 Conditional crop model errors by treatment**

| Treatment | Plot count | Yield MAE kg ha⁻¹ |
| --- | --- | --- |
| 1 | 4 | 389.50 |
| 2 | 4 | 460.25 |
| 3 | 4 | 1,526.27 |
| 4 | 4 | 1,258.94 |
| 5 | 4 | 2,815.99 |
| 6 | 4 | 4,978.11 |

24 plots, one Colorado farm, 2011 held-out experiment. Water MAE 35.381 mm vs persistence 21.707. No HMAOS treatment was applied.

![Figure S11](/Users/lalithmachavarapu/Downloads/hmaos/hmaos_research/output/ipa_revision_20261014/figures/Figure_S11.png)

Figure S11. Conditional Colorado crop-response diagnostic. Yield error varies by treatment, while the water-state model is worse than persistence. This is not an HMAOS intervention comparison.

## Original source contract and Cook Farm details

Historical sources support the contract inputs rather than HMAOS outcomes [6][7][8][9]. The Cook Farm study and archive identify a single research farm rather than forty-two farms [10][11].

**Table S8 Contract sufficiency by site, crop and year**

| Site / crop-year | Cases | Sufficient | Coverage % |
| --- | --- | --- | --- |
| bushland_texas / sunflower / 2009 | 174 | 14 | 8.05 |
| bushland_texas / sunflower / 2011 | 190 | 14 | 7.37 |
| colorado_lirf / maize / 2013 | 2112 | 438 | 20.74 |
| colorado_lirf / sunflower / 2014 | 1608 | 324 | 20.15 |
| colorado_lirf / sunflower / 2015 | 1692 | 340 | 20.09 |
| colorado_lirf / sunflower / 2016 | 1584 | 323 | 20.39 |

A source series is not an independent farm. Texas demand uses previous measured lysimeter ET.

**Table S9 Original contract cap and delay sensitivities**

| Condition | Cases | Sufficient | Coverage percent |
| --- | --- | --- | --- |
| cap_0 | 7360 | 1453 | 19.74 |
| cap_4 | 7360 | 1453 | 19.74 |
| cap_16 | 7360 | 1453 | 19.74 |
| delay_1 | 7360 | 0 | 0.00 |
| delay_3 | 7360 | 0 | 0.00 |

Original frozen software contract. Added delays are constructed; zero-water issued recommendations still count as advice.

**Table S10 Cook Farm nominal quality-rule sensitivity**

| Quality / policy | Issued | Scored | All-date coverage % | Risk % |
| --- | --- | --- | --- | --- |
| Primary / No gate | 1981 | 118 | 11.02 | 5.93 |
| Primary / Age ≤1 day | 172 | 66 | 0.96 | 3.03 |
| Primary / Online error | 31 | 29 | 0.17 | 0.00 |
| Primary / Online age | 31 | 29 | 0.17 | 0.00 |
| Primary / Online age-bin | 27 | 25 | 0.15 | 0.00 |
| Primary / HMAOS online age | 31 | 29 | 0.17 | 0.00 |
| Advisory / No gate | 15720 | 15137 | 87.45 | 0.22 |
| Advisory / Age ≤1 day | 15153 | 15109 | 84.30 | 0.22 |
| Advisory / Online error | 13871 | 13466 | 77.16 | 0.19 |
| Advisory / Online age | 13859 | 13466 | 77.10 | 0.19 |
| Advisory / Online age-bin | 13461 | 13438 | 74.88 | 0.19 |
| Advisory / HMAOS online age | 13859 | 13466 | 77.10 | 0.19 |

17,976 dates. Primary retains 173 targets; advisory retains 15,150. Both interpretations remain visible. Zero observed risk among 29 primary HMAOS targets is not population zero risk.

## Added location and season segment diagnostics

**Table S11 All location by delay interval diagnostics**

| Location / delay | Targets | Original ridge % | Persistence age % | Ridge age % | Trend age % |
| --- | --- | --- | --- | --- | --- |
| Herent:delay_0 | 374 | 65.24 | 97.86 | 94.65 | 97.33 |
| Kinrooi:delay_0 | 133 | 86.47 | 89.47 | 88.72 | 90.23 |
| Kruisem:delay_0 | 228 | 92.54 | 96.93 | 97.37 | 97.37 |
| Sint-Katelijne-Waver:delay_0 | 142 | 70.42 | 93.66 | 90.14 | 95.07 |
| Herent:delay_1 | 371 | 68.73 | 97.84 | 97.04 | 97.57 |
| Kinrooi:delay_1 | 131 | 84.73 | 90.08 | 91.60 | 87.79 |
| Kruisem:delay_1 | 226 | 89.82 | 98.67 | 99.56 | 98.67 |
| Sint-Katelijne-Waver:delay_1 | 140 | 80.71 | 93.57 | 95.00 | 91.43 |
| Herent:delay_3 | 365 | 75.34 | 98.90 | 97.26 | 98.08 |
| Kinrooi:delay_3 | 127 | 83.46 | 92.13 | 89.76 | 92.91 |
| Kruisem:delay_3 | 222 | 93.24 | 99.55 | 99.55 | 98.65 |
| Sint-Katelijne-Waver:delay_3 | 136 | 89.71 | 97.06 | 97.79 | 96.32 |

Consumed target reanalysis. Point-sensor intervals are empirical; they do not certify safe irrigation.

**Table S12 Quarter by delay policy diagnostics**

| Quarter / delay | Policy | Issued / scored | Coverage % | Policy error % | Missed positives |
| --- | --- | --- | --- | --- | --- |
| Q2:delay_0 | persistence decision stable | 168 / 155 | 46.80 | 0.00 | 47 |
| Q2:delay_0 | ridge decision stable | 155 / 141 | 43.18 | 0.00 | 55 |
| Q2:delay_0 | persistence recovery | 168 / 155 | 46.80 | 0.00 | 47 |
| Q3:delay_0 | persistence decision stable | 456 / 425 | 55.07 | 0.24 | 122 |
| Q3:delay_0 | ridge decision stable | 385 / 335 | 46.50 | 0.30 | 112 |
| Q3:delay_0 | persistence recovery | 456 / 425 | 55.07 | 0.24 | 122 |
| Q4:delay_0 | persistence decision stable | 4 / 1 | 0.78 | 0.00 | 0 |
| Q4:delay_0 | ridge decision stable | 4 / 1 | 0.78 | 0.00 | 0 |
| Q4:delay_0 | persistence recovery | 4 / 1 | 0.78 | 0.00 | 0 |
| Q2:delay_1 | persistence decision stable | 94 / 86 | 26.18 | 0.00 | 102 |
| Q2:delay_1 | ridge decision stable | 123 / 110 | 34.26 | 0.00 | 82 |
| Q2:delay_1 | persistence recovery | 166 / 156 | 46.24 | 0.00 | 46 |
| Q3:delay_1 | persistence decision stable | 283 / 267 | 34.18 | 0.00 | 203 |
| Q3:delay_1 | ridge decision stable | 342 / 284 | 41.30 | 0.35 | 147 |
| Q3:delay_1 | persistence recovery | 450 / 426 | 54.35 | 0.23 | 121 |
| Q4:delay_1 | persistence decision stable | 2 / 0 | 0.39 | Undefined | 1 |
| Q4:delay_1 | ridge decision stable | 4 / 1 | 0.78 | 0.00 | 0 |
| Q4:delay_1 | persistence recovery | 4 / 1 | 0.78 | 0.00 | 0 |
| Q2:delay_3 | persistence decision stable | 57 / 50 | 15.88 | 2.00 | 136 |
| Q2:delay_3 | ridge decision stable | 95 / 84 | 26.46 | 0.00 | 105 |
| Q2:delay_3 | persistence recovery | 169 / 157 | 47.08 | 0.64 | 46 |
| Q3:delay_3 | persistence decision stable | 145 / 137 | 17.51 | 1.46 | 280 |
| Q3:delay_3 | ridge decision stable | 334 / 252 | 40.34 | 0.79 | 170 |
| Q3:delay_3 | persistence recovery | 450 / 425 | 54.35 | 0.71 | 123 |
| Q4:delay_3 | persistence decision stable | 2 / 0 | 0.39 | Undefined | 1 |
| Q4:delay_3 | ridge decision stable | 7 / 1 | 1.37 | 0.00 | 0 |
| Q4:delay_3 | persistence recovery | 4 / 1 | 0.78 | 0.00 | 0 |

Calendar quarters are source-season segments, not independent seasons or farms. Positive-reference counts vary by quarter; full counts are retained in report.json.

## References

[1] Allen RG, Pereira LS, Raes D, Smith M. Crop evapotranspiration: Guidelines for computing crop water requirements. FAO Irrigation and Drainage Paper 56. Rome: Food and Agriculture Organization. 1998. https://www.fao.org/4/x0490e/x0490e00.htm

[2] Anapalli SS, Ahuja LR, Gowda PH, Ma L, Marek G, Evett SR, et al. Simulation of crop evapotranspiration and crop coefficients with data in weighing lysimeters. Agricultural Water Management. 2016;177:274-283. https://doi.org/10.1016/j.agwat.2016.08.009

[3] Abendroth LJ, Herzmann DE, Chighladze G, Kladivko EJ, Helmers MJ, Bowling L, et al. Sustainable Corn CAP Research Data (USDA-NIFA Award No. 2011-68002-30190). National Agricultural Library - ARS - USDA. 2016. https://doi.org/10.15482/USDA.ADC/1411953

[4] di Scala DL, de Boer MHT. Harvesting Trust Indicators: A Method for Evaluating Trustworthiness of RAG-Driven Advice. Frontiers in Artificial Intelligence and Applications. 2026. https://doi.org/10.3233/FAIA260518

[5] Robertson S, Zaragoza H. The Probabilistic Relevance Framework: BM25 and Beyond. Foundations and Trends® in Information Retrieval. 2009;3(4):333–389. https://doi.org/10.1561/1500000019

[6] Comas L, Trout T, Banks G, DeJonge K, Zhang H, Gleason S. USDA-ARS Colorado Maize Water Productivity Dataset 2012-2013. Ag Data Commons. 2018. https://doi.org/10.15482/USDA.ADC/1439968

[7] Trout T, Comas L, DeJonge K, Zhang H. USDA-ARS Colorado Sunflower Water Use and Productivity Dataset. Ag Data Commons. 2025. https://doi.org/10.15482/USDA.ADC/28586066.v2

[8] Evett S, Marek G, Copeland K, Howell TAS, Colaizzi P, Brauer D, et al. Soil Water Content Data for The Bushland, Texas Large Weighing Lysimeter Experiments. Ag Data Commons. 2022. https://doi.org/10.15482/USDA.ADC/1526332

[9] Evett S, Marek G, Copeland K, Howell TAS, Colaizzi P, Brauer D, et al. Evapotranspiration, Irrigation, Dew/frost - Water Balance Data for The Bushland, Texas Sunflower Datasets. Ag Data Commons. 2022. https://doi.org/10.15482/USDA.ADC/1528081

[10] Gasch CK, Brown DJ, Campbell CS, Cobos DR, Brooks ES, Chahal M, et al. A Field‐Scale Sensor Network Data Set for Monitoring and Modeling the Spatial and Temporal Variation of Soil Water Content in a Dryland Agricultural Field. Water Resources Research. 2017;53(12):10878-10887. https://doi.org/10.1002/2017WR021307

[11] Gasch C, Brown D. Data from: A field-scale sensor network data set for monitoring and modeling the spatial and temporal variation of soil moisture in a dryland agricultural field. Ag Data Commons. 2017. https://doi.org/10.15482/USDA.ADC/1349683