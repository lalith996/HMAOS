"""Package this stage for private review and recovery, excluding runtime binaries."""
from pathlib import Path
import zipfile,json,hashlib,shutil
B=Path(__file__).resolve().parents[1];O=B/'output/cea_twin_20261026'
shutil.copy2(O/'render_final/HMAOS_Farm_and_Crop_Simulation_Report.pdf',O/'HMAOS_Farm_and_Crop_Simulation_Report.pdf')
readme='''# HMAOS farm and crop simulation stage\n\nThis package contains the 15-page report, figures, saved engineering outputs, input provenance and the source needed for this stage. It is not a complete backup of every previous HMAOS dataset and is not a submission-ready efficacy study.\n\nOpen output/cea_twin_20261026/HMAOS_Farm_and_Crop_Simulation_Report.pdf or the editable DOCX. Read docs/CEA_TWIN_STAGE_REVIEW_20261027.md for remaining work and the exposure ledger.\n\n## Reproduce from saved evidence\n\nUse Python 3.13 and install output/cea_twin_20261026/environment.lock.txt in a fresh environment. Set HMAOS_TWIN_PYTHON to that environment's Python. Set HMAOS_DOCUMENT_PYTHON to a Python environment with python-docx (or the Codex bundled document runtime). Run scripts/reproduce_cea_twin_stage.sh.\n\nThe default path uses saved experiment results. It does not call Qwen or overwrite original experiment outputs. Render the regenerated DOCX with the bundled document renderer for a fresh PDF.\n\nThe test_suite.log records the 115-test suite run in the complete workspace. This stage package includes the 8 new policy tests; it does not claim that a partial package recreates all earlier test dependencies. Run the new tests with PYTHONPATH=src python -m unittest discover -s tests.\n\n## New experimental runs\n\nUse a separate copy/run directory to preserve the original evidence. Install Ollama and the exact qwen2.5:3b model digest recorded in local_genai_probe.json to reproduce language-model plumbing. Runtime differences can change responses even at temperature zero. The unguarded loop's exact original source is closed_loop_v1_source.py; the pre-repair policy source is twin_policy_v1_source.py. Source-resolution records identify every version.\n\n## Scientific and release limits\n\nAll harvest results here are uncalibrated example simulations. The initial probes preserve an upstream rainfall-runoff assumption; the controller demonstrations explicitly change it. The guarded controller is post-hoc development evidence. Iowa target files were not acquired and no frozen test split exists yet. Public input provenance is included for private reproducibility; review each source's license before public redistribution. Author declarations are not finalized.\n'''
(O/'PACKAGE_README.md').write_text(readme)
files=[]
files += list(O.glob('*.json'))+list(O.glob('*.csv'))+list(O.glob('*.docx'))+list(O.glob('*.pdf'))+list(O.glob('*.md'))+list(O.glob('*.log'))+list(O.glob('*_source.py'))+[O/'environment.lock.txt']
files += list((O/'figures').glob('*.png'))+list((O/'figures').glob('*.svg'))
files += list((B/'data/raw/cea_twin_20261026').rglob('*'))
files += [O/'source_metadata/notebooks.json']
files += list((B/'tools').glob('*cea*.py'))
files += [B/'src/hmaos/twin_policy.py',B/'src/hmaos/__init__.py',B/'tests/test_twin_policy.py',B/'scripts/reproduce_cea_twin_stage.sh',B/'docs/CEA_TWIN_STAGE_REVIEW_20261027.md',B/'output/sat_flux_20261022/tables/reserved_metrics.csv']
files=sorted(set(p for p in files if p.is_file() and p.name not in ['PACKAGE_MANIFEST.json','package_check.json','layout_review.json']))
manifest=[dict(path=str(p.relative_to(B)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files]
(O/'PACKAGE_MANIFEST.json').write_text(json.dumps(manifest,indent=2))
zpath=O/'HMAOS_Crop_Twin_Report_and_Evidence_20261027.zip'
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED) as z:
 for p in files+[O/'PACKAGE_MANIFEST.json']:z.write(p,str(p.relative_to(B)))
with zipfile.ZipFile(zpath) as z:
 assert z.testzip() is None
 for item in manifest:assert hashlib.sha256(z.read(item['path'])).hexdigest()==item['sha256']
(O/'package_check.json').write_text(json.dumps(dict(status='PASS',files=len(manifest),bytes=zpath.stat().st_size,zip_sha256=hashlib.sha256(zpath.read_bytes()).hexdigest()),indent=2))
print(zpath, len(manifest),'files',zpath.stat().st_size,'bytes')
