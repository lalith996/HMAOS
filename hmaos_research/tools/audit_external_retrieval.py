"""Check frozen provenance and recompute scores from saved ranks and source IDs."""
from collections import Counter,defaultdict
import json
from pathlib import Path
import subprocess
import numpy as np
from hmaos.sources import sha256

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/external_retrieval'
def read(name):return json.loads((OUT/name).read_text())
manifest=read('freeze_manifest.json')
for name,digest in manifest['hashes'].items():
    if sha256(ROOT/name)!=digest:raise ValueError('Freeze changed: '+name)
subprocess.run(['git','merge-base','--is-ancestor',manifest['git_commit'],'HEAD'],cwd=ROOT,check=True)
predictions=read('ranked_predictions.json');report=read('report.json');rows=read('case_scores.json')
labels=json.loads((ROOT/'data/raw/external_retrieval/benchmark.json').read_text())
documents=json.loads((ROOT/'data/raw/external_retrieval/documents.json').read_text())
source_ids={str(d['id']).strip() for d in documents}
valid_chunks={str(d['id']).strip()+f'::{i:06d}':str(d['id']).strip()
              for d in documents for i in range(len(d['chunks']))}
references={q['QID']:q for q in labels}
expected={qid for qid,q in references.items() if str(q['ID']).strip() in source_ids}
if len(rows)!=len(expected) or {r['qid'] for r in rows}!=expected:
    raise ValueError('Scored question set differs from literal label eligibility')
excluded={q['qid'] for q in report['exclusions']}
if excluded!=set(references)-expected:raise ValueError('Exclusions do not account for all questions')
methods=('hmaos_substring','bm25')
metrics=('author_document_hit_at_1','author_document_hit_at_3','author_document_hit_at_5',
         'author_document_reciprocal_rank_at_5')
for method in methods:
    if {int(q) for q in predictions[method]}!=set(references):raise ValueError('Incomplete predictions')
    for sequence in predictions[method].values():
        if len(sequence)>5 or len({p['chunk_id'] for p in sequence})!=len(sequence):
            raise ValueError('Invalid rank length or duplicate chunk')
        if any(valid_chunks.get(p['chunk_id'])!=p['source_id'] for p in sequence):
            raise ValueError('Prediction source is not its corpus parent')
for r in rows:
    ref=references[r['qid']]
    if r['label_source_id']!=str(ref['ID']).strip() or r['question_type']!=ref['question_type']:
        raise ValueError('Case label mismatch')
    for method in methods:
        ranks=[i+1 for i,p in enumerate(predictions[method][str(r['qid'])])
               if p['source_id']==r['label_source_id']]
        rank=min(ranks) if ranks else None
        values=[int(rank is not None and rank<=k) for k in (1,3,5)]+[1/rank if rank else 0.]
        for metric,value in zip(metrics,values):
            if r[method][metric]!=value:raise ValueError('Case metric differs from saved ranking')
for method in methods:
    for metric in metrics:
        aggregate=float(np.mean([r[method][metric] for r in rows]))
        if not np.isclose(aggregate,report['methods'][method][metric],rtol=0,atol=1e-12):
            raise ValueError('Aggregate does not match saved ranks')
        for kind in report['subgroups']:
            value=float(np.mean([r[method][metric] for r in rows if r['question_type']==kind]))
            if not np.isclose(value,report['subgroups'][kind][method][metric],rtol=0,atol=1e-12):
                raise ValueError('Subgroup aggregate differs')
groups=defaultdict(list)
for r in rows:groups[r['label_source_id']].append(r)
keys=sorted(groups)
for metric in metrics:
    rng=np.random.default_rng(20261003);differences=[]
    for _ in range(2000):
        sample=[r for i in rng.integers(0,len(keys),len(keys)) for r in groups[keys[i]]]
        differences.append(float(np.mean([r['bm25'][metric]-r['hmaos_substring'][metric] for r in sample])))
    if not np.allclose(np.quantile(differences,[.025,.975]),
            report['bm25_minus_hmaos_cluster_bootstrap_intervals'][metric],rtol=0,atol=1e-12):
        raise ValueError('Cluster bootstrap interval mismatch')
if (report['questions']!=len(labels) or report['eligible_questions']!=len(rows)
        or report['source_groups']!=len(groups) or report['corpus_chunks']!=len(valid_chunks)):
    raise ValueError('Reported source or question counts differ')
for key in ('new_algorithm_claim','generated_answer_quality_measured','action_quality_measured',
            'crop_or_water_validation','q1_readiness_established','labels_are_exhaustive_relevance_judgements'):
    if report[key] is not False:raise ValueError('Unsupported claim enabled')
paths=['freeze_manifest.json','source_pins.json','ranked_predictions.json','case_scores.json','report.json','test_log.txt']
audit={'status':'passed','frozen_hashes_verified':True,'metrics_recomputed_from_saved_ranks':True,
       'bootstrap_recomputed':True,'question_types':dict(Counter(r['question_type'] for r in rows)),
       'eligible_questions':len(rows),'source_groups':len(groups),
       'masked_query_fields':['qid','query','kind'],'reference_values_enter_ranking':False,
       'audit_code_sha256':sha256(Path(__file__)),
       'output_hashes':{name:sha256(OUT/name) for name in paths}}
(OUT/'audit.json').write_text(json.dumps(audit,indent=2,sort_keys=True)+'\n')
print(json.dumps(audit,indent=2))
