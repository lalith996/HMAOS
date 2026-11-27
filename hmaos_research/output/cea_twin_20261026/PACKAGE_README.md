# HMAOS farm and crop simulation stage

This package contains the 15-page report, figures, saved engineering outputs, input provenance and the source needed for this stage. It is not a complete backup of every previous HMAOS dataset and is not a submission-ready efficacy study.

Open output/cea_twin_20261026/HMAOS_Farm_and_Crop_Simulation_Report.pdf or the editable DOCX. Read docs/CEA_TWIN_STAGE_REVIEW_20261027.md for remaining work and the exposure ledger.

## Reproduce from saved evidence

Use Python 3.13 and install output/cea_twin_20261026/environment.lock.txt in a fresh environment. Set HMAOS_TWIN_PYTHON to that environment's Python. Set HMAOS_DOCUMENT_PYTHON to a Python environment with python-docx (or the Codex bundled document runtime). Run scripts/reproduce_cea_twin_stage.sh.

The default path uses saved experiment results. It does not call Qwen or overwrite original experiment outputs. Render the regenerated DOCX with the bundled document renderer for a fresh PDF.

The test_suite.log records the 115-test suite run in the complete workspace. This stage package includes the 8 new policy tests; it does not claim that a partial package recreates all earlier test dependencies. Run the new tests with PYTHONPATH=src python -m unittest discover -s tests.

## New experimental runs

Use a separate copy/run directory to preserve the original evidence. Install Ollama and the exact qwen2.5:3b model digest recorded in local_genai_probe.json to reproduce language-model plumbing. Runtime differences can change responses even at temperature zero. The unguarded loop's exact original source is closed_loop_v1_source.py; the pre-repair policy source is twin_policy_v1_source.py. Source-resolution records identify every version.

## Scientific and release limits

All harvest results here are uncalibrated example simulations. The initial probes preserve an upstream rainfall-runoff assumption; the controller demonstrations explicitly change it. The guarded controller is post-hoc development evidence. Iowa target files were not acquired and no frozen test split exists yet. Public input provenance is included for private reproducibility; review each source's license before public redistribution. Author declarations are not finalized.
