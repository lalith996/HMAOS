#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$project_root"

python_bin="${PYTHON_BIN:-$project_root/.venv/bin/python}"
PYTHONPATH=src "$python_bin" tools/acquire_sat_sources.py
if [[ ! -e results/sat_reserved/freeze_manifest.json ]]; then
    PYTHONPATH=src "$python_bin" tools/run_sat_reserved.py freeze
fi
PYTHONPATH=src "$python_bin" tools/run_sat_reserved.py verify
if [[ ! -e results/sat_reserved/report.json ]]; then
    PYTHONPATH=src "$python_bin" tools/run_sat_reserved.py evaluate
fi
PYTHONPATH=src "$python_bin" tools/audit_sat_reserved.py
"$python_bin" -m unittest tests.test_sat_advisory -v
