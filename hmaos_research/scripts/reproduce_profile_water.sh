#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
HMAOS_PROFILE_PYTHON="${HMAOS_PYTHON:-.venv/bin/python}"
# Download opaque pinned files, never refit or regenerate manuscripts.
"$HMAOS_PROFILE_PYTHON" -c 'from tools.run_profile_water import prepare; prepare(True)'
"$HMAOS_PROFILE_PYTHON" tools/run_profile_water.py evaluate
"$HMAOS_PROFILE_PYTHON" -m unittest discover -s tests -p 'test_profile_water.py' -v
"$HMAOS_PROFILE_PYTHON" tools/build_profile_water_review.py
