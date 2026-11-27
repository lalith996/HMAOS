from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path
out=Path('/Users/lalithmachavarapu/Downloads/hmaos/HMAOS_CEA_Revised_PDF_Peer_Review_2026.docx')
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
d.add_paragraph('HMAOS Twin Revised Manuscript Review','Title')
p('Independent simulated peer reviewer report\nTarget journal  Computers and Electronics in Agriculture\nManuscript version  32 page PDF dated 27 October 2026')
p('Manuscript title',True)
p('Provenance-Gated Agronomic Retrieval and Checkpointed Maximin Rollout Control for Multi-Zone Organic Crop–Soil Digital Twins')
p('Recommendation  Reject in the present form',True)
p('This independent assessment follows a journal referee format. It is not an official journal decision. All page references below refer to the supplied 32-page PDF, not the earlier manuscript version.')
sub('Confidential comments to the editor')
p('The revised submission makes substantial improvements: it identifies the primary proposer as deterministic, adds guarded and knowledge-related comparisons, separates active and total simulator calls, defines nitrogen endpoints and regret, introduces additional station years, and reports empirical validation and sensor fallback experiments. These changes deserve credit. The earlier objections should not simply be repeated as though the additions were absent.')
p('Nevertheless, the revision is not scientifically auditable in its present form. The new validation does not establish which prediction model was actually tested, the displayed nitrate transport law contains an apparent factor-of-ten unit inconsistency, and the rollout accounting contradicts its stated decision schedule. Nitrogen recovery, paired comparisons and the noninferiority calculation also contain material inconsistencies. These issues affect the central performance and efficiency claims. I recommend rejection, with reconsideration only after a rebuilt, independently checkable result release.')
sub('Comments to the authors')
p('The most promising contribution is a retrieval-informed, budget-limited mechanistic controller. The title now better reflects that contribution. The main weaknesses concern the connection between evidence and claims, rather than a lack of experiments. Additional experiment labels and small p-values do not resolve an unclear validation model or mixed reference populations. The fourteen major comments below identify the evidence needed to make the study assessable.')
p('Assessment scope: manuscript equations, reported numbers, figures, experimental design and traceability. Numerical examples below check the printed definitions; they do not establish what an unreleased implementation actually executed. Apparent errors should be resolved against the executable source and raw outputs before interpreting any corrected result.')
page('Major comments on the claimed validation')
comment('R1','Identify the model that produced the validation predictions','Page 5, Section 3 and Figure 1',
'The new out-of-sample metrics are a substantive addition, but the stated calibration of “species baseline potential yields and OWP response coefficients” does not identify a WOFOST–SNOMIN simulation procedure. No calibration objective, parameter bounds, crop-specific files, initialization, management reconstruction or independent prediction pipeline is specified. A fitted treatment-response model can predict harvests without validating the mechanistic water and nitrogen equations. Figure 1a displays crop–treatment groups while the text claims 294 plot-level predictions; pooled R² may be driven by differences among crop species. The ET figure also distinguishes calibration and test lysimeters, which needs explicit treatment.',
'Provide equations and executable settings for the exact validation model, all fitted parameters, odd/even-cycle plot identifiers, treatment histories, and plot-level predictions. State whether Figure 1a contains group means or individual plots. Report within-species and within-treatment errors, uncertainty, simple group-mean baselines and dependence across repeated plots. For Bushland, identify the actual dataset files, lysimeters, crop, date ranges, aggregation and calibration procedure; show daily paired ET trajectories and residuals. Restrict the validation claim to the variables and configuration actually tested.')
comment('R2','A conservative exchange rule is not yet validated hillslope hydrology','Pages 6–9, Section 4.3 and Experiment E2',
'Synchronous updates and arbitrary-area accounting address real implementation issues. However, the new law remains a donor moisture threshold and receiver capacity rule scaled by κ_lat and slope. No hydraulic head, transmissivity or Boussinesq derivation is shown, despite the label “calibrated reduced-order kinematic Boussinesq.” The calibration data and criterion for κ_lat = 0.08 d−1 are absent. Order invariance and conservation do not validate the physical magnitude of transfer. Free toe-slope drainage is stated but its outlet flux is not defined in the displayed equations.',
'Derive the reduced model and its approximation conditions, or use a more limited empirical-exchange description. Specify the reference slope, interface geometry, outlet boundary, donor/receiver limits and calibration uncertainty. Validate lateral transfer against measurements or an independently implemented reference solver. Report whole-farm water and nitrate fluxes including outlet export; explain how that export enters the environmental objective.')
page('Major comments on units and compute accounting')
comment('R3','The printed nitrate transfer law appears to be ten times too large','Page 9, lateral water and nitrate equations',
'Layer thickness d_l is defined in centimetres on page 6. Accordingly, donor water volume is 100 A_p θ_p,l d_l cubic metres, with area in hectares. The water-transfer equation uses that factor 100. The nitrate equation instead divides transfer volume by 10 A_p θ_p,l d_l. With the printed units, its donor-water denominator is smaller by ten. Balanced subtraction and addition can conserve farm nitrate mass while moving an incorrect amount between zones, so the reported residual cannot exclude this error.',
'Reconcile all units with the actual code. For illustration, A=1 ha, d=25 cm and θ=0.20 give 500 m³ of donor water. A 5 m³ transfer moves 1% of water. With 10 kg N/ha donor nitrate and mobile fraction 0.85, consistent advection transfers 0.085 kg N; the printed denominator gives 0.85 kg N. Add this isolated dimensional test, donor nonnegativity checks and outlet tests. If this is a typesetting error, demonstrate the correct executable law; if implemented, rerun all affected benchmarks.')
comment('R4','The new simulator call totals contradict the schedule','Page 14, Section 6 and Tables 6, 9 and 13',
'The manuscript states 15 active decision epochs, 24 HMAOS active calls per epoch and 12 baseline calls per epoch, yet reports 420 active and 180 baseline calls. Fifteen times 24 is 360; fifteen times 72 is 1,080, not 1,260. Under those stated assumptions, totals would be 540 and 1,260, not 600 and 1,440. Variable menus could explain nonmultiples, but then the fixed per-epoch calculation is not the executed accounting. Several E6 arms also use 210 baseline calls, unlike the 180-call reference. Width-sweep runtimes disagree between prose and Table 13.',
'Generate a per-epoch call ledger with no-action baselines, eligible actions, scenarios, zone counts, coupled evaluations, cache hits and skipped decisions. Distinguish variable episode averages from fixed counts. Recalculate compute reduction and simulated zone-days from that ledger. Provide repeated end-to-end timing with an exact processor, runtime configuration and variability. Do not infer a universal speedup from active-candidate counts alone.')
page('Major comments on statistical inference')
comment('R5','Recalculate and correctly name the TOST analysis','Page 16, Section 7.1 and abstract',
'The reported difference −12.67, SE 87.39 and margin 250 imply a lower-bound test statistic (250−12.67)/87.39 = 2.7158. For 18 independent paired observations and a paired t procedure, df=17 gives a one-sided p approximately 0.00734, not 0.0033. The latter is approximately a normal-tail calculation. The printed 90% interval is consistent with a t critical value, so the interval and p-value appear to mix inferential distributions. TOST evaluates equivalence within two bounds, whereas noninferiority requires one prespecified bound. Also, 250 is about 2.42% of 10,352.1, not exactly 2.5%.',
'Publish both one-sided statistics, degrees of freedom, exact p-values, confidence interval construction and the prespecified scientific rationale for the margin. Distinguish equivalence from noninferiority and state when the margin was selected. The arithmetic correction alone would not remove significance at 0.05 under the stated paired-t assumptions; it does require correcting the result. The dependence and reference-policy concerns in R6 and R9 must also be addressed before claiming established equivalence.')
comment('R6','Use matched samples and preserve a credible test boundary','Pages 4, 15–21, Tables 2 and 6–9',
'The nine Colorado station years improve temporal testing, but constitute observed weather transfer on a constructed soil–crop farm, not validation at nine physical farms. The Vredepeel primary analysis still pools two years and dependent perturbations. E6 has one seed across six regimes, while its HMAOS reference row repeats the 18-episode E1 result. The centralized arm reports different means yet d=0 and p=1; coupled reranking’s stated difference −37.1 does not equal 10,270.7−10,339.4 = −68.7. These suggest unmatched populations or mislabeled summaries. After repeated development against the 2020 results, “untouched” test status also requires provenance.',
'Report matched HMAOS reference outcomes separately for every experiment, with episode IDs, sample sizes, paired differences and analysis code. Explain reuse of reference runs versus newly counted episodes. Treat farm episodes, parent weather years, regimes and seeds distinctly; document CI and multiplicity procedures. Freeze tuning before a genuinely independent final evaluation. Describe E9 as cross-weather-site simulation transfer unless soils and crop states are locally validated.')
page('Major comments on nitrogen endpoints')
comment('R7','The recovery efficiency calculation cannot yield the claimed result','Page 14, Table 9 on pages 20–21 and Table 10 on page 23',
'The explicit ANRE example uses U_N,0 = 49.07 kg N/ha, HMAOS uptake 88.69, and fertilizer inputs 48.28+29.92 = 78.20. Its printed formula gives (88.69−49.07)/78.20 × 100 = 50.66%, not 77.6%. Table 9 instead lists unamended uptake 28.1, which gives approximately 77.48% when combined with those HMAOS inputs. These values may come from different sample sets, but they cannot be interchanged. The coupled-rerank and centralized rows also have nearly identical uptake and surplus but ANRE values 50.2% and 77.0%, requiring disclosure of their denominators.',
'Recalculate ANRE episode by episode using a matched unamended counterfactual, with identical initial conditions, weather and a clearly defined irrigation policy. Publish each numerator and denominator before averaging. Distinguish mean of episode ratios from ratio of aggregate means. Explain whether irrigation differs in the unamended control and therefore confounds the fertilizer effect. Correct the abstract and all tables only after the accounting is reconciled.')
comment('R8','The new definitions still overstate nitrogen and environmental meaning','Pages 14 and 22–24, Section 6 and Tables 10–11',
'N_surplus now combines cumulative nitrate export, nitrate remaining at 60–120 cm, and root-zone mineral N only above an assumed 28 kg/ha threshold. This is a custom loss-and-residual index, not a complete farm N surplus. The apparent NUE denominator includes a fixed 3.20 term and excludes other pools; it is not an independently established fraction of all available N. The claimed farm-gate balance subtracts total crop uptake rather than harvested export, while tuber N export is assigned as 0.78 times uptake. Table 10 still omits the opening and closing stocks, deposition, actual leaching and denitrification needed to reconstruct the ledger. Nominal utility in Table 11 also differs from Table 6.',
'Name the custom index transparently and justify the retention threshold and fixed term. Report actual N losses and stocks separately. Use simulated or measured organ-specific N for export, or identify and validate the fixed 0.78 approximation. Reconcile the full material ledger without counting internal mineralization as input. State whether weight sensitivity rescored fixed trajectories or reran each policy; explain why nominal rescoring fails to reproduce the main table.')
page('Major comments on controls and novelty')
comment('R9','The added comparators need reproducible and fair specifications','Pages 12, 16 and 20–21, Section 7.3 and Table 9',
'The guard-matched exhaustive arm is a useful addition, but the headline TOST still uses the original Flat-MPC-Exhaustive comparator rather than the new guard-matched one. The Constrained-RL baseline has no adequate training specification: architecture, optimizer, learning schedule, reward, constraint updates, training years, environment steps, seeds, checkpoint selection and adaptation to the joint action space are not given. Poor RL performance cannot establish that a model-free policy “cannot anticipate” nonlinear dynamics. Page 12 states that E1–E9 use a deterministic scorer, yet the primary comparator is called Unguarded-GenAI, leaving unclear whether any main-table arm actually invokes an LLM.',
'Identify the exact implementation and information available to every arm. Use the guard-matched reference for the principal pruning comparison and its inference. Release RL training curves, convergence checks, tuning effort, training compute and multiple trained seeds. If the GenAI comparator is heuristic, rename it; if model-driven, provide primary-experiment call traces and inference settings. Limit causal explanations to measured mechanisms.')
comment('R10','Separate retrieval selectivity from encoded expert knowledge','Pages 12 and 20–21, Algorithms 1–2 and Table 9',
'The deterministic proposer disclosure resolves the earlier ambiguity about the main controller. However, the key synergy bonus of +9, rank weights and senescence penalty are investigator-designed rules. Removing C:N knowledge or supplying irrelevant passages tests knowledge access as well as retrieval. Giving all ten rules without BM25 ranking can also alter the score scale and conflict resolution. Centralized equivalence, if established on matched runs, would support an implementation decomposition rather than an additional multi-agent performance mechanism.',
'Add a knowledge-matched static rule scorer with the same thresholds, interaction terms and penalty normalization but no online retrieval. Explain how passage text becomes entailment flags and action scores, and assess retrieval correctness. Compare full-corpus and ranked retrieval under a common normalization. Report sensitivity to the hand-tuned bonuses and knowledge-corpus changes. Frame novelty around the demonstrated retrieval–search trade-off; do not attribute gains to language reasoning or agent hierarchy that the controlled evidence does not isolate.')
page('Major comments on coupled and blackout evaluation')
comment('R11','Four checkpoints do not establish surrogate optimality','Page 13, Section 5.1 and Table 9',
'The matched-checkpoint diagnostic is progress, but “16 joint action plans evaluated across 4 mid-season checkpoints” is ambiguous about plans per checkpoint and represents a small subset of the 81 combinations in a 3×3×3×3 pruned menu, or 2,401 combinations in the full seven-option menu. High Pearson correlation of scores is insufficient to rule out consequential rank reversals. Reranking only the top two shortlisted plans cannot discover a good joint plan excluded by the additive surrogate. A nonsignificant closed-loop test is again not proof of negligible suboptimality.',
'Give exact sampled checkpoints, menus, scenario treatment, plan counts and paired score vectors. Enumerate all feasible joint plans at a representative set of states, emphasizing strong lateral flow, near ties and resource scarcity. Report top-k recall, rank errors, decision loss and uncertainty, not only score correlation. Define a meaningful error tolerance and assess it. State explicitly that finite optimization is exact for the surrogate menu, while performance under the coupled physical objective remains an empirical approximation.')
comment('R12','Perfect blackout performance may be a same-model artifact','Pages 13 and 27–29, Algorithm 3 and Experiment E8',
'The observer preserves exactly 100% of full-sensing utility across one to three weeks. If the internal twin and simulated plant have identical parameters, forcing and initial states, propagating the observer can reproduce the plant without soil sensors; this does not show resilience to real sensor loss. Algorithm 3 references a fixed trailing ten-day weather window even for a three-week blackout and does not describe the observer’s intervening action history. The replay gate’s very low conditional error still compares 581 accepted targets with baselines scored on all 877 targets.',
'Show that the observer does not access hidden plant states during blackout, and specify daily weather availability, applied actions, initialization, propagation and resynchronization. Cross blackout experiments with independent state errors, plant–model mismatch, weather measurement errors and uncertain amendment properties. Report state-estimation error, decision error and yield effects across timing and duration. Compare replay methods on identical accepted targets and provide a risk-versus-coverage curve and false-rejection analysis for flatline detection.')
page('Major comments on robustness and reproducibility')
comment('R13','Parameter perturbations do not establish structural robustness','Pages 9, 25 and 27–28, Algorithms 1–3 and E7–E9',
'The uncertainty scenarios still pair C:N quantiles with rain and temperature multipliers, omitting independent chemistry–weather combinations. E7 changes field capacity, conductivity, initial N and apparent organic matter age within the same model family; this is parameter mismatch, not necessarily structural mismatch. The statement that HMAOS outperforms guarded exhaustive MPC across all three mismatch regimes contradicts Table 14: under biogeochemical mismatch, utilities are 10,423.7 and 10,850.4, respectively. Under compound warm drought the difference is only +74.0, outside the stated +219.9 to +368.3 range.',
'Correct the narrative and publish all scenario-level outcomes. Distinguish parameter, observation and structural errors. Test chemistry–weather cross-combinations, extreme sequences, uncertain material age and alternative process formulations or independently implemented plant dynamics. Report failure rates and uncertainty across repeated perturbations, rather than treating a small set of single-seed stress cases as a guarantee of robust control.')
comment('R14','A release claim needs an accessible immutable research package','Page 30, Section 9 and manuscript end matter',
'Section 9 names local source files, output JSON and test logs, but supplies no public HMAOS repository URL, DOI, release tag or accessible supplement identifier. A reader cannot inspect the newly reported experiments from those paths. State drift below 10−12 remains a numerical-tolerance statement, even when test names include “bit_for_bit.” The main body also repeatedly says “To resolve Reviewer M...” and references R2 without a self-contained explanation, mixing the scientific manuscript with a response letter.',
'Provide an archived release with environment lock, data identifiers and checksums, complete calibration and training code, per-episode trajectories, matched statistical inputs and figure generation. Map every experiment ID and result table to raw output files. Separate exact serialized equality tests from numerical tolerance tests. Put reviewer responses in a separate response document. Add submission-ready data/code availability, funding, competing interests, author contributions and any applicable AI-use statement.')
page('Numerical and reporting corrections')
p('The following checks use the manuscript’s printed values. They identify corrections or explanations required before the revised results can be relied upon.')
table(['PDF location','Printed claim','Check or required explanation'],[
('Page 14','15 active epochs give 420 and 1,260 active calls','At 24 and 72 calls per epoch, products are 360 and 1,080. Explain variable action eligibility or correct counts.'),
('Pages 1 and 16','18.22 to 6.35 is a 61.3% reduction','The reduction is 65.15%, approximately 65.1% or 65.2% depending on unrounded values.'),
('Page 14','49.07 reference uptake supports 77.6% ANRE','The displayed uptake and fertilizer inputs give 50.66%. A 28.1 reference instead gives about 77.5%.'),
('Page 16','t=2.716 and p_TOST=0.0033','With 18 paired observations and df=17, the lower one-sided t-tail is approximately 0.00734.'),
('Page 20, Table 9','Centralized arm is equivalent with d=0 and p=1','Reported mean utility is 10,267.1 versus the listed reference 10,339.4. Provide the matched reference sample.'),
('Page 13','Coupled rerank difference is −37.1','The printed pooled means differ by −68.7. Identify which sample produces −37.1.'),
('Page 27, Table 14','All three mismatch cases favor HMAOS over guarded exhaustive MPC','Biogeochemical case favors guarded exhaustive MPC by 426.7. Warm-drought gain is 74.0.'),
('Pages 14 and 26','Width-sweep runtimes','Prose gives 14.85 and 28.90 s for m=3 and 6; Table 13 gives 13.2 and 16.6 s.'),
('Pages 15 and 24','Nominal utility is the same endpoint','HMAOS is 10,339.4 versus 10,350.6; exhaustive is 10,352.1 versus 10,367.4. Identify omitted terms or differing populations.'),
('Pages 6 and 7','All four profiles are USDA sandy loam','Z1 table says loamy sand; its stated silt+2×clay is 26.5%, below the manuscript’s own 30% sandy-loam criterion.'),
('Pages 10–11','Updated architecture matches algorithms','Table 4 retains a 7-day weather history, 14-day predictor input and GenAI proposer label; the main method uses a 10-day history, 7-day rollout and deterministic proposer.')
],[1.0,2.25,3.35])
p('These discrepancies do not establish misconduct or the behavior of the code. They establish that the manuscript does not yet provide one internally consistent result account. Correcting prose without tracing the underlying data would be inadequate.')
page('Minor comments and resubmission requirements')
sub('Minor comments')
for t in [
'1. Supply exact source records for Bushland Reference 21 and the Colorado GLY04 series, including dataset versions, weather variables, missing-data handling and daily aggregation. A generic data portal URL does not identify the validation inputs.',
'2. Correct Reference 12’s authors: the original paper lists Kallenberg, Baja, Ilić, Tomčić, Tošić and Athanasiadis, rather than Overweg and van Bree. Reference 13 omits García-Vila and changes the author order. Verify all bibliography metadata against original publisher records.',
'3. Correct Figure 12a on page 16 to the actual generalization figure, and Figure 10 for the local LLM probe on page 12 to Figure 11. Review every figure, algorithm and table reference after revision.',
'4. Reconcile the sowing convention: page 11 assigns DVS=0 at sowing but also describes a later thermal-sum emergence event. Clarify the actual PCSE start state, emergence mode and harvest termination across climates.',
'5. Explain why action names ending irr10 deliver 12 mm in Table 5. State whether the 1,600 kg/ha basal compost is included in the seasonal inventory and whether all comparisons share it.',
'6. Define the hydraulic exponent m separately from the SNOMIN age exponent m, and state the time units of dA/dt. Explain all pedotransfer parameter derivations; coarse/fine sand subclasses require more than total sand alone.',
'7. Reformat dense tables, especially Table 14, whose wrapped identifiers impede reading. Keep figure captions self-contained and identify sample size, uncertainty type and aggregation level in every result.'
]: p(t)
sub('Evidence required before resubmission')
p('First reconcile equations, matched samples and accounting from an immutable release. Then rerun the affected experiments, establish exactly which model the empirical validation evaluates, and rebuild the paired analysis against the guard-matched comparator. Finally, limit the main conclusions to demonstrated retrieval-informed search performance and quantify the remaining model and observation uncertainty.')
sub('Primary sources checked')
for t in [
'Elsevier. Computers and Electronics in Agriculture scope and emphasis on computational novelty. https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699',
'USDA NRCS. Soil Texture Calculator and Soil Survey Manual Chapter 3. https://www.nrcs.usda.gov/resources/education-and-teaching-materials/soil-texture-calculator',
'Kallenberg et al. Interoperable agricultural digital twins with reinforcement learning intelligence. Smart Agricultural Technology 12 (2025), 101412. Original article: https://edepot.wur.nl/700923',
'Puig F, García-Vila M, Soriano MA, Rodríguez-Díaz JA. AquaCrop-IoT. Computers and Electronics in Agriculture 235 (2025), 110372. https://doi.org/10.1016/j.compag.2025.110372'
]:
 a=p(t)
 for r in a.runs: r.font.size=Pt(9)
p('Review identification: source PDF SHA-256 prefix 9a30f6d2c3af79e5. Recommendation applies to this 32-page revision and does not merely repeat the earlier version’s assessment.')
foot=sec.footer.paragraphs[0]; foot.alignment=2
r=foot.add_run('Independent revised manuscript review  |  '); r.font.size=Pt(9)
f=OxmlElement('w:fldSimple'); f.set(qn('w:instr'),'PAGE'); foot._p.append(f)
for el in d.styles.element.xpath('.//w:pBdr'): el.getparent().remove(el)
for el in d.element.xpath('.//w:pBdr'): el.getparent().remove(el)
d.core_properties.title='HMAOS Twin Revised PDF Peer Review'
d.save(out); print(out)
