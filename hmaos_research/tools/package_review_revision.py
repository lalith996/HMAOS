"""Package the local review revision with a checked file manifest."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output/ipa_revision_20261014"
ZIP = OUT / "HMAOS_Review_Revision_Package.zip"
PREFIX = "HMAOS_Review_Revision_Package"


def add_file(files: dict[str, Path], path: Path, name: str) -> None:
    if not path.is_file():
        raise FileNotFoundError(path)
    files[name] = path


def add_tree(files: dict[str, Path], path: Path, name: str, suffixes: set[str] | None = None) -> None:
    for item in sorted(path.rglob("*")):
        if item.is_file() and "__pycache__" not in item.parts and (suffixes is None or item.suffix in suffixes):
            add_file(files, item, f"{name}/{item.relative_to(path)}")


def main() -> None:
    files: dict[str, Path] = {}
    for item in sorted(OUT.iterdir()):
        if item.is_file() and item != ZIP and item.name not in {"RESPONSE_TO_REVIEW.md", "manuscript_source.md"}:
            add_file(files, item, f"deliverables/{item.name}")
    add_tree(files, OUT / "figures", "deliverables/figures")
    add_tree(files, OUT / "source_records", "deliverables/source_records")

    add_file(files, ROOT / "README.md", "reproducibility/README.md")
    add_file(files, ROOT / "pyproject.toml", "reproducibility/pyproject.toml")
    add_tree(files, ROOT / "src/hmaos", "reproducibility/src/hmaos", {".py"})
    add_tree(files, ROOT / "tests", "reproducibility/tests", {".py"})
    add_tree(files, ROOT / "configs", "reproducibility/configs", {".json"})
    for name in (
        "run_advisory_benchmark_revision.py", "build_review_revision.py",
        "render_review_revision.py", "audit_review_revision.py",
        "package_review_revision.py",
        "build_ipa_manuscript.py", "render_ipa_manuscript.py",
    ):
        add_file(files, ROOT / "tools" / name, f"reproducibility/tools/{name}")
    for name in (
        "ADVISORY_BENCHMARK_REVISION_PROTOCOL.md",
        "INDEPENDENT_ADVISORY_VALIDATION_PLAN.md",
        "ONLINE_RELIABILITY_PROTOCOL.md", "SELECTIVE_ADVICE_PROTOCOL.md",
        "EVIDENCE_REPLAY_PROTOCOL.md", "PROFILE_WATER_PROTOCOL.md",
        "REPLACEMENT_SITE_RESERVATION.md",
    ):
        add_file(files, ROOT / "docs" / name, f"reproducibility/docs/{name}")
    add_tree(files, ROOT / "data/processed/flanders", "reproducibility/data/processed/flanders")
    add_tree(files, ROOT / "results/advisory_benchmark_revision", "reproducibility/results/advisory_benchmark_revision")
    for part, names in {
        "selective_advice": ("report.json", "frozen_model.json", "freeze_manifest.json", "source_audit.json"),
        "online_reliability": ("report.json", "freeze_manifest.json", "source_audit.json"),
        "evidence_replay": ("report.json",),
        "external_retrieval": ("report.json", "source_pins.json"),
        "profile_water": ("report.json", "source_pins.json", "freeze_manifest.json"),
        "replacement_site": ("report.json",),
        "soil_water_repair": ("report.json", "freeze_manifest.json"),
    }.items():
        for name in names:
            add_file(files, ROOT / "results" / part / name, f"reproducibility/results/{part}/{name}")
    add_file(files, ROOT / "output/ipa_manuscript/document_model.json", "reproducibility/output/ipa_manuscript/document_model.json")
    add_tree(files, ROOT / "output/ipa_manuscript/figures", "reproducibility/output/ipa_manuscript/figures", {".png", ".svg"})

    manifest = {
        "package": PREFIX,
        "date": "2026-10-14",
        "status": "Local exploratory revision; no public deposit or independent intervention validation",
        "files": [
            {"path": name, "bytes": path.stat().st_size, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
            for name, path in sorted(files.items())
        ],
    }
    payload = json.dumps(manifest, indent=2).encode()
    with ZipFile(ZIP, "w", ZIP_DEFLATED, compresslevel=7) as bundle:
        for name, path in sorted(files.items()):
            bundle.write(path, f"{PREFIX}/{name}")
        bundle.writestr(f"{PREFIX}/PACKAGE_MANIFEST.json", payload)
    with ZipFile(ZIP) as bundle:
        if bundle.testzip() is not None:
            raise RuntimeError("ZIP integrity failure")
        assert len(bundle.namelist()) == len(files) + 1
    print(json.dumps({"zip": str(ZIP), "files": len(files), "bytes": ZIP.stat().st_size}, indent=2))


if __name__ == "__main__":
    main()
