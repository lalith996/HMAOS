#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
HMAOS_PROFILE_PYTHON="${HMAOS_PYTHON:-.venv/bin/python}"
# Metadata only: no refit, no numerical reserved soil targets, no manuscript.
"$HMAOS_PROFILE_PYTHON" tools/run_profile_water_1994.py preflight
"$HMAOS_PROFILE_PYTHON" -m unittest discover -s tests -v > results/profile_water_1994/test_log.txt 2>&1
"$HMAOS_PROFILE_PYTHON" tools/build_profile_stage_review.py
