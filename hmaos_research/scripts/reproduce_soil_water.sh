#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
HMAOS_SOIL_PYTHON="${HMAOS_PYTHON:-.venv/bin/python}"
# Frozen evaluation only. No development fitting or manuscript generation.
"$HMAOS_SOIL_PYTHON" tools/prepare_soil_water_inputs.py
"$HMAOS_SOIL_PYTHON" tools/run_soil_water_repair.py evaluate
"$HMAOS_SOIL_PYTHON" -m unittest discover -s tests -p 'test_soil_water_repair.py' -v
"$HMAOS_SOIL_PYTHON" tools/build_soil_water_review.py
