#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
PYTHON=${HMAOS_PYTHON:-.venv/bin/python}
export PYTHONPATH=src
"$PYTHON" tools/run_sat_diagnostics.py
"$PYTHON" tools/plot_sat_diagnostics.py
"$PYTHON" tools/build_sat_paper.py
"$PYTHON" tools/audit_sat_paper.py
