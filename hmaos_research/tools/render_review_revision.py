"""Editable review revision documents, using the bundled document runtime."""
from pathlib import Path
import json,re
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/ipa_revision_20261014'
BLACK=RGBColor(0,0,0)
def setup(doc,title):
 sec=doc.sections[0];sec.page_width=Inches(8.27);sec.page_height=Inches(11.69)
 sec.left_margin=sec.right_margin=Inches(.77);sec.top_margin=sec.bottom_margin=Inches(.7)
 for name,size in [('Normal',11),('Title',17),('Heading 1',13),('Heading 2',11.5),('Caption',9)]:
  st=doc.styles[name];st.font.name='Times New Roman';st.font.size=Pt(size);st.font.color.rgb=BLACK
  st.font.italic=False;st.font.bold=name.startswith('Heading');st.paragraph_format.space_after=Pt(6);st.paragraph_format.line_spacing=1.1
  pp=st.element.find(qn('w:pPr'))
  if pp is not None:
   for tag in ['w:pBdr']:
    for old in list(pp.findall(qn(tag))):pp.remove(old)
 doc.styles['Title'].paragraph_format.space_after=Pt(12)
 for name in ['Heading 1','Heading 2']:doc.styles[name].paragraph_format.space_before=Pt(11);doc.styles[name].paragraph_format.keep_with_next=True
 sec.header.paragraphs[0].text='HMAOS evidence benchmark';sec.header.paragraphs[0].style='Caption'
 p=sec.footer.paragraphs[0];p.alignment=2;field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');rr=OxmlElement('w:r');tt=OxmlElement('w:t');tt.text='1';rr.append(tt);field.append(rr);p._p.append(field)
 doc.core_properties.title=title;doc.core_properties.author='HMAOS author team';doc.core_properties.subject='Review revision dated 14 October 2026'
def addtable(doc,key,t):
 p=doc.add_paragraph('Table '+key+' '+t['title'],'Caption');p.paragraph_format.keep_with_next=True
 tb=doc.add_table(rows=1,cols=len(t['headers']));tb.autofit=False
 n=len(t['headers']);widths=[3.05,1.85,1.80] if n==3 and key=='1' else [6.70/n]*n
 if n>=5:widths=[2.30]+[(6.70-2.30)/(n-1)]*(n-1)
 for i,w in enumerate(widths):tb.columns[i].width=Inches(w)
 for i,h in enumerate(t['headers']):tb.rows[0].cells[i].text=h
 repeat=OxmlElement('w:tblHeader');tb.rows[0]._tr.get_or_add_trPr().append(repeat)
 for row in t['rows']:
  cells=tb.add_row().cells
  for i,v in enumerate(row):cells[i].text=str(v)
 for ri,row in enumerate(tb.rows):
  tr=row._tr.get_or_add_trPr();nb=OxmlElement('w:cantSplit');tr.append(nb)
  for ci,cell in enumerate(row.cells):
   cell.width=Inches(widths[ci]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER;pr=cell._tc.get_or_add_tcPr()
   shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'DCE7EF' if ri==0 else 'F3F5F7' if ri%2 else 'FFFFFF');pr.append(shade)
   borders=OxmlElement('w:tcBorders')
   for edge in ['top','left','bottom','right']:
    e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
   pr.append(borders)
   for p in cell.paragraphs:
    p.paragraph_format.space_after=Pt(4);p.paragraph_format.space_before=Pt(3);p.paragraph_format.line_spacing=1.04
    for run in p.runs:run.font.name='Times New Roman';run.font.size=Pt(9);run.font.bold=ri==0;run.font.color.rgb=BLACK
 doc.add_paragraph(t['note'],'Caption')
def render(name):
 m=json.loads((OUT/f'{name}_model.json').read_text());doc=Document();setup(doc,m['text'].split('\n')[0].lstrip('# '));reference=False
 for block in m['text'].split('\n\n'):
  block=block.strip()
  if not block:continue
  match=re.fullmatch(r'\[\[(TABLE|FIG|ALG):([^]]+)\]\]',block)
  if match:
   kind,key=match.groups()
   if kind=='TABLE':addtable(doc,key,m['tables'][key])
   elif kind=='FIG':
    f=m['figures'][key];p=doc.add_paragraph();p.paragraph_format.keep_with_next=True;p.add_run().add_picture(f['path'],width=Inches(6.60));doc.add_paragraph(f"Figure {key} {f['caption']}",'Caption')
   else:
    a=m['algorithms'][key];p=doc.add_paragraph(f"Algorithm {key} {a['title']}",'Caption');p.paragraph_format.keep_with_next=True
    for line in a['lines']:
     p=doc.add_paragraph();p.paragraph_format.space_after=Pt(3);p.paragraph_format.keep_with_next=line!=a['lines'][-1];run=p.add_run(line);run.font.name='Courier New';run.font.size=Pt(9)
   continue
  if block.startswith('# '):doc.add_paragraph(block[2:],'Title')
  elif block.startswith('## '):
   if block=='## References':doc.add_page_break();reference=True
   doc.add_paragraph(block[3:],'Heading 1')
  elif block.startswith('### '):doc.add_paragraph(re.sub(r'^[\d.]+\s*','',block[4:]),'Heading 2')
  else:
   p=doc.add_paragraph(block)
   if reference:
    p.paragraph_format.space_after=Pt(5)
    for run in p.runs:run.font.size=Pt(10)
 doc.save(OUT/f'HMAOS_{name}.docx');return doc
main=render('Revised_Manuscript');supp=render('Supplementary_Evidence')
points=[
 ('Coherent contribution','Title abstract introduction results and conclusions rewritten around advisory availability','Addressed in framing; novel method not claimed'),
 ('Current literature','Fifteen verified 2026 studies compared; foundations retained','Addressed within accessible primary-source scope'),
 ('Hierarchy and agents','Ordinary modules identified; original equal-gate result preserved','Hierarchy benefit remains unestablished'),
 ('Shared predictor and gates','Persistence trend and frozen ridge receive common gates','Implemented exploratory comparison'),
 ('Competitive minimal inputs','Soil-only persistence separately compared with common weather-dependent eligibility','Implemented stronger baseline'),
 ('Undercalibrated intervals','Original 76.40% retained; all municipalities delays and empirical baselines reported','Diagnosed; independent repair not established'),
 ('Matched coverage and risk','Fixed-subset coverage diagnostics and descriptive observed-risk frontiers saved','Implemented diagnostics; no risk guarantee'),
 ('Limited replication','Location delay quarter and measured/issued denominators shown','Addressed reporting; new farms still needed'),
 ('Abstention consequences','Missed positive-reference opportunities and false positive advice counted','Partial; illustrative policy not crop risk'),
 ('Measurement support','15-cm target retained; root-zone and 150-mm application claims removed','Partial; independent agronomic target still needed'),
 ('Contract justification','Age and admissibility assumptions made explicit; availability costs retained','Agronomic justification remains required'),
 ('Constructed faults','Fault cases labelled software verification; natural gaps kept distinct','Addressed; no independent truth claim'),
 ('Active evidence acquisition','Past-record query operator and query accounting implemented','Partial; ideal access not measured acquisition'),
 ('Fallback ablation','Recovery and fallback removals evaluated separately','Implemented exploratory workflow'),
 ('Central coordination','Original same-gate simple comparison retained; no need for hierarchy asserted','No new hierarchy advantage established'),
 ('Physical transfer and repairs','Original losses and unscoreable reserved tests retained in supplement','Independent support-matched validation still required'),
 ('Retrieval and passage support','BM25 result moved to supplement; not linked to action improvements','Dense hybrid passage/action evaluation not completed'),
 ('Manuscript organisation','Main benchmark separated from physical retrieval and auxiliary diagnostics','Addressed with standalone supplement'),
 ('Public availability','Versioned local revision package and release plan prepared','Public deposit and access not verified'),
 ('Submission and efficacy','Unsupported outcomes and acceptance claims excluded','Author declarations and independent validation remain')]
response=Document();setup(response,'Response to review and research changes')
text=(OUT/'RESPONSE_TO_REVIEW.md').read_text()
for block in text.split('\n\n'):
 block=block.strip()
 if block=='[[REVIEW_MATRIX]]':addtable(response,'R1',{'title':'Review disposition and remaining evidence','headers':['Review point','Change or analysis','Disposition'],'rows':points,'note':'Implemented code or a manuscript edit does not imply independent agronomic validation. Partial and unresolved points remain explicit.'})
 elif block.startswith('# '):response.add_paragraph(block[2:],'Title')
 elif block.startswith('## '):response.add_paragraph(block[3:],'Heading 1')
 elif block:response.add_paragraph(block)
response.save(OUT/'HMAOS_Response_to_Review.docx')
# The response Markdown contains the same point-by-point disposition.
tablemd='| Review point | Change | Disposition |\n| --- | --- | --- |\n'+'\n'.join('| '+' | '.join(row)+' |' for row in points)
(OUT/'HMAOS_Response_to_Review.md').write_text(text.replace('[[REVIEW_MATRIX]]',tablemd))
(OUT/'AUTHOR_TITLE_PAGE.md').write_text('# Evidence sufficiency and advisory availability in agricultural decision support\n\nMachavarapu Lalith; Rakesh Vemana; Kavya Sai Yaddanapudi; Y. P. Deepthi; Suchitha Nagireddy\n\nDepartment of Computer Science and Engineering, Amrita School of Computing, Bengaluru, Amrita Vishwa Vidyapeetham, India.\n\nContacts supplied by the author: bl.en.u4aie23016@bl.students.amrita.edu; bl.en.u4aie23037@bl.students.amrita.edu; y_kavya@blr.amrita.edu; p_deepthi@blr.amrita.edu; bl.en.u4aie23042@bl.amrita.edu.\n\nFinal author order, corresponding author, funding, competing interests, CRediT contributions and author approval remain to be confirmed. No declarations have been invented.\n')
print(json.dumps({'main_images':len(main.inline_shapes),'main_tables':len(main.tables),'supplement_images':len(supp.inline_shapes),'supplement_tables':len(supp.tables),'response_points':len(points)}))
