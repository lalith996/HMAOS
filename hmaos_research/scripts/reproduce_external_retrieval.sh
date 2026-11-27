#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
.venv/bin/python tools/run_external_retrieval.py prepare
.venv/bin/python tools/run_external_retrieval.py evaluate
.venv/bin/python tools/audit_external_retrieval.py
