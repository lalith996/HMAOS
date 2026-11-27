"""Package the verified manuscript and bounded reproducibility material."""
from pathlib import Path
import json,shutil,hashlib,zipfile
from pypdf import PdfReader
root=Path(__file__).resolve().parents[1];out=root/'output/ipa_manuscript'
shutil.copy2(out/'layout_review/HMAOS_IPA_Manuscript.pdf',out/'HMAOS_IPA_Manuscript.pdf')
r=PdfReader(out/'HMAOS_IPA_Manuscript.pdf');assert len(r.pages)==26
image_ids=set()
for page in r.pages:
 for name,ref in page['/Resources'].get('/XObject',{}).items():
  if ref.get_object().get('/Subtype')=='/Image':image_ids.add(ref.idnum)
assert len(image_ids)==18
for p in r.pages:
 t=p.extract_text();assert '[[' not in t and '{{' not in t and len(t)>150
review={'status':'completed','main_pdf_pages':26,'pages_visually_reviewed':list(range(1,27)),'title_page_visually_reviewed':True,'figure_label_collisions_corrected':['Figure 3','Figure 6','Figure 9'],'unique_pdf_image_objects':18,'rendering':'Bundled LibreOffice with 110-dpi review images; scientific figures 300-dpi PNG plus SVG'}
(out/'LAYOUT_REVIEW.json').write_text(json.dumps(review,indent=2))
paths=[p for p in out.rglob('*') if p.is_file() and not any(x in p.parts for x in ['layout_review','title_page_review']) and p.suffix!='.zip' and p.name!='PACKAGE_MANIFEST.json']
repro=[]
for folder in ['src','configs','tests','scripts','tools']:
 for p in (root/folder).rglob('*'):
  if p.is_file() and p.suffix in ['.py','.json','.sh','.toml','.csv','.md'] and '__pycache__' not in p.parts and '.DS_Store' not in p.name:repro.append(p)
for p in (root/'docs').glob('*.md'):
 if any(k in p.name for k in ['PROTOCOL','RESERVATION','REVIEW','AUDIT','CLAIM_EVIDENCE']):repro.append(p)
folders=['evidence_replay','selective_advice','online_reliability','soil_water_repair','bushland_maize','profile_water','profile_water_1994','replacement_site','external_retrieval','crop_repair','adaptive_repair']
for folder in folders:
 for p in (root/'results'/folder).rglob('*'):
  if p.is_file() and p.suffix in ['.json','.jsonl','.gz','.txt','.html','.csv']:repro.append(p)
for name in ['pyproject.toml','README.md']:
 if (root/name).exists():repro.append(root/name)
manifest={'package_date':'2026-10-03','artifact_checksums':{str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},'reproducibility_checksums':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in repro},'raw_reserved_candidate_outcomes_included':False,'full_git_history_included':False,'raw_public_archives_included':False}
(out/'PACKAGE_MANIFEST.json').write_text(json.dumps(manifest,indent=2));paths.append(out/'PACKAGE_MANIFEST.json')
archive=out/'HMAOS_IPA_Paper_Package.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in paths:z.write(p,'HMAOS_IPA_Paper_Package/'+str(p.relative_to(out)))
 for p in repro:z.write(p,'HMAOS_IPA_Paper_Package/reproducibility/'+str(p.relative_to(root)))
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print(json.dumps({'pages':26,'unique_pdf_images':18,'package_files':len(paths)+len(repro),'package_MB':round(archive.stat().st_size/1048576,2),'main_DOCX_MB':round((out/'HMAOS_IPA_Manuscript.docx').stat().st_size/1048576,2)}))
