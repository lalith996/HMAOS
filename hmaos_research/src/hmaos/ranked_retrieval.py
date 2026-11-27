"""Standard lexical baselines; neither is a new algorithm or language model."""
from collections import Counter, defaultdict
import json
import math
import re
import numpy as np


def terms(text):
    return re.findall(r'[a-z0-9]+',text.lower())


class SubstringIndex:
    """Cached, exact ranking semantics of hmaos.retrieval.retrieve."""
    def __init__(self, entries):
        self.entries=entries
        self.passages=[f"{e['title']} {e['summary']}".lower() for e in entries]
        self.cache={}

    def rank(self, query, limit=5):
        scores=np.zeros(len(self.entries))
        for term in set(terms(query)):
            if len(term)<=2:continue
            if term not in self.cache:
                self.cache[term]=np.fromiter((term in p for p in self.passages),bool,len(self.passages))
            scores+=self.cache[term]
        return ordered(self.entries,scores,limit)


def ordered(entries,scores,limit):
    if limit<1:raise ValueError('Positive retrieval limit required')
    eligible=np.flatnonzero(scores>0)
    return sorted(eligible,key=lambda i:(-scores[i],entries[i]['id']))[:limit]


class BM25Index:
    def __init__(self, entries, k1=1.2, b=.75):
        if k1<=0 or not 0<=b<=1:raise ValueError('Invalid BM25 parameters')
        self.entries=entries;self.k1=k1;self.b=b
        postings=defaultdict(list);length=[]
        for i,e in enumerate(entries):
            words=terms(f"{e['title']} {e['summary']}");length.append(len(words))
            for word,n in Counter(words).items():postings[word].append((i,n))
        self.length=np.array(length,dtype=float);self.mean_length=float(np.mean(self.length)) if length else 0
        self.postings={word:(np.array([i for i,_ in rows]),np.array([n for _,n in rows],float))
                       for word,rows in postings.items()}

    def rank(self, query, limit=5):
        scores=np.zeros(len(self.entries));n=len(self.entries)
        if not self.mean_length:return []
        for word in set(terms(query)):
            if word not in self.postings:continue
            indices,tf=self.postings[word];df=len(indices)
            idf=math.log(1+(n-df+.5)/(df+.5))
            scores[indices]+=idf*tf*(self.k1+1)/(tf+self.k1*(1-self.b+self.b*self.length[indices]/self.mean_length))
        return ordered(self.entries,scores,limit)


def retrieve_bm25(query, evidence_path, *, limit=3):
    """Optional citation component with the existing evidence-entry interface."""
    entries=json.loads(evidence_path.read_text());index=BM25Index(entries)
    return [entries[i] for i in index.rank(query,limit)]
