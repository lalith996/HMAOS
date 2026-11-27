"""Freeze a label-blind retrieval benchmark, then score external source IDs."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import subprocess
import urllib.request
import numpy as np
from hmaos.ranked_retrieval import BM25Index,SubstringIndex
from hmaos.sources import sha256

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw/external_retrieval'
OUT=ROOT/'results/external_retrieval';OUT.mkdir(parents=True,exist_ok=True)


def write(name,value):
    (OUT/name).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')


def prepare():
    """Acquire immutable public bodies without interpreting benchmark labels."""
    pins=json.loads((OUT/'source_pins.json').read_text())
    RAW.mkdir(parents=True,exist_ok=True)
    for name,pin in pins['files'].items():
        path=ROOT/name
        if path.exists() and sha256(path)==pin['sha256']:continue
        request=urllib.request.Request(pin['url'],headers={'User-Agent':'HMAOS-research-source-replay'})
        with urllib.request.urlopen(request,timeout=45) as response:body=response.read()
        blob=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
        if (len(body)!=pin['size'] or hashlib.sha256(body).hexdigest()!=pin['sha256']
                or blob!=pin['git_blob_sha1']):
            raise ValueError('Public body does not match immutable source pin')
        path.write_bytes(body)
    (RAW/'pins.json').write_bytes((OUT/'source_pins.json').read_bytes())
    print('Verified public corpus and benchmark bodies; no labels interpreted.')


def inputs():
    pins=json.loads((RAW/'pins.json').read_text())
    for name,pin in pins['files'].items():
        if sha256(ROOT/name)!=pin['sha256']:raise ValueError('Pinned public source changed')
    documents=json.loads((RAW/'documents.json').read_text())
    entries=[];seen=set()
    for doc in documents:
        source_id=str(doc['id']).strip()
        if source_id in seen:raise ValueError('Duplicate corpus source ID')
        seen.add(source_id)
        for position,text in enumerate(doc['chunks']):
            if not isinstance(text,str):raise ValueError('Expected plain text chunk')
            entries.append({'id':source_id+f'::{position:06d}', 'source_id':source_id,
                            'title':doc['title'],'summary':text})
    # Label values are masked; no answer, context, title or source ID enters a query.
    queries=[{'qid':q['QID'],'query':q['question'],'kind':q['question_type']}
             for q in json.loads((RAW/'benchmark.json').read_text())]
    if len({q['qid'] for q in queries})!=len(queries):raise ValueError('Duplicate question ID')
    return entries,queries


def freeze():
    if (OUT/'freeze_manifest.json').exists():raise ValueError('Freeze already exists')
    entries,queries=inputs()
    write('masked_queries.json',queries)
    names=['docs/EXTERNAL_RETRIEVAL_RESERVATION.md','src/hmaos/ranked_retrieval.py',
        'src/hmaos/retrieval.py','src/hmaos/sources.py','tools/run_external_retrieval.py',
        'tests/test_ranked_retrieval.py','data/raw/external_retrieval/pins.json',
        'results/external_retrieval/source_pins.json',
        'data/raw/external_retrieval/benchmark.json','data/raw/external_retrieval/documents.json',
        'results/external_retrieval/masked_queries.json']
    write('freeze_manifest.json',{'status':'frozen_before_predictions_or_label_scoring',
        'source_label_values_inspected_for_design':False,
        'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'questions':len(queries),'corpus_chunks':len(entries),'bm25_k1':1.2,'bm25_b':.75,
        'hashes':{name:sha256(ROOT/name) for name in names}})
    print('Frozen masked queries and both retrieval methods before scoring.')


def interval(rows,metric):
    groups=defaultdict(list)
    for r in rows:groups[r['label_source_id']].append(r)
    keys=sorted(groups);rng=np.random.default_rng(20261003);differences=[]
    for _ in range(2000):
        sample=[r for i in rng.integers(0,len(keys),len(keys)) for r in groups[keys[i]]]
        differences.append(float(np.mean([r['bm25'][metric]-r['hmaos_substring'][metric] for r in sample])))
    return np.quantile(differences,[.025,.975]).tolist()


def evaluate():
    manifest=json.loads((OUT/'freeze_manifest.json').read_text())
    for name,digest in manifest['hashes'].items():
        if sha256(ROOT/name)!=digest:raise ValueError('Frozen executable/input changed: '+name)
    entries,queries=inputs();ranked={}
    for name,index in [('hmaos_substring',SubstringIndex(entries)),('bm25',BM25Index(entries))]:
        ranked[name]={}
        for i,q in enumerate(queries):
            ids=index.rank(q['query'],5)
            ranked[name][q['qid']]=[{'chunk_id':entries[j]['id'],'source_id':entries[j]['source_id']} for j in ids]
            if i%20==0:print(name,'ranked',i+1,'of',len(queries),flush=True)
        del index
    # Save label-blind predictions before opening reference values for scoring.
    write('ranked_predictions.json',ranked)
    labels=json.loads((RAW/'benchmark.json').read_text());rows=[];excluded=[]
    source_ids={e['source_id'] for e in entries}
    for q in labels:
        source=str(q['ID']).strip()
        if source not in source_ids:
            excluded.append({'qid':q['QID'],'reason':'author_reference_id_not_in_corpus'});continue
        row={'qid':q['QID'],'question_type':q['question_type'],'label_source_id':source}
        for name in ranked:
            predictions=ranked[name][q['QID']]
            ranks=[i+1 for i,p in enumerate(predictions) if p['source_id']==source]
            rank=min(ranks) if ranks else None
            row[name]={'author_document_hit_at_1':int(rank is not None and rank<=1),
                'author_document_hit_at_3':int(rank is not None and rank<=3),
                'author_document_hit_at_5':int(rank is not None),
                'author_document_reciprocal_rank_at_5':1/rank if rank else 0.,
                'ranks_are_chunk_positions':True}
        rows.append(row)
    if not rows:raise ValueError('No compatible external source labels; no valid benchmark score')
    metrics=('author_document_hit_at_1','author_document_hit_at_3','author_document_hit_at_5','author_document_reciprocal_rank_at_5')
    result={name:{m:float(np.mean([r[name][m] for r in rows])) for m in metrics} for name in ranked}
    subgroup={kind:{name:{m:float(np.mean([r[name][m] for r in rows if r['question_type']==kind])) for m in metrics} for name in ranked}
              for kind in sorted({r['question_type'] for r in rows})}
    write('report.json',{'status':'frozen_external_author_labelled_citation_retrieval_test',
        'questions':len(queries),'eligible_questions':len(rows),'source_groups':len({r['label_source_id'] for r in rows}),
        'corpus_chunks':len(entries),'methods':result,'subgroups':subgroup,'exclusions':excluded,
        'bm25_minus_hmaos_cluster_bootstrap_intervals':{m:interval(rows,m) for m in metrics},
        'source':'https://github.com/daan-ds/AgriAdviceQA','paper_doi':'10.3233/FAIA260518',
        'rank_unit':'chunks; relevance defined only by author reference document ID',
        'labels_are_exhaustive_relevance_judgements':False,'benchmark_labels_now_consumed':True,
        'new_algorithm_claim':False,'generated_answer_quality_measured':False,
        'action_quality_measured':False,'crop_or_water_validation':False,'q1_readiness_established':False})
    write('case_scores.json',rows)
    print(json.dumps({'methods':result,'eligible_questions':len(rows),'excluded_questions':len(excluded)},indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=('prepare','freeze','evaluate'))
    {'prepare':prepare,'freeze':freeze,'evaluate':evaluate}[p.parse_args().stage]()
