from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path
out=Path('/Users/lalithmachavarapu/Downloads/hmaos/HMAOS_Round3_CEA_Strict_Review.docx')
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
d.add_paragraph('HMAOS Twin Round 3 Strict Peer Review','Title')
p('Target journal  Computers and Electronics in Agriculture\nAssessment date  27 October 2026\nVersion reviewed  22 page Round 3 PDF')
p('Manuscript: Provenance-Gated Agronomic Retrieval and Checkpointed Maximin Rollout Control for Multi-Zone Organic Crop Soil Digital Twins')
p('Reviewer recommendation  Reject in the present form',True)
p('Editorial screening assessment  High risk of desk return or rejection',True)
p('Independent simulated journal-style review. These are reviewer judgments, not an official editorial decision or a probability estimate. Page references identify the supplied Round 3 PDF. Accompanying result summaries and the submission-package inventory were checked where relevant.')
sub('Confidential comments to the editor')
p('The revision improves the treatment of several earlier concerns. The printed nitrate transport denominator is corrected, the 2019/2020 schedule now explains 420 active and 210 baseline calls, the principal comparison uses a guard-matched controller, and the main proposer is explicitly deterministic. Matched ablations, observer mismatch and a cross-scenario comparator are also reported. These improvements should be acknowledged rather than dismissed.')
p('However, the new explicit validation equations reveal potentially outcome-dependent held-out predictions and surrogate models that do not validate the claimed WOFOST–SNOMIN components. Recomputing the 21 supplied validation group predictions also fails to reproduce their headline metrics. Nitrogen accounting and linear utility calculations remain inconsistent, and the package does not contain the executable release claimed in the availability statement. The submitted PDF visibly truncates essential tables. These issues are sufficient to prevent substantive acceptance and may justify an editorial return before external review.')
sub('Comments to the authors')
p('The potentially publishable idea is a resource-limited, retrieval-informed rollout controller with enforceable provenance and inventory contracts. The multi-agent hierarchy is now appropriately described as an engineering decomposition. The main barrier is evidence traceability: claims, prediction records, physical accounting and the actual submission package must describe the same executable study. The following twelve comments distinguish remaining scientific problems from issues already corrected.')
p('The findings below identify contradictions or missing evidence. They do not establish fabrication or the behavior of source code that is absent from the supplied package. A passing author-generated audit is not independent validation of the scientific results.')
page('Major comments on validation design')
comment('C1','The held-out yield prediction may use the held-out outcome','PDF page 3, Section 3.2 and Equation 1',
'The prediction multiplies its treatment response by Y_bar(c,k), described as the cycle-climate mean yield for species c in cycle k. For the held-out even cycles, it is not explained how this quantity is known before observing those cycles’ harvests. If calculated from their observed yields, the test uses the outcome it is meant to predict. Fitting response parameters only on odd cycles does not remove this dependence. If the intended task is conditional treatment-response reconstruction given an observed seasonal mean, it is different from zero-shot prediction of unseen harvests.',
'Define the exact source and timing of every Y_bar value. Recompute held-out performance with all inputs, including the scale term, estimated solely from training data or genuinely available pre-harvest covariates. Use leave-cycle-out and repeated-plot-aware evaluation. Give the baseline identical information. If the observed cycle mean is intentionally supplied, rename the task and remove the claim that it independently validates harvest prediction or the potato controller.')
comment('C2','The new component proxies do not validate the claimed mechanisms','PDF pages 3–4 and 6, Equations 1, 2 and 6',
'Equation 1 is a fitted saturating nitrogen-response curve with a strictly positive max(0.05, ...) floor and assimilation ratio 0.36/9 = 0.04. Equation 6 uses ratio 0.50/9 and a negative net mineralization term above C:N=18. The fitted validation curve therefore cannot test that immobilization mechanism: it never allows negative effective supply. Equation 2 is an aggregate-storage stress and drainage model, without the four layer states or van Genuchten conductivity shown for the controller. Good prediction by these proxies does not independently validate the multilayer PCSE water balance or SNOMIN cohort kinetics.',
'Validate outputs of the same mechanistic implementation used in control, with measured initialization and management. Otherwise identify these as auxiliary empirical response models and narrow the abstract, contributions and discussion accordingly. Explain the origin of ET_pot, ensuring it is not derived from target ET, and provide the storage update, layer allocation, calibration objective and daily observed/predicted records. Validate nitrogen processes separately from crop yield scaling.')
page('Major comments on result traceability')
comment('C3','The supplied validation predictions do not reproduce the metrics','PDF page 3 and verified_cea_results.json, m1_empirical_validation.soere_pro_yield_validation.groups',
'The JSON supplies 21 crop–treatment groups with obs_val_mean_kg_m2 and pred_val_mean_kg_m2. Using all 21 pairs and conventional unweighted definitions gives bias −0.01310, MAE 0.08671, RMSE 0.11291 kg/m² and R² 0.98562. The manuscript and summary-metric fields report −0.0159, 0.2891, 0.3712 and 0.9028 respectively. Counts do reconcile to 294 calibration and 282 validation plots; the metric disagreement is a separate problem. Three-decimal rounding of group means cannot explain an RMSE discrepancy of this size.',
'Identify which exact predictions produced every metric and plot. If these 21 records are illustrative or belong to a different run, label and replace them with the actual evaluated records. Generate metric fields, figures and prose from the same immutable prediction file. Release the 282 plot-level observed/predicted pairs and their plot/cycle identifiers so pooled and within-species results can be independently recomputed.')
comment('C4','The stated executable reproducibility package is absent','PDF page 20, Data and Code Availability and accompanying Elsevier_CEA_Submission_Package',
'The availability paragraph says executable modules, benchmark drivers, raw/processed datasets and 138 tests are bundled. The inspected package contains manuscript and response documents, figures, a SHA-256 manifest and a results-summary JSON, but no source modules, environment lock, benchmark drivers, raw observation tables or runnable test suite were found. The JSON records “OK (138/138 passed)” as a summary value. The audit’s 24 passed checks largely confirm presence of statements or artifacts; they do not independently establish the scientific calculations.',
'Include the claimed runnable materials or correct the availability statement. Provide an archived release with the actual calibration code, controller implementation, dependency versions, data transformations, episode logs, test logs and rebuild instructions. Verify the archive’s contents from a clean extraction. Treat a checksum as file identification, not proof that a reported result follows from data. A private referee supplement can support review if a public release is not yet available.')
page('Major comments on nitrogen and the objective')
comment('C5','The opening-to-closing nitrogen ledger still does not close','PDF pages 11 and 17, Table 10 and accompanying nitrogen accounting records',
'For HMAOS-Full, opening mineral N 65.5 plus added mineral N 29.92, deposition 3.20 and net mineralization 32.38, minus crop uptake 88.80, denitrification 0.65 and bottom leaching 1.85, leaves 39.70 kg N/ha. The JSON labels closing 0–60 cm mineral N as 18.20 and separately gives 60–120 cm nitrate as 4.50. These total 22.70, leaving 17.00 kg N/ha unaccounted for. The missing amount could involve deeper ammonium, lateral outlet export, another pool or incompatible accounting windows; none is supplied in a reconciled ledger. This cannot be resolved merely by quoting tiny internal residuals.',
'Give exact depth, time and area boundaries for every pool, plus deeper NH4, lateral outlet N, any residue return and other transfers. Reconcile the whole-farm average from opening stocks to closing stocks and exports; internal lateral transfers must cancel. Show both mineral-species ledgers and the full nitrogen balance from raw state histories. Distinguish incomplete reporting from a physical implementation error before rerunning or interpreting the environmental comparisons.')
comment('C6','The environmental index and seasonal utility are inconsistent','PDF page 11, Equations 10 and 12 and Tables 6, 10 and 11',
'The prose defines I_N,env as nitrate losses and excess residual N, while Equation 10 uses opening N, applied organic N, a 0.35 native-N factor, uptake, a 0.12 bottom-drainage term and an imposed 1.50 floor. These are different constructions. The drainage coefficient also requires units converting water depth to nitrogen mass. For the supplied HMAOS means, Equation 12 gives 10,341.87, not 10,339.4. Since this utility is linear with fixed weights, taking the mean of episode utilities cannot explain the difference when the inputs are means over the same episodes. Small rounding is insufficient.',
'Specify the actual computed index, justify all factors and report actual nitrate export separately. Rebuild utility and sensitivity scores from common episode records. Identify any omitted penalty, differing sample or normalization and update the equation. Retain the 65.1% claim only for the precisely defined index; do not present a reduction in a custom score as a demonstrated reduction in measured nitrate leaching.')
page('Major comments on inference and computational claims')
comment('C7','New inferential claims still exceed the effective evidence','PDF pages 12–15, TOST, cluster bootstrap and Table 9',
'The revised Student-t TOST calculation and guarded comparator are improvements. However, eighteen perturbed episodes still derive from only two parent Vredepeel years. Resampling two parent years 10,000 times does not create a well-supported geographic or temporal sampling distribution. Repeated revisions using the same test year also require disclosure of tuning chronology. Cross-station weather transfer is correctly distinguished from local field validation, but the nine-year benchmark lacks the guarded exhaustive comparator needed to assess whether equivalence transfers.',
'Provide paired raw episode outcomes, a frozen tuning record and sensitivity to the assumed sampling unit. Treat the two-year cluster-bootstrap intervals cautiously and limit the inferential population. Add a genuinely independent final evaluation if test outcomes influenced the scorer or thresholds. Include the guarded exhaustive reference on the nine independent station years. Adjust or clearly label the family of component comparisons, especially the marginal greedy-coordination result.')
comment('C8','Several new compute comparisons have inconsistent denominators','PDF pages 10, 14–15 and 18, Tables 9 and 13',
'The main 17/18-epoch ledger now explains 420 active plus 210 baseline calls. Yet Cross9 increases scenarios from three to nine while retaining only 210 baseline calls in Table 9; absent an explained approximation or caching strategy, its scenario-specific no-action baselines should also triple to 630, making 1,890 total calls. Table 13 says its sweep uses 2020 regimes, which have eighteen epochs, but applies the two-year 17.5-epoch average. The guarded calculation is arithmetically plausible: 72×11.83 + 24×5.67 is approximately 988. Its executed stage eligibility should still be documented in the call logs.',
'Report calls for each controller and each episode, counting scenario-specific baselines and fully coupled work consistently. For a 2020-only sweep use the actual eighteen dates, or relabel its sampling frame. Explain scenario cache reuse and demonstrate that baseline approximation does not alter maximin ranking. Give exact hardware, timing repetition counts and end-to-end scope. Keep the corrected 57.1% total reduction for the main comparison distinct from other efficiency claims.')
page('Major comments on baselines and coupled decisions')
comment('C9','The retrieval comparison still changes the decision information','PDF pages 9 and 14–15, Algorithm 1 and Table 9',
'The static-knowledge comparison retains C:N and synergy terms, but its explanation says it lacks passage-level moisture/pH entailment weights. That changes encoded decision information as well as retrieval. With only twelve structured passages, an exhaustive deterministic rule evaluator can afford to evaluate every relevant condition. Normalizing all passages to one L1 total does not guarantee identical action-score normalization. The RL comparator remains a sparse description of a six-feature Q-function with dual ascent; dual stability alone does not establish a well-trained policy or faithful adaptation of the cited work.',
'Compare BM25 with a static evaluator that has exactly the same rule conditions, weights, applicability checks and tie breaking. Attribute residual gain to retrieval only after that information-matched control. Publish corpus text and rule compilation. Release RL Bellman/update equations, function class, exploration, discount, training split and multiple independent training runs with learning curves. Compare with a tuned agronomic schedule. Preserve the useful acknowledgement that the agent hierarchy itself does not cause yield gains.')
comment('C10','The coupled-plan agreement denominator is unclear','PDF page 10, Section 5.2 and coupled-rollout verification JSON',
'Full enumeration of 81 pruned plans across six checkpoints is a useful advance. Top-1 plan agreement is normally one selection outcome per checkpoint, so six checkpoints allow rates in steps of 16.7%. The reported 95.8% cannot be interpreted without an additional denominator such as scenarios, seeds, tie-equivalent plans or a different task. Correlation over 486 score pairs does not define that selection denominator. The empirical conclusion also remains restricted to a few mid-season states in one year and one shortlist, with top-two coupled reranking potentially missing a different optimum.',
'Publish the six score tables and exact feasibility masks, uncertainty aggregation, normalization and tie policy. Identify every counted top-1 decision. Report coupled objective loss at each checkpoint and extend coverage to different years, strong coupling, late stages and unequal areas. Treat finite maximin as exact for the additive surrogate menu, with empirical rather than guaranteed optimality for coupled farm dynamics.')
page('Major comments on physical inputs and reviewability')
comment('C11','Basal amendment chemistry and water productivity need reconstruction','PDF pages 8–9, 11–13 and 17, Table 5 and Table 10',
'The 800 kg/ha basal compost is assigned 11.28 kg N/ha. Using the same listed compost properties, organic N is 800×0.285×0.58/18.15 = 7.286 kg/ha; adding inherent NH4-N at 0.2% gives 8.886, rather than 11.28. A distinct basal material or chemistry could explain this, but is not specified. The primary mean IWUE is now 31.84 kg/m³, while 10,773.2 kg/ha and 87.2 mm correspond to an aggregate irrigation productivity of 12.35 kg/m³. A mean of ratios or incremental-yield definition could differ; the exact definition is absent.',
'Provide measured basal composition, dry-mass basis, material ID and all derived N inputs. Correct the recovery-efficiency denominators if the basal quantity changes. Define IWUE mathematically, distinguishing incremental irrigation response, yield divided by irrigation and total-water productivity. Publish per-episode yield and water volumes and verify hectare–millimetre conversions. Do not silently change endpoint meaning between manuscript versions.')
comment('C12','The submitted PDF loses essential table content','PDF pages 2–3, 5–6, 8–9, 12–15 and 17–19',
'Tables are rendered as pipe-delimited monospaced text with cells already cut off, rather than complete table content. Examples include “Experimental Scope & S” in Table 2, truncated action eligibility in Table 5 and missing right-hand headers in Table 10. Some headings and wide rows extend beyond the right edge. This is a substantive reviewability defect because readers cannot recover full method contracts and results from the PDF. A scientific reviewer should not have to infer missing values from a companion summary file.',
'Rebuild all tables from their full source values as real tables, with landscape pages or separate supplements where needed. Do not preserve strings truncated upstream. Render the complete manuscript and inspect every page for clipping, missing symbols and broken labels. Supply a concise abstract and move secondary diagnostics to supplements. Correct the PDF before either journal receives the submission; editorial screening may return an unreadable file regardless of the underlying contribution.')
page('Independent numerical checks and corrected issues')
p('The following checks distinguish new remaining contradictions from items genuinely corrected in Round 3. They are not a reapplication of earlier objections without reassessment.')
table(['Check','Round 3 finding','Implication'],[
('Nitrate advection','Page 7 uses 100 A θ d; its worked example gives 0.085 kg N.','Earlier factor-of-ten printed error is corrected.'),
('Primary call schedule','2019 has 17 Mondays; 2020 has 18. Mean calls are 420 active and 210 baseline.','Earlier primary schedule inconsistency is corrected.'),
('Dual ANRE','(88.8−28.1)/78.2 = 77.62%; (88.8−49.07)/66.92 = 59.37%.','Arithmetic reconciles conditional on valid input chemistry and matched controls.'),
('21 validation groups','Recomputed RMSE 0.11291 and R² 0.98562; reported 0.3712 and 0.9028.','Raw predictions and headline validation metrics disagree.'),
('Linear seasonal utility','Printed inputs give 10,341.87; supplied utility is 10,339.4.','Mean-of-episodes explanation does not resolve a linear identity.'),
('Closing mineral N','39.70 expected before omitted terms; 18.20 + 4.50 reported by depth.','17.00 kg N/ha requires an explicit missing pool or export.'),
('Basal compost','Listed chemistry gives 8.886 rather than 11.28 kg N/ha.','Clarify composition or revise the N ledger and ANRE.'),
('Cross9 calls','Nine scenarios imply 630 baseline calls over 17.5 epochs, absent reuse.','Listed 210 baseline calls require explanation.'),
('Top-1 agreement','95.8% is not an integer fraction of six checkpoint selections.','State the actual decision denominator.'),
('Package contents','No executable modules or raw prediction/episode tables found in inspected submission archive.','Availability claim remains unmet in the supplied package.')
],[1.3,3.4,1.9])
sub('Priority for rebuilding the study')
p('First reconstruct validation predictions and prevent held-out outcome use. Next reconcile physical inputs, nitrogen stocks and the utility identity against raw outputs. Then rebuild analysis and efficiency tables directly from one frozen release. Finally regenerate a fully readable manuscript. Adding further aggregate benchmarks before these steps would not resolve the current recommendation.')
page('Journal fit and further reviewer comments')
p('The topic is within CEA’s coverage of simulation, control and agricultural computing. The publisher emphasizes computational novelty and directs straightforward technology applications toward its companion Smart Agricultural Technology. A defensible CEA contribution would establish a general retrieval-informed candidate-search method with measurable accuracy–cost benefits, rather than relying on the number of named agents or the assembly of existing software components.')
sub('Further comments')
for s in [
'1. The symbolic scores and passage recommendations should be independently interpretable. Algorithm 1 subtracts twelve from late organic-action scores; a penalty is not a hard exclusion. Show where the stated DVS material guards are enforced before execution.',
'2. The LLM parity diagnostic demonstrates schema and material-gate behavior, not equal agronomic action selection or crop benefit. Keep conclusions limited to the measured parity outcome.',
'3. The 99.16% Cook Farm rejection rate still requires sensitivity analysis with independently assessed faults. A low false-rejection rate on synthetic clean traces does not establish the rate on real stable-moisture conditions.',
'4. The observer-mismatch experiment is useful but should report replicated uncertainty and the exact state/parameter perturbations. State whether the twelve blackout runs represent one realization per condition.',
'5. Identify which E6 reference runs are reused from E1 and how fifteen listed arms correspond to 216 newly counted episodes. Reused runs are legitimate if the study inventory distinguishes executions from analysis reuse.',
'6. Report positive bounds instead of p=0.0000. Define every SD and interval. Do not interpret two identical deterministic trajectories via a conventional paired t-test with zero difference variance; trajectory identity is the relevant evidence.',
'7. The organic allowlist should be described as a tested material contract. It does not establish certification for a complete farm management system. Avoid universal deployment or safety guarantees.'
]: p(s)
sub('Sources and review identification')
p('Publisher scope checked: Elsevier, Computers and Electronics in Agriculture. https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699')
p('Primary evidence: the 22-page Round 3 manuscript, accompanying verified_cea_results.json and the inspected Elsevier_CEA_Submission_Package inventory. Source PDF SHA-256 prefix: 8388ce4f95a4e519. JSON calculations use all 21 supplied group means with conventional unweighted bias, MAE, RMSE and 1−SSE/SST definitions.')
p('Overall judgment: the central idea remains potentially useful, but the current manuscript is not ready for CEA submission. The recommendation is driven by unresolved validation and accounting, not by the absence of physical field actuation alone.')
foot=sec.footer.paragraphs[0]; foot.alignment=2
r=foot.add_run('Independent Round 3 CEA review  |  '); r.font.size=Pt(9)
f=OxmlElement('w:fldSimple'); f.set(qn('w:instr'),'PAGE'); foot._p.append(f)
for el in d.styles.element.xpath('.//w:pBdr'): el.getparent().remove(el)
for el in d.element.xpath('.//w:pBdr'): el.getparent().remove(el)
d.core_properties.title='HMAOS Round 3 Strict CEA Review'; d.save(out); print(out)
