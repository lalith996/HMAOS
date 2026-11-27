"""Editable review revision documents, using the bundled document runtime."""
from pathlib import Path
import json,re
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/sat_paper_20261022'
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
 doc.core_properties.title=title;doc.core_properties.author='HMAOS author team';doc.core_properties.subject='Cotton benchmark draft dated 22 October 2026'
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
   shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E9E9E9' if ri==0 else 'F7F7F7' if ri%2 else 'FFFFFF');pr.append(shade)
   borders=OxmlElement('w:tcBorders')
   for edge in ['top','left','bottom','right']:
    e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
   pr.append(borders)
   for p in cell.paragraphs:
    p.paragraph_format.space_after=Pt(4);p.paragraph_format.space_before=Pt(3);p.paragraph_format.line_spacing=1.04
    for run in p.runs:run.font.name='Times New Roman';run.font.size=Pt(9);run.font.bold=ri==0;run.font.color.rgb=BLACK
 for row in (tb.rows if len(tb.rows)<=15 else [tb.rows[-1]]):
  for cell in row.cells:
   for p in cell.paragraphs:p.paragraph_format.keep_with_next=True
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
  elif block.startswith('### '):doc.add_paragraph(block[4:],'Heading 2')
  else:
   p=doc.add_paragraph(block)
   if reference:
    p.paragraph_format.space_after=Pt(5)
    for run in p.runs:run.font.size=Pt(10)
 doc.save(OUT/f'HMAOS_{name}.docx');return doc

main=render('Benchmark_Manuscript');supp=render('Supplementary_Evidence')
response=Document();setup(response,'Response to review and project changes')
for block in (OUT/'RESPONSE_TO_REVIEW.md').read_text().split('\n\n'):
 block=block.strip()
 if block.startswith('# '):response.add_paragraph(block[2:],'Title')
 elif block.startswith('## '):response.add_paragraph(block[3:],'Heading 1')
 elif block:response.add_paragraph(block)
response.save(OUT/'HMAOS_Response_to_Review.docx')
print(json.dumps({'main_tables':len(main.tables),'main_figures':len(main.inline_shapes),'supplement_tables':len(supp.tables),'supplement_figures':len(supp.inline_shapes)}))
