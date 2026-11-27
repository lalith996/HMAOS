"""Block manuscript export if numerical evidence or generated text has drifted."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from render_manuscript import render, values

ROOT = Path(__file__).resolve().parents[1]


def check():
    snapshot = json.loads((ROOT / 'docs/VERIFIED_RESULTS.json').read_text())
    manuscript = (ROOT / 'docs/HMAOS_MANUSCRIPT_2026.md').read_text()
    for source in snapshot['sources'].values():
        actual = hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest()
        if actual != source['sha256']:
            raise ValueError(f"Evidence changed since verified snapshot: {source['path']}")
    if manuscript != render(snapshot):
        raise ValueError('Manuscript differs from verified snapshot/template; regenerate it')
    for forbidden in ('0.643 kg/m', '0.204 kg/m', '8.3% yield', '18.9% improvement'):
        if forbidden in manuscript:
            raise ValueError(f'Excluded original claim found: {forbidden}')
    reports = snapshot['reports']
    if reports['crop_response']['validated_for_intervention_planning']:
        raise ValueError('Current crop model must retain its failed-validation status')
    if not reports['evidence_replay']['summary']['hmaos_equals_equally_gated_rule']:
        raise ValueError('Equivalence result changed: review interpretation before export')
    manifest = json.loads((ROOT / 'docs/MANUSCRIPT_RENDER_MANIFEST.json').read_text())
    for key, relative in [('template', 'docs/HMAOS_MANUSCRIPT.template.md'),
                          ('snapshot', 'docs/VERIFIED_RESULTS.json'), ('manuscript', 'docs/HMAOS_MANUSCRIPT_2026.md')]:
        if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != manifest[key + '_sha256']:
            raise ValueError(f'Stale render manifest: {relative}')
    print(f"Verified {len(values(snapshot))} generated result fields and {len(snapshot['sources'])} evidence digests")

if __name__ == '__main__':
    check()
