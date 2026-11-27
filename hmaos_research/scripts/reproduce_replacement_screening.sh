#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
.venv/bin/python tools/prepare_replacement_sites.py
.venv/bin/python tools/audit_replacement_sites.py
