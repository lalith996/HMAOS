#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
PYTHON=${HMAOS_PYTHON:-.venv/bin/python}
export PYTHONPATH=src
"$PYTHON" tools/run_sat_flux.py verify
"$PYTHON" tools/audit_sat_flux.py
"$PYTHON" tools/replicate_sat_flux.py
"$PYTHON" tools/verify_sat_service.py
"$PYTHON" -m unittest discover -s tests -p 'test_cotton*.py' -q
"$PYTHON" tools/build_sat_flux_evidence.py
