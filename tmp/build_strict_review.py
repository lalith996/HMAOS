from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path
out=Path('/Users/lalithmachavarapu/Downloads/hmaos/HMAOS_CEA_Strict_Peer_Review_2026.docx')
d=Document(); sec=d.sections[0]
sec.page_height=Inches(11.7); sec.page_width=Inches(8.3)
sec.top_margin=Inches(.68); sec.bottom_margin=Inches(.65); sec.left_margin=Inches(.78); sec.right_margin=Inches(.78)
for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','Heading 3']:
 s=d.styles[name]; s.font.name='Calibri'; s.font.color.rgb=RGBColor(0,0,0)
s=d.styles['Normal']; s.font.size=Pt(11); s.paragraph_format.space_after=Pt(7); s.paragraph_format.line_spacing=1.08
for name,size in [('Title',22),('Heading 1',16),('Heading 2',12)]:
 d.styles[name].font.size=Pt(size); d.styles[name].font.bold=True
 d.styles[name].paragraph_format.space_before=Pt(9); d.styles[name].paragraph_format.space_after=Pt(6)
d.core_properties.title='HMAOS Twin Manuscript Peer Review'; d.core_properties.author=''; d.core_properties.subject='Independent simulated peer review for Computers and Electronics in Agriculture'
def p(t,bold=False):
 a=d.add_paragraph(); a.add_run(t).bold=bold; return a
def h(t): d.add_heading(t,1)
def sub(t): d.add_heading(t,2)
def page(t):
 a=d.add_heading(t,1); a.paragraph_format.page_break_before=True
def comment(n,title,loc,body,request):
 sub(f'{n} {title}'); p('Location: '+loc,True); p(body); a=p('Required revision: '+request)
def table(headers,rows,widths=None):
 t=d.add_table(rows=1, cols=len(headers)); t.autofit=False
 for c,txt in zip(t.rows[0].cells,headers): c.text=txt
 for row in rows:
  for c,txt in zip(t.add_row().cells,row): c.text=txt
 for i,row in enumerate(t.rows):
  for j,c in enumerate(row.cells):
   if widths: c.width=Inches(widths[j])
   tcPr=c._tc.get_or_add_tcPr(); borders=OxmlElement('w:tcBorders')
   for tag in ['top','left','bottom','right']:
    z=OxmlElement('w:'+tag); z.set(qn('w:val'),'single'); z.set(qn('w:sz'),'4'); z.set(qn('w:color'),'D9D9D9'); borders.append(z)
   tcPr.append(borders)
   sh=OxmlElement('w:shd'); sh.set(qn('w:fill'),'E8E8E8' if i==0 else ('F7F7F7' if i%2==0 else 'FFFFFF')); tcPr.append(sh)
   mar=OxmlElement('w:tcMar')
   for tag in ['top','left','bottom','right']:
    z=OxmlElement('w:'+tag); z.set(qn('w:w'),'85'); z.set(qn('w:type'),'dxa'); mar.append(z)
   tcPr.append(mar)
   for a in c.paragraphs:
    a.paragraph_format.space_after=Pt(3); a.paragraph_format.line_spacing=1.0
    for r in a.runs: r.font.size=Pt(9); r.bold=(i==0)
   va=OxmlElement('w:vAlign'); va.set(qn('w:val'),'center'); tcPr.append(va)
  trPr=row._tr.get_or_add_trPr(); trPr.append(OxmlElement('w:cantSplit'))
 t.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
 return t
# Page 1
h0=d.add_paragraph('HMAOS Twin Manuscript Peer Review','Title')
p('Independent simulated reviewer report\nTarget journal  Computers and Electronics in Agriculture\nReview date  27 October 2026')
p('Manuscript reviewed',True)
p('HMAOS-Twin v3: A Provenance-Gated Hierarchical Multi-Agent and RAG-Guided Rollout Control System on a Coupled Multi-Zone Farm and Crop Digital Twin for Precision Organic Farming')
p('Recommendation  Reject in the present form',True)
p('This is an independent journal-style assessment, not an official journal decision or an appointed reviewer report. The recommendation concerns the submitted manuscript and the evidence it presents.')
sub('Confidential comments to the editor')
p('The topic falls within agricultural computing and simulation control, and the combination of resource-constrained lookahead, organic nitrogen dynamics, and candidate pruning could support a useful methods paper. However, the manuscript does not yet establish that its central numerical comparison solves the stated coupled control problem, that the claimed GenAI component is actually responsible for the results, or that the simulated agronomic response is externally credible. Material inconsistencies also prevent a stable interpretation of the experiment set.')
p('I recommend rejection rather than a routine major revision because resolving these concerns may require reformulating the controller evaluation, adding independent model validation, rebuilding the ablations, and rerunning the statistical analysis. A substantially redesigned study could merit consideration as a new submission. This recommendation is an assessment of evidential adequacy, not a finding of misconduct.')
sub('Comments to the authors')
p('The strongest features are the explicit separation of numerical feasibility from language reasoning, planted and resource-capped comparators, attention to simulator state restoration, and disclosure of negative diagnostic results. The simulation-only boundary is appropriately acknowledged in Section 8. Nevertheless, software verification and archive parsing do not validate the crop response or the decision benefit. The following major comments must be resolved before the reported improvements can support the paper’s conclusions.')
p('Priority: M1–M8 affect the main scientific claims; M9–M14 address essential measurement, robustness, efficiency, and reproducibility issues. Section and table references identify locations in the supplied DOCX; line numbers are not assigned.')
# Page 2
page('Major comments on physical validity')
comment('M1','Independent agricultural validation is missing','Sections 3, 4, 7.6 and 8',
'The controller and its evaluation environment share the same PCSE model. Senegalese soil and amendment records, Dutch weather, and WUR cultivar parameters are assembled into a virtual farm without demonstrating that this combined parameterization predicts observed potato growth, water status, or nitrogen dynamics. The 576 archived plot harvests are listed but no observed-versus-predicted yield comparison is reported. Sensor gate replay evaluates a different task. These are empirical inputs and diagnostics, not validation of the coupled crop management system. Numerical closure and 130 passing tests address implementation properties, not model realism.',
'Provide an explicit parameter provenance map, separate calibration and validation data, and observed-versus-predicted results for yield and at least water and nitrogen states or fluxes, with bias, error, uncertainty and sample sizes. Where observations cannot support the coupled configuration, frame it as a hypothetical simulation benchmark and test model mismatch with an independently parameterized evaluation environment. Field actuation is not a universal requirement for a simulation methods paper, but the present claims need independent empirical support.')
comment('M2','The lateral transport equation is not established as Darcy flow','Section 4.3 and Figures 1 and 2',
'The displayed transfer rule uses moisture excess, receiving-zone capacity, an unspecified coefficient κ_lat, slope factor s_p, and layer thickness. It does not explicitly use the hydraulic head gradient, inter-zone distance or conductivity at the interface. Calling it Darcy-advective hillslope coupling is therefore not justified by the equation shown. A farm-wide zero residual proves that transfers cancel, not that their magnitude or direction is physically correct. Sequential Z1→Z4 updates could also introduce update-order effects.',
'Derive and dimension the coupling law, define κ_lat and s_p, specify geometry, boundary conditions, time step, saturation limits, nitrate transport assumptions and the order of operations. Explain whether it is a calibrated reduced-order approximation or a Darcy discretization. Test unequal zone areas, steep gradients, dry and saturated limits, reversed update order, and time-step sensitivity. Show scientifically interpretable outcomes for the lateral-coupling ablation, whose four episodes are counted but not adequately reported.')
# Page 3
page('Major comments on the optimization claim')
comment('M3','Zone-wise rollout gains may not represent the coupled farm objective','Algorithms 1 and 2 and Section 5.1',
'Algorithm 1 evaluates an individual zone engine E_p and returns ΔU_p,s(a_p); Algorithm 2 maximizes the worst-case sum of these local gains. Yet the paper’s defining physical feature is lateral transfer between zones, so the effect of an action in one zone generally depends on actions in other zones. Additive local counterfactuals need not equal the utility of the jointly executed plan. Enumeration of the Cartesian product is exact for the stated surrogate objective, but that does not establish exact optimization of the coupled farm dynamics.',
'Specify whether every candidate rollout advances all four engines and their transport links. Derive the separability assumption or explicitly identify the approximation. At matched farm checkpoints, compare the summed local surrogate against fully coupled joint rollouts, including action interactions and rank reversals. If necessary, rerank shortlisted joint plans using the coupled simulator. Qualify all exactness claims by the objective and search space to which they apply.')
comment('M4','The exhaustive comparator is not a demonstrated upper bound','Sections 5.1, 6 and 7.1',
'Flat-MPC-Exhaustive enumerates a discrete one-step action menu under a short horizon and selected scenarios. That does not make it a seasonal optimum or a perfect-information oracle. The explanation that HMAOS avoids late amendments through a senescence guard also raises a fairness question: does the exhaustive comparator receive the same guard, action constraints, terminal utility and shadow pricing? If it does not, the comparison changes more than candidate width. A larger search space guarantees a weakly better value only for the same objective at the same state; it does not guarantee a better realized closed-loop seasonal outcome.',
'Rename the comparator as exhaustive search over the specified menu unless a stronger bound is proved. Publish the common objective and feasibility contract for each controller. Compare at identical checkpoints as well as along separate policy trajectories. Include an exhaustive controller with all HMAOS guards and scoring rules, changing only pruning width. Distinguish optimality within a local surrogate, horizon-limited performance, and realized seasonal utility.')
# Page 4
page('Major comments on AI and causal attribution')
comment('M5','The GenAI contribution is not operationally specified','Table 3, Section 5.1 and Sections 6 and 7.3',
'The main controller is described as BM25 retrieval plus context-interaction scoring or synergy, but the manuscript does not give the language model, prompt, decoding settings, output schema, call frequency or inference records for the primary benchmark. The qwen2.5:3b model is identified for a separate single-plot probe; that does not identify the implementation used in the main experiment. A deterministic scoring function is not evidence of generative reasoning. Likewise, eighteen named software roles do not by themselves demonstrate a multi-agent contribution.',
'State exactly which primary-benchmark decisions invoke a generative model. Supply prompts, model and tokenizer identifiers, decoding parameters, retries, malformed-output handling, seeds and representative execution traces. If the primary proposer is a heuristic, describe and name it accordingly. Define the agents’ information, autonomy and interactions; compare the hierarchy with a centralized implementation of the same algorithm before attributing improvement to multi-agent organization.')
comment('M6','The ablations do not isolate the claimed components','Section 7.3 and Figure 6',
'The deterministic proposer differs in cross-factor synergy as well as any alleged language-model contribution. Flat-Greedy-K24 removes maximin coordination and reservoir shadow pricing together. Removing a ten-passage corpus may also remove the only encoded rule preventing high-C:N amendment selection. The large NoRAG performance collapse therefore does not isolate a general benefit of retrieval. The phrase “exact marginal effect” is stronger than this design supports.',
'Add a deterministic interaction scorer with the same agronomic knowledge, full-corpus access without retrieval, shuffled or irrelevant retrieval controls, and a no-retrieval scorer with identical hard guards. Separate coordination from shadow pricing in a factorial comparison. Compare language-model and deterministic proposers using identical inputs, scoring opportunity and compute accounting. Report retrieval queries, passages, ranking settings, tie-breaking and citation accuracy. Establish that the corpus and interaction rules were frozen before the held-out evaluation, and limit attribution to the components actually isolated.')
# Page 5
page('Major comments on statistical evidence')
comment('M7','The experimental unit and uncertainty model are unclear','Sections 6, 7.1, 7.2 and 7.5 and Tables 4 to 8',
'There are only two observed weather years; each year is transformed into three regimes and three stochastic realizations. Four coupled zones are not independent replicates, and perturbations of one weather history do not create independent site-years. The manuscript reports paired tests and confidence intervals without sufficient detail on the pairing, resampling unit, perturbation generator or variance calculation. Pooled development and test results are emphasized in the abstract. Repeated comparisons and selection of m=2 also need an explicit analysis plan.',
'Release episode-level paired outcomes and identify the farm-season realization as the primary paired unit while acknowledging its dependence on the parent year. Explain CI construction and the paired effect size definition. Report held-out estimates separately, inspect paired differences and outliers, address multiplicity, and use appropriate paired resampling or a justified hierarchical analysis. With only two parent years, do not imply that clustering alone establishes broad generalization; add independent years or sites. Document all tuning decisions before test access.')
comment('M8','Nonsignificance is not equivalence and regret is undefined','Abstract, Sections 7.1 and 7.5 and Tables 4, 5 and 8',
'The paired p-value 0.8848 tests a zero mean difference; it does not establish equivalence or noninferiority to exhaustive MPC. The ratio 10339.4/10352.1 = 99.88% is descriptive. Table 4 reports mean utility shortfall of 12.7 but paired regret of 157.5, so regret evidently has another definition. In Table 8, m=3 has lower seasonal utility than m=2 but slightly lower regret, further showing that the two measures are distinct.',
'Provide a prespecified, agronomically meaningful equivalence or noninferiority margin, paired difference confidence interval and suitable test if retaining an equivalence claim. Otherwise report only the estimate and uncertainty. Define constrained-decision regret mathematically, including reference state, horizon, scenario, clipping of negative differences, temporal aggregation and units. Clarify whether it is a common-checkpoint decision gap, clipped seasonal shortfall or another quantity, and show a worked example. A difference in mean seasonal utility cannot automatically be interpreted as decision regret.')
# Page 6
page('Major comments on nitrogen and utility')
comment('M9','The environmental endpoints cannot be reconstructed','Section 6 and Tables 4 and 6',
'Organic NUE, available NUE and unassimilated post-harvest surplus are not given explicit operational definitions. For HMAOS-Full, Table 6 reports 48.28 kg/ha organic N added, 29.92 mineral N added, 6.77 deposition and 38.61 net mineralization, with uptake of 88.69. These numbers do not by themselves identify the denominator underlying the reported 90.3% NUE. Mineralization is an internal transfer, so adding it to external inputs without defining the accounting boundary would double count nitrogen. Crop total uptake also differs from N exported in harvested tubers.',
'Define each endpoint with units, time window, depth and source variables. Distinguish added mineral N carried in organic amendments from synthetic fertilizer. Separate crop uptake, harvested N, initial mineral pools, residual mineral N, organic N retained, leaching and denitrification. Report a complete opening-to-closing N ledger and the unfertilized reference needed if fertilizer recovery efficiency is claimed. Show multi-season outcomes or discuss soil mining. Explain how residual N differs from N surplus and why sub-root nitrate is treated as loss or stock.')
comment('M10','The accounting and utility need dimensional clarification','Sections 4.2, 6 and 7.4',
'ORGMATBAL, CORGBAL, NORGBAL, NH4BAL and NO3BAL do not all measure nitrogen: organic matter and carbon balances have their own material units. A single “kg N ha−1” maximum across all five is therefore not interpretable as written. The composite utility subtracts nitrogen quantities, irrigation and an undefined N_split term from dry matter yield using unexplained coefficients. The comparison with exhaustive MPC is sensitive to these choices: HMAOS has lower raw yield and a near-equal weighted utility.',
'Report separate residuals with the correct material units and reference magnitudes, and a whole-farm ledger including lateral transfers. Define every utility term, coefficient and unit, including the dimensions of the water shadow price. Justify penalty weights independently of the test results. Present yield, actual leaching, denitrification, residual N and water use separately, then test whether controller ranking survives plausible weight changes. Verify the displayed SNOMIN response equations against the pinned implementation and supply the complete temperature and moisture response functions used.')
# Page 7
page('Major comments on robustness and efficiency')
comment('M11','The uncertainty ensemble is too narrow to justify robustness','Algorithm 1 and Sections 3 and 6',
'Algorithm 1 aligns low, median and high C:N quantiles with fixed rain and temperature changes in only three joint scenarios. This imposes dependence between amendment chemistry and weather without justification and misses combinations such as high-C:N material with warm drought. A C:N quantile is not a measured mineralization-rate quantile; decomposition also depends on material age, composition and other parameters. Pooling heterogeneous assays does not establish uncertainty for a particular batch. The causal forecast construction from a trailing ten-day window is also underspecified.',
'Document assay selection, material grouping, quantile interpolation, dry-matter basis and uncertainty for the small n=9 and n=15 groups. Describe how daily future weather is generated without access to realized forcing. Stress-test cross-combinations, out-of-ensemble weather, hydraulic and crop parameter errors, uncertain amendment age and observation noise. Separate shared aleatoric scenarios from parameter uncertainty and report worst-case performance and failure frequency on scenarios not used by the planner.')
comment('M12','Compute savings exclude material work and counts need reconciliation','Algorithm 1, Section 5.1 and Table 8',
'The reported 24 versus 72 weekly calls count active candidates only. Algorithm 1 also runs one no-action baseline for each of four zones and three scenarios: twelve additional rollouts per epoch unless legitimately reused. Thus, absent reuse, the corresponding counts are 36 versus 84, a 57.1% total-call reduction rather than 66.7%. This is an accounting illustration, not a reconstructed seasonal total. Joint search, snapshot copying, retrieval and model inference costs are also absent from the headline. The 420/1260 seasonal totals differ from the 432/1296 values in the width sweep.',
'Report active and baseline simulator calls, simulated zone-days, coupled-farm calls, executed decision epochs, caching and early termination separately. Reconcile all seasonal totals with logs. Give CPU, RAM, operating system, concurrency, warm-up, repeat counts, variability and total wall time including inference. Explain whether ten seconds covers a full season or only one stage. Call m=2 an empirical trade-off for the tested settings; four sampled widths do not analytically prove a Pareto knee or scaling behavior.')
# Page 8
page('Major comments on safety and reproducibility')
comment('M13','Sensor rejection is not sufficient evidence of safe useful control','Section 7.6 and Table 9',
'The gate reports 0.17% error on 581 scored Flanders decisions, whereas the archive has 877 matched targets. Coverage and the selection of accepted cases must accompany conditional error. Cook Farm excludes or flags 20,407 of 20,580 rows, leaving only 173 unflagged rows if that reported total is a unique union. Flatline and missing flags overlap or use different denominators, which is not explained. Rejecting almost all inputs can yield zero unsafe issuances while making the controller operationally unavailable. A QC flag is not independent ground truth that a measurement is corrupted.',
'Report a denominator flow for every archive, overlapping flags, accepted coverage, reference action labels, uncertainty and performance on identical accepted cases. Show risk versus coverage and a fully specified abstention fallback. Test prolonged loss of observations in closed loop and its effects on irrigation, yield and constraint compliance. Prove that delayed records were available at their simulated retrieval time. Scope organic compliance to the tested material allowlist unless a named certification standard and all relevant conditions are explicitly evaluated.')
comment('M14','Reproducibility claims need an inspectable research release','Section 8 and manuscript end matter',
'An internal JSON path and reproduction shell script do not identify a public, immutable release. The PCSE notebook commit in Reference 16 is not itself an archive of the HMAOS implementation. A checkpoint algorithm that deep-copies Python objects needs evidence that restored object identities, random state, event handlers, kiosk contents and dynamically created amendment cohorts remain consistent. Numerical drift below a tolerance is not necessarily bit-for-bit equality. Passing tests cannot substitute for releasing test scope and actual artifacts.',
'Provide an archived repository or supplement with a version identifier, environment lock, licensed data manifests and checksums, parameter files, corpus, prompts, raw episode and decision logs, statistical scripts and figure generators. Separate tests of restore equality, candidate-order invariance, cross-scenario isolation and no-future-weather access from model validation. State which tests establish exact byte equality and which establish numerical tolerance. Include data and code availability, funding, competing interests, author contributions and any applicable AI-use disclosure in submission-ready end matter.')
# Page 9
page('Internal inconsistencies and presentation')
p('These inconsistencies must be resolved against one frozen result release. They are reporting defects; they do not by themselves establish which underlying result is correct.')
table(['Location','Problem requiring correction'],[
('Title and abstract versus Sections 8–9','v3 becomes v4; 166 farm episodes and 664 zone-seasons become 253 and 1,012. Supply a study inventory that reconciles all experiments without double counting.'),
('Abstract and Section 3 versus Section 7.6','n=40 C:N assays include 16 sludge samples; only 24 belong to the two permitted amendment groups. State the actual per-material sample size used in each scenario.'),
('Sections 3 and 4.2 and Table 9','Poultry median C:N is 10.38 versus 10.30; digestate is 18.15 versus 18.20; sludge is 10.44 versus 8.52. The sludge difference is not rounding.'),
('Table 3 versus Algorithm 1','YieldPredictor uses a 14-day horizon while Algorithm 1 uses 7 days. Weather history is 7 days in Table 3 versus 10 days in Algorithm 1.'),
('Section 7.3 and captions','Table 6 is invoked for architectural ablation, but contains nitrogen fluxes. References to Algorithm 3 do not identify a supplied third algorithm.'),
('Table 5 and Section 7.2','The text promises individual-regime results, but Table 5 lists year partitions. Fixed-Organic-Schedule is omitted from the year breakdown.'),
('Abstract and conclusion','The 66.6% surplus reduction uses exhaustive MPC as comparator; 65.2% uses Gated-Capped-Rule. Name each comparator explicitly.'),
('Table 9 and Figure 9','The direct-LLM probe reports 11/17 threshold disagreements in Table 9 but 12 in the figure caption. Define and reconcile disagreements versus blocked actions.')
],[1.7,4.9])
sub('Minor comments')
for t in [
'1. Shorten the title around the demonstrated computational contribution. Remove development-version and journal-readiness language such as “Q1 journal validation,” “eliminate every confounding artifact,” and “resolves ... toy equations.” Cite scientific evidence rather than the journal’s scope page for methodological claims.',
'2. Give the exact material mass and mineral/organic N content of every action, execution timing, sowing versus emergence convention, and harvest termination rule. Define all abbreviations and distinguish SD from 95% CI everywhere.',
'3. Replace “polyculture” with “spatially distributed potato cultivars” unless interspecies or within-zone interaction is modelled. Four cultivar assignments within the same environment do not establish transfer to other crop species.',
'4. Check the soil texture names against the declared classification system and the reported sand, silt and clay fractions. Supply complete layer-specific hydraulic parameters, bulk densities and the method used to infer them.',
'5. Report p-values as bounds or meaningful precision, never 0.0000. Provide uncertainty and replication for the sensitivity sweep and disclose all tested reservoir levels, including the 78 mm setting absent from Table 8.'
]: p(t)
# Page 10
page('Required evidence before resubmission')
p('A credible resubmission must establish the following, in this order. Textual cleanup alone will not resolve the recommendation.')
for t in [
'1. Freeze the study definition. Reconcile the version, experiment inventory, amendment quantiles, horizons and result tables from one auditable release.',
'2. Establish model credibility. Validate the agricultural response independently and characterize the lateral coupling approximation, or narrow the study to a hypothetical controller benchmark with a meaningful model-mismatch evaluation.',
'3. Establish optimization validity. Compare local surrogate gains with fully coupled joint rollouts and rebuild the exhaustive comparator under the identical objective, guards and information.',
'4. Establish component attribution. Identify the actual primary-benchmark model or heuristic and run knowledge-matched and interaction-matched ablations.',
'5. Rebuild the analysis. Define metrics and regret, report complete nitrogen accounting, correct the experimental unit and CIs, and replace equivalence assertions with a justified analysis.',
'6. Establish practical limits. Account for total runtime, expand uncertainty tests, and show the cost of gate abstention. Publish the code, data manifest and raw results.'
]: p(t)
sub('Publisher and literature checks')
p('The publisher emphasizes innovation in agricultural computing and explicitly includes simulation modelling [R1]. This supports assessing the computational advance on its merits; it does not justify treating public archive parsing as validation of the proposed controller. The following verified records support specific corrections and literature requests.')
for t in [
'[R1] Elsevier. Computers and Electronics in Agriculture journal description and scope. https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699',
'[R2] Baja H, Kallenberg MGJ, Berghuijs HNC, Athanasiadis IN. Adaptive fertilizer management for optimizing nitrogen use efficiency with constrained reinforcement learning. Computers and Electronics in Agriculture 237 (2025), 110554. https://doi.org/10.1016/j.compag.2025.110554. Discuss this closely related constrained nitrogen-management study; a baseline may be adapted if technically comparable.',
'[R3] Kallenberg et al. Interoperable agricultural digital twins with reinforcement learning intelligence. Smart Agricultural Technology 12 (2025), 101412. https://doi.org/10.1016/j.atech.2025.101412. Reference 12 gives volume 10 and incorrect author initials; the publisher and WUR record give volume 12.',
'[R4] Puig F et al. AquaCrop-IoT. Computers and Electronics in Agriculture 235 (2025), 110372. https://doi.org/10.1016/j.compag.2025.110372. Correct “V. Puig” and volume 230 in Reference 13.',
'[R5] Wang D et al. Enhancing crop growth forecasting by incorporating estimated uncertainties for time-series hyperspectral data and crop model GECROS simulations into Ensemble Kalman Filter. Computers and Electronics in Agriculture 239 (2025), 111057. https://doi.org/10.1016/j.compag.2025.111057. Correct the author initial, full title and volume in Reference 14.',
'[R6] Chen H et al. Agricultural autonomous decision-making system “Fuxi Brain” based on generative large model fusion internet of things. Computers and Electronics in Agriculture 244 (2026), 111454. https://doi.org/10.1016/j.compag.2026.111454. Correct the lead-author initial and volume 240 in Reference 11.'
]:
 a=p(t); a.paragraph_format.space_after=Pt(5)
 for r in a.runs: r.font.size=Pt(9)
p('Verify every comparison in Table 1 against the original methods and validation sections. In particular, the Section 2 introduction incorrectly groups all listed systems as appearing in CEA or Smart Agricultural Technology, although Reference 10 identifies Smart Agriculture. Unsupported negative descriptions of prior studies should be removed or supported precisely.')
# Page numbering
foot=sec.footer.paragraphs[0]; foot.alignment=2
r=foot.add_run('Independent peer review  |  '); r.font.size=Pt(9)
f=OxmlElement('w:fldSimple'); f.set(qn('w:instr'),'PAGE'); foot._p.append(f)
for el in d.styles.element.xpath('.//w:pBdr'):
 el.getparent().remove(el)
for el in d.element.xpath('.//w:pBdr'):
 el.getparent().remove(el)
d.save(out); print(out)
