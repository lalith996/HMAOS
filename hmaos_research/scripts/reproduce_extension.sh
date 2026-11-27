#!/usr/bin/env bash
set -euo pipefail
project_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"
export PYTHONPATH="$project_root/src${PYTHONPATH:+:$PYTHONPATH}"
python3 -m hmaos.cli --root "$project_root" evidence-replay >/dev/null
python3 -m hmaos.cli --root "$project_root" crop-response >/dev/null
python3 -m hmaos.cli --root "$project_root" planner-benchmark >/dev/null
python3 tools/audit_retrieval_effect.py >/dev/null
python3 tools/build_verified_results.py
python3 tools/build_extension_figures.py
python3 tools/build_verified_results.py
python3 tools/render_manuscript.py
python3 tools/check_manuscript_results.py
python3 -m unittest discover -s tests -v
