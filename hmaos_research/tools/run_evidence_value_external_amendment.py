"""Preserve the failed initial run; freeze a parser-only amendment, then score.

The original policy/score module and its initial freeze remain byte-identical.
Only the GCEF annual boundary handling is replaced. German scores were not
produced by the initial run. Karnataka's original score remains the primary
record and its amended rerun is a consistency check, not new confirmation.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

from hmaos.evidence_value_sources_amendment import load_germany_daily


ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "results/evidence_value_external"
NEW = ROOT / "results/evidence_value_external_parser_amendment"
AMENDMENT_FILES = (
    "src/hmaos/evidence_value_sources_amendment.py",
    "tools/run_evidence_value_external_amendment.py",
    "docs/EVIDENCE_VALUE_PARSER_AMENDMENT.md",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def original_module():
    spec = importlib.util.spec_from_file_location("frozen_evidence_value_run", ROOT / "tools/run_evidence_value_external.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def freeze_amendment():
    original = original_module()
    original.verify_freeze()
    if not (OLD / "report.json").exists():
        raise FileNotFoundError("Initial incomplete report must be preserved first")
    if NEW.exists():
        raise FileExistsError("Amendment already exists")
    NEW.mkdir(parents=True)
    (NEW / "freeze_manifest.json").write_bytes((OLD / "freeze_manifest.json").read_bytes())
    manifest = {
        "state": "parser-only amendment after initial German source exclusion; no German metrics inspected",
        "initial_report_sha256": sha(OLD / "report.json"),
        "original_freeze_manifest_sha256": sha(OLD / "freeze_manifest.json"),
        "amendment_files_sha256": {path: sha(ROOT / path) for path in AMENDMENT_FILES},
    }
    (NEW / "parser_amendment_manifest.json").write_text(json.dumps(manifest, indent=2))
    print(json.dumps({"status": "amendment_frozen", "path": str(NEW)}, indent=2))


def evaluate_amendment():
    original = original_module()
    original.verify_freeze()
    manifest = json.loads((NEW / "parser_amendment_manifest.json").read_text())
    if sha(OLD / "report.json") != manifest["initial_report_sha256"]:
        raise ValueError("Initial report changed")
    if sha(OLD / "freeze_manifest.json") != manifest["original_freeze_manifest_sha256"]:
        raise ValueError("Original freeze changed")
    for path, expected in manifest["amendment_files_sha256"].items():
        if sha(ROOT / path) != expected:
            raise ValueError(f"Amendment changed: {path}")
    original.OUT = NEW
    original.load_germany_daily = load_germany_daily
    original.evaluate()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("freeze", "evaluate"))
    if parser.parse_args().action == "freeze":
        freeze_amendment()
    else:
        evaluate_amendment()
