"""Combine the unchanged evidence release with the new paper and diagnostics."""
from pathlib import Path
import hashlib,json,zipfile,shutil
B=Path(__file__).resolve().parents[1];O=B/'output/sat_paper_20261022';P=B/'output/sat_flux_20261022'
for n in ['Benchmark_Manuscript','Supplementary_Evidence','Response_to_Review']:
 shutil.copy2(O/'qa'/n/f'HMAOS_{n}.pdf',O/f'HMAOS_{n}.pdf')
files={}
with zipfile.ZipFile(P/'HMAOS_SAT_evidence_20261022.zip') as z:
 for n in z.namelist():
  if n.endswith('/'):continue
  rel=n.split('/',1)[1]
  if rel=='PACKAGE_MANIFEST.json':rel='PRIMARY_PACKAGE_MANIFEST.json'
  files[rel]=z.read(n)
extra=['src/hmaos/cotton_diagnostics.py','tests/test_cotton_diagnostics.py','tools/run_sat_diagnostics.py','tools/plot_sat_diagnostics.py','tools/build_sat_paper.py','tools/render_sat_paper.py','tools/audit_sat_paper.py','tools/package_sat_paper.py','scripts/reproduce_sat_paper.sh','docs/REVIEW_TO_CURRENT_PROJECT_ASSESSMENT_20261022.md','docs/SAT_PAPER_COMPLETION_20261022.md']
for p in extra:files[p]=(B/p).read_bytes()
for p in O.rglob('*'):
 if p.is_file() and 'qa' not in p.relative_to(O).parts and p.suffix not in ['.zip'] and p.name not in ['package_check.json']:
  files[str(p.relative_to(B))]=p.read_bytes()
old=files['README.md'].decode();files['PRIMARY_README.md']=old.encode()
files['README.md']=b'''# HMAOS cotton benchmark paper and evidence

Start with output/sat_paper_20261022/HMAOS_Benchmark_Manuscript.docx (or PDF), its Supplementary_Evidence and Response_to_Review companions.

This is an anonymous benchmark draft. The selected candidate failed both primary comparisons. Added factorial, calibration, delay and observed-risk diagnostics are post hoc on consumed 2023 targets. They do not establish operational superiority or measured farm benefits.

## Reproduce numerical results

Create a Python environment and install requirements-cotton.txt as described in PRIMARY_README.md. Run scripts/reproduce_sat_flux.sh for the unchanged primary study, and scripts/reproduce_sat_paper.sh for added diagnostics and paper content. HMAOS_PYTHON may select an existing compatible interpreter. The latter script checks the included DOCX files but does not render them; authoring requires python-docx and LibreOffice. Portable numerical replay was checked with the existing local dependencies; fresh installation on other platforms is not claimed.

The focused archive contains cotton tests, not all 107 tests in the full development workspace. That full-suite result is reported in paper_audit.json. The numerical tables use JSON/CSV results, while a separate manual scope audit maps every citation-bearing manuscript paragraph to its sources. No systematic literature review is claimed.

## Decisions pending

The author list is not fixed. Authors must provide authorship and declarations, approve the scientific text, choose a code licence and arrange a permanent public deposit. Source data retain their original CC0 provenance. This local package has not been published and has no public release identifier. Check the current journal submission requirements. Acceptance and a superior operational-system claim remain unestablished.

PACKAGE_MANIFEST.json hashes the files in this archive; PRIMARY_PACKAGE_MANIFEST.json retains the earlier package manifest. The frozen study files are unchanged. New paper files live in output/sat_paper_20261022.
'''
manifest={k:hashlib.sha256(v).hexdigest() for k,v in files.items()}
files['PACKAGE_MANIFEST.json']=json.dumps(manifest,indent=2).encode()
zip_path=O/'HMAOS_SAT_Paper_and_Evidence_20261022.zip'
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED) as z:
 for k,v in sorted(files.items()):z.writestr('HMAOS_SAT_Paper_and_Evidence_20261022/'+k,v)
with zipfile.ZipFile(zip_path) as z:
 assert z.testzip() is None
 for k,h in manifest.items():assert hashlib.sha256(z.read('HMAOS_SAT_Paper_and_Evidence_20261022/'+k)).hexdigest()==h
check={'status':'PASS','files':len(files),'bytes':zip_path.stat().st_size,'sha256':hashlib.sha256(zip_path.read_bytes()).hexdigest(),'manifest_verified':True}
(O/'package_check.json').write_text(json.dumps(check,indent=2));print(check)
