#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
HMAOS_EXTERNAL_PYTHON="${HMAOS_PYTHON:-.venv/bin/python}"
# Evaluate the frozen model; no fitting or manuscript generation.
"$HMAOS_EXTERNAL_PYTHON" tools/run_external_maize.py prepare
"$HMAOS_EXTERNAL_PYTHON" tools/run_external_maize.py evaluate
"$HMAOS_EXTERNAL_PYTHON" -m unittest discover -s tests -p 'test_timed_water.py' -v
"$HMAOS_EXTERNAL_PYTHON" tools/build_external_water_review.py
