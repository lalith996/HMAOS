"""Small deterministic citation retriever for source-grounded decision notes."""

from __future__ import annotations

import json
from pathlib import Path
import re


def retrieve(query: str, evidence_path: Path, *, limit: int = 3) -> list[dict]:
    entries = json.loads(evidence_path.read_text())
    terms = set(re.findall(r"[a-z0-9]+", query.lower()))
    scored = []
    for entry in entries:
        passage = f"{entry['title']} {entry['summary']}".lower()
        score = sum(term in passage for term in terms if len(term) > 2)
        if score:
            scored.append((score, entry))
    return [entry for _, entry in sorted(scored, key=lambda item: (-item[0], item[1]["id"]))[:limit]]


def explain_decision(action: dict, evidence_path: Path) -> dict:
    evidence = retrieve(json.dumps(action), evidence_path)
    return {"action": action, "evidence": evidence,
            "caveat": "Source retrieval supports traceability, not agronomic safety or measured policy efficacy."}
