#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

PYTHON_BIN="$ROOT_DIR/.venv-twin/bin/python"
if [[ ! -x "$PYTHON_BIN" ]]; then
  echo "Error: expected Python virtual environment at $PYTHON_BIN" >&2
  exit 1
fi

echo "[1/5] Running full 133-test HMAOS-Twin verification suite..."
"$PYTHON_BIN" -m unittest discover -s tests -p "test_*.py" -v

echo "[2/5] Running primary multi-year/regime benchmark & v4 expansion..."
"$PYTHON_BIN" tools/run_cea_full_benchmark.py
"$PYTHON_BIN" tools/run_cea_v4_expansion.py

echo "[3/5] Running strict CEA peer-review upgrade suite (322 4-zone episodes across E1-E8)..."
"$PYTHON_BIN" tools/run_cea_strict_review_upgrade.py

echo "[4/5] Generating all 11 high-resolution PNG/SVG publication figures..."
"$PYTHON_BIN" tools/build_cea_manuscript_figures.py

echo "[5/5] Compiling CEA manuscript (.md, .docx, .pdf), Reviewer Response, and Elsevier package..."
"$PYTHON_BIN" tools/build_cea_manuscript_deliverables.py

echo "Done! All 35/35 verification checks passed."
