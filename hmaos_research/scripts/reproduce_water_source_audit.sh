#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
HMAOS_AUDIT_PYTHON="${HMAOS_PYTHON:-.venv/bin/python}"
"$HMAOS_AUDIT_PYTHON" tools/prepare_soil_water_inputs.py
"$HMAOS_AUDIT_PYTHON" tools/audit_water_sources.py
