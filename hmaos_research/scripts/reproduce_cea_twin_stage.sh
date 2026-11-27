#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
TWIN_PY="${HMAOS_TWIN_PYTHON:-$PWD/.venv-twin/bin/python}"
DOC_PY="${HMAOS_DOCUMENT_PYTHON:-/Users/lalithmachavarapu/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3}"
# Uses saved outcomes. Does not overwrite the original experiments or call Qwen.
"$TWIN_PY" tools/audit_cea_twin_inputs.py
"$TWIN_PY" tools/build_cea_twin_evidence.py
"$DOC_PY" tools/build_cea_twin_report.py
"$TWIN_PY" tools/audit_cea_twin_stage.py
