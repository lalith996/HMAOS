"""Create editable manuscript/title-page DOCX from the verified document model."""
from pathlib import Path
import json,re
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'output/ipa_manuscript'
model=json.loads((OUT/'document_model.json').read_text())
def setup(doc,header):
 s=doc.sections[0];s.page_width=Inches(8.27);s.page_height=Inches(11.69);s.top_margin=Inches(.72);s.bottom_margin=Inches(.72);s.left_margin=Inches(.78);s.right_margin=Inches(.78)
 styles=doc.styles
 n=styles['Normal'];n.font.name='Times New Roman';n.font.size=Pt(11);n.paragraph_format.line_spacing=1.12;n.paragraph_format.space_after=Pt(6)
 for name,size in [('Title',19),('Heading 1',14),('Heading 2',12)]:
  styles[name].font.name='Times New Roman';styles[name].font.size=Pt(size);styles[name].font.color.rgb=RGBColor.from_string('163E54');styles[name].paragraph_format.space_before=Pt(12);styles[name].paragraph_format.space_after=Pt(6)
 styles['Caption'].font.name='Times New Roman';styles['Caption'].font.size=Pt(9);styles['Caption'].font.color.rgb=RGBColor.from_string('263A45');styles['Caption'].paragraph_format.space_after=Pt(8)
 h=s.header.paragraphs[0];h.text=header;h.style='Caption'
 p=s.footer.paragraphs[0];p.alignment=2;r=p.add_run();r.font.size=Pt(9)
 fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');p._p.append(fld);rr=OxmlElement('w:r');tt=OxmlElement('w:t');tt.text='1';rr.append(tt);fld.append(rr)
 doc.core_properties.title='HMAOS: Auditable evidence handling and component evaluation for agricultural decision support'
 doc.core_properties.subject='Information Processing in Agriculture manuscript draft'
 doc.core_properties.author='HMAOS author team'
 doc.core_properties.keywords='HMAOS, evidence sufficiency, selective prediction, soil-water, retrieval'
def table(doc,k):
 t=model['tables'][k];p=doc.add_paragraph(f"Table {k}. {t['title']}",'Caption');p.paragraph_format.keep_with_next=True
 tb=doc.add_table(rows=1,cols=len(t['headers']));tb.style='Light Shading Accent 1';tb.autofit=True
 for i,h in enumerate(t['headers']):tb.rows[0].cells[i].text=h
 repeat=OxmlElement('w:tblHeader');tb.rows[0]._tr.get_or_add_trPr().append(repeat)
 for row in t['rows']:
  cells=tb.add_row().cells
  for i,v in enumerate(row):cells[i].text=v
 for row in tb.rows:
  nobreak=OxmlElement('w:cantSplit');row._tr.get_or_add_trPr().append(nobreak)
  for cell in row.cells:
   for p in cell.paragraphs:
    p.paragraph_format.space_after=Pt(3);p.paragraph_format.space_before=Pt(2);p.paragraph_format.line_spacing=1.04
    for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(8.5);r.font.color.rgb=RGBColor(0,0,0);r.bold=(row is tb.rows[0])
 doc.add_paragraph(t['note'],'Caption')
def figure(doc,k):
 f=model['figures'][k];p=doc.add_paragraph();p.paragraph_format.keep_with_next=True;p.paragraph_format.space_after=Pt(2)
 p.add_run().add_picture(str(OUT/f['path']),width=Inches(6.65))
 doc.add_paragraph(f"Figure {k}. {f['caption']}",'Caption')
def algorithm(doc,k):
 a=model['algorithms'][k];p=doc.add_paragraph(f"Algorithm {k}. {a['title']}",'Caption');p.paragraph_format.keep_with_next=True
 tb=doc.add_table(rows=1,cols=1);tb.style='Light Shading Accent 1';cell=tb.cell(0,0);cell.text=''
 for i,line in enumerate(a['lines']):
  p=cell.paragraphs[0] if i==0 else cell.add_paragraph();p.paragraph_format.space_after=Pt(3);p.paragraph_format.line_spacing=1.03;r=p.add_run(line);r.font.name='Courier New';r.font.size=Pt(8.5);r.font.color.rgb=RGBColor(0,0,0);r.bold=False
 nobreak=OxmlElement('w:cantSplit');tb.rows[0]._tr.get_or_add_trPr().append(nobreak)
 doc.add_paragraph().paragraph_format.space_after=Pt(2)
doc=Document();setup(doc,'HMAOS | Component evaluation | Information Processing in Agriculture')
for block in model['text'].split('\n\n'):
 block=block.strip()
 if not block:continue
 match=re.fullmatch(r'\[\[(TABLE|FIG|ALG):([^]]+)\]\]',block)
 if match:
  {'TABLE':table,'FIG':figure,'ALG':algorithm}[match[1]](doc,match[2]);continue
 if block.startswith('# '):doc.add_paragraph(block[2:],'Title')
 elif block.startswith('## '):
  if block=='## References':doc.add_page_break()
  doc.add_paragraph(block[3:],'Heading 1')
 elif block.startswith('### '):doc.add_paragraph(block[4:],'Heading 2')
 else:
  p=doc.add_paragraph(block)
  if re.match(r'^\[\d+\]',block):
   p.paragraph_format.space_after=Pt(5)
   for r in p.runs:r.font.size=Pt(9.5)
  if block.startswith('Keywords:'):p.runs[0].italic=True
doc.save(OUT/'HMAOS_IPA_Manuscript.docx')
# Separate identified title page. Correspondence/declarations remain in the checklist.
title=Document();setup(title,'HMAOS | Author information')
title.add_paragraph(doc.core_properties.title,'Title')
title.add_paragraph('Machavarapu Lalith¹, Rakesh Vemana¹, Kavya Sai Yaddanapudi¹, Y. P. Deepthi¹, Suchitha Nagireddy¹')
title.add_paragraph('¹ Department of Computer Science and Engineering,\nAmrita School of Computing, Bengaluru,\nAmrita Vishwa Vidyapeetham, India')
title.add_paragraph('Author contact addresses','Heading 1')
for email in ['bl.en.u4aie23016@bl.students.amrita.edu','bl.en.u4aie23037@bl.students.amrita.edu','y_kavya@blr.amrita.edu','p_deepthi@blr.amrita.edu','bl.en.u4aie23042@bl.amrita.edu']:title.add_paragraph(email)
title.add_paragraph('Submission metadata to confirm','Heading 1')
title.add_paragraph('The original four authors retain the order supplied in the first HMAOS PDF. Suchitha Nagireddy is appended provisionally. Confirm the final order, corresponding author and individual email mapping before submission.')
title.add_paragraph('Funding, competing interests and CRediT contributions were not supplied. The submission checklist identifies these statements for truthful author confirmation; no declarations have been invented.')
title.save(OUT/'HMAOS_IPA_Title_Page.docx')
print('Created manuscript and separate title page DOCX')
