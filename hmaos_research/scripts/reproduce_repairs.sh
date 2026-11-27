#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
HMAOS_REPAIR_PYTHON="${HMAOS_PYTHON:-.venv/bin/python}"
# Keep tracked freezes. Neither refit to held-out outcomes nor render a manuscript.
"$HMAOS_REPAIR_PYTHON" tools/prepare_repair_inputs.py
"$HMAOS_REPAIR_PYTHON" tools/run_adaptive_repair.py evaluate
"$HMAOS_REPAIR_PYTHON" tools/run_crop_repair.py evaluate
"$HMAOS_REPAIR_PYTHON" tools/check_crop_simple_baseline.py
"$HMAOS_REPAIR_PYTHON" -m unittest discover -s tests -v
"$HMAOS_REPAIR_PYTHON" tools/build_repair_review.py
