#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
HMAOS_RESEARCH_PYTHON="${HMAOS_PYTHON:-.venv/bin/python}"
"$HMAOS_RESEARCH_PYTHON" tools/run_selective_advice.py prepare
"$HMAOS_RESEARCH_PYTHON" tools/run_selective_advice.py evaluate
"$HMAOS_RESEARCH_PYTHON" tools/run_online_reliability.py prepare
"$HMAOS_RESEARCH_PYTHON" tools/run_online_reliability.py evaluate
"$HMAOS_RESEARCH_PYTHON" -m unittest discover -s tests -v
"$HMAOS_RESEARCH_PYTHON" tools/build_reliability_review.py
