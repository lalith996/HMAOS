from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path
out=Path('/Users/lalithmachavarapu/Downloads/hmaos/HMAOS_Round3_SAT_Standard_Review_and_Desk_Assessment.docx')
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
d.add_paragraph('HMAOS Twin SAT Review and Submission Assessment','Title')
p('Target journal  Smart Agricultural Technology\nReview type  Standard editorial and peer review assessment\nVersion assessed  22 page Round 3 PDF dated 27 October 2026')
p('Manuscript: Provenance-Gated Agronomic Retrieval and Checkpointed Maximin Rollout Control for Multi-Zone Organic Crop Soil Digital Twins')
p('Current assessment  Do not submit this version',True)
p('Desk screening risk  High risk of return or rejection\nAfter substantive correction  Potentially suitable for external peer review',True)
p('This is an independent assessment, not an official editorial decision. “Standard” means a balanced review for an applied technology journal; it does not lower the requirements for valid evidence. No reliable acceptance percentage can be assigned from the manuscript alone.')
sub('Direct answer on journal competitiveness')
p('The topic is a better natural fit for Smart Agricultural Technology than for a manuscript positioned primarily around a new multi-agent architecture in CEA. It concerns irrigation and organic amendment decision support, resource ledgers, sensor-data provenance and practical use of a crop simulator. The potential applied contribution is credible: use agronomic knowledge to reduce costly candidate simulations while retaining management quality.')
p('However, the current PDF is not yet a competitive submission. Its essential tables are truncated, the supplied validation predictions do not reproduce the claimed accuracy, and important accounting identities remain inconsistent. An editor may return the file or reject it before review; an external reviewer could also recommend rejection on these grounds. Changing the journal title alone will not address these problems.')
table(['Question','Assessment'],[
('Is the topic within SAT’s remit?','Yes in principle: agricultural decision systems, simulation and control are relevant.'),
('Is the current manuscript ready?','No. Reviewability, validation and reproducibility need repair.'),
('Is desk rejection certain?','No. The editorial outcome cannot be known in advance; the identified risks are substantial.'),
('Could the repaired study be competitive?','Potentially, as a focused and reproducible simulation decision-support study with clearly limited claims.'),
('Would I recommend acceptance now?','No. Return or reject the current file; reassess the corrected evidence before external review.')
],[2.1,4.5])
page('Standard reviewer report')
sub('Summary and strengths')
p('The study combines BM25 retrieval, a deterministic agronomic scorer, checkpointed crop-model rollouts and joint budget allocation on four coupled management zones. It reports two weather sites, multiple seasons, guarded comparators and ablations. Strengths include explicit resource limits, separation of language-model diagnostics from primary control, a corrected nitrate-volume conversion, matched baselines and an honest statement that the agent hierarchy itself does not generate the performance benefit.')
sub('Major comment 1 Rebuild the validation from identifiable predictions')
p('On page 3, Equation 1 uses a species-by-cycle mean yield to scale predictions in held-out cycles. The authors must show that this quantity is available without using those cycles’ observed harvests. Otherwise, this is conditional reconstruction rather than independent predictive validation. The printed yield response and aggregate-storage ET model also differ from the PCSE–SNOMIN implementation used for the controller. They may support auxiliary empirical plausibility, but cannot establish full mechanistic validity.')
p('The supplied results file contains 21 group means whose recomputed RMSE is 0.11291 kg/m² and R² is 0.98562, rather than the reported 0.3712 and 0.9028. Publish the actual validation records, identify the model tested and regenerate all metrics. This is a core scientific requirement, not a presentation preference.')
sub('Major comment 2 Reconcile nitrogen and management benefit')
p('The paper defines an environmental N index using an empirical expression on page 11, while describing it as a sum of physical losses and residual N. Separate the index from actual measured or simulated nitrate export. Reconstruct the nitrogen ledger, including deeper ammonium and lateral outlet fluxes. The supplied HMAOS values leave 17.0 kg N/ha unexplained after closing root-zone mineral N and lower-layer nitrate are counted; missing pools may explain this, but must be shown.')
p('The nominal utility is a linear expression. Its listed HMAOS inputs yield 10,341.87, whereas the reported mean is 10,339.4; averaging the same linear expression over episodes cannot explain the difference. Basal compost chemistry also gives approximately 8.89 kg N/ha from the stated composition, versus 11.28 assigned. Correct inputs, metrics and derived recovery claims together.')
sub('Major comment 3 Provide a usable research package')
p('The manuscript states that source code, data and tests are bundled, but the inspected accompanying submission package contains documents, figures, a manifest and summary JSON. No runnable source, complete episode/prediction tables or test suite was found. Supply these materials with a reproducible execution guide. Author-generated “passed” flags and aggregate results do not substitute for an independently rebuildable analysis.')
page('Standard reviewer comments continued')
sub('Major comment 4 Show an applied advantage under fair conditions')
p('The static-knowledge arm removes passage-specific entailment weights, so its comparison does not isolate online retrieval from richer rules. Add an information-matched static evaluator, and retain the guarded exhaustive comparator in the independent nine-year weather evaluation. Report exact RL training and evaluation details if maintaining a literature-adapted RL comparison. State the practical benefit in total runtime, decision quality and resource use, with complete scenario-baseline accounting.')
p('The Cross9 arm should explain why nine scenarios do not increase no-action baseline costs. The 2020-only width sweep should use its actual eighteen weekly dates rather than the two-year 17.5-date mean. The top-1 coupled-plan agreement rate needs an explicit denominator: six checkpoint decisions alone cannot yield 95.8%. These are resolvable questions if the raw logs are supplied.')
sub('Major comment 5 Make the production relevance clear')
p('The system is evaluated as a constructed farm simulator using observed weather, not as a controller actuating a commercial organic farm. This can still support a useful methods or decision-support contribution if independently validated and accurately framed. For SAT’s applied readership, explain who would use the tool, what measurements they must provide, how unknown soil and amendment properties are handled, and what advice is returned when evidence is unavailable.')
p('A small prospective advisory pilot, hardware-in-the-loop demonstration or retrospective comparison against recorded farm management would strengthen the applied case. Such an addition does not replace the need to repair the existing calculations. It should test a defined application question rather than simply add another aggregate benchmark.')
sub('Presentation and smaller revisions')
for s in [
'1. Rebuild all pipe-delimited tables as complete readable tables. Several cells are already truncated in the source strings, and rows/headings extend beyond the PDF page.',
'2. Shorten the abstract. Put detailed test statistics, software-test counts and secondary diagnostic results in the main text or supplement.',
'3. Define IWUE and apparent NUE, with exact denominators and area conversions. Report actual irrigation volume, crop yield and nitrogen loss alongside composite scores.',
'4. Use “material allowlist compliance” for the tested gate; avoid claiming full organic certification or deployment safety.',
'5. Keep the LLM probe in a diagnostic subsection. Compliance parity does not establish equal management decisions or agronomic performance.',
'6. Replace p=0.0000 with a meaningful bound. Distinguish parameter mismatch from structural model error, and report uncertainty for the blackout demonstration.'
]: p(s)
sub('Standard reviewer recommendation')
p('Reject or return the current manuscript for substantial correction before a new assessment. If a clean release resolves the prediction, nitrogen and utility inconsistencies, the study could become suitable for external review at SAT. At that stage, major revision would be a plausible reviewer outcome; this is conditional, not a prediction of acceptance.')
page('Submission positioning and next steps')
sub('Comparison with Computers and Electronics in Agriculture')
table(['Dimension','CEA','SAT'],[
('Best contribution emphasis','A demonstrated advance in agricultural computing or control methodology.','A useful agricultural technology or decision-support application with convincing evidence.'),
('Current potential','Retrieval-informed search may be useful, but general computational novelty needs sharper proof.','The irrigation, organic amendment and provenance workflow is a natural applied subject.'),
('Current barrier','Validation, accounting, reproducibility and unreadable tables.','The same barriers remain; an applied scope does not excuse them.'),
('After repair','Reassess novelty and generality against strong computing/control baselines.','Reassess practical usefulness, trustworthy simulation evidence and usability for a specified agricultural setting.')
],[1.25,2.65,2.7])
sub('Recommended order before submission')
for s in [
'1. Recompute validation from raw observations and genuinely held-out predictions; remove any outcome-derived scaling from predictive claims.',
'2. Reconcile basal chemistry, complete nitrogen stocks and exports, the environmental index and the linear utility from episode logs.',
'3. Ship a runnable, versioned package and regenerate every figure, table and number from it.',
'4. Rebuild and inspect the PDF, then have a reader unfamiliar with the project follow one decision from data input to recommendation.',
'5. Position the manuscript as a focused decision-support technology and explicitly separate empirical validation, simulated intervention and future field deployment.'
]: p(s)
sub('Scope evidence and limits of the assessment')
p('Elsevier describes CEA as emphasizing novelty in agricultural computers/electronics and identifies SAT as its companion for applied technology. Publisher source: https://shop.elsevier.com/journals/computers-and-electronics-in-agriculture/0168-1699')
p('SAT’s scope description, reproduced by CIRAD’s institutional journal catalogue, covers practical smart systems, agricultural planning, algorithm development, sensors and on-farm decision systems: https://ou-publier.cirad.fr/en/node/6307. The official ScienceDirect scope page could not be retrieved during this assessment. The fit judgment is an inference from these scope descriptions and the manuscript, not an editorial guarantee.')
p('Assessment evidence: Round 3 PDF with SHA-256 prefix 8388ce4f95a4e519, accompanying verified_cea_results.json and the inspected submission archive. No percentage acceptance odds are asserted. This report concerns the Elsevier journal Smart Agricultural Technology; it does not refer to the separate journal Smart Agriculture.')
foot=sec.footer.paragraphs[0]; foot.alignment=2
r=foot.add_run('Independent SAT assessment  |  '); r.font.size=Pt(9)
f=OxmlElement('w:fldSimple'); f.set(qn('w:instr'),'PAGE'); foot._p.append(f)
for el in d.styles.element.xpath('.//w:pBdr'): el.getparent().remove(el)
for el in d.element.xpath('.//w:pBdr'): el.getparent().remove(el)
d.core_properties.title='HMAOS Round 3 SAT Standard Review and Desk Assessment'; d.save(out); print(out)
