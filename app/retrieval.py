"""BM25 lexical retrieval over approved passages; dense RAG is a future extension."""
import json, math
from dataclasses import dataclass
from . import config
from .textutil import informative_tokens, tokenize, with_prefixes
K1, B = 1.5, 0.75
@dataclass
class Hit:
    passage: dict
    score: float
    confidence: float
    coverage: float

def load_passages():
    items=json.loads((config.DATA_DIR/'passages.json').read_text(encoding='utf-8'))
    return [p for p in items if p.get('status') == 'approved']

def _doc_text(p):
    parts=[p.get('keywords','')]
    for lang in ('en','hi','mr'):
        parts.extend([p.get('title',{}).get(lang,''),p.get('text',{}).get(lang,'')])
    return ' '.join(parts)
class Retriever:
    def __init__(self, passages=None):
        self.passages=passages if passages is not None else load_passages()
        self.docs=[with_prefixes(tokenize(_doc_text(p))) for p in self.passages]
        self.doc_sets=[set(d) for d in self.docs]; self.n=len(self.docs)
        self.avgdl=(sum(map(len,self.docs))/self.n) if self.n else 0.0
        df={}
        for ds in self.doc_sets:
            for t in ds: df[t]=df.get(t,0)+1
        self.idf={t:math.log(1+(self.n-c+0.5)/(c+0.5)) for t,c in df.items()}
        self.tf=[]
        for d in self.docs:
            counts={}
            for t in d: counts[t]=counts.get(t,0)+1
            self.tf.append(counts)
    def _score(self, q, i):
        if not self.avgdl: return 0.0
        dl=len(self.docs[i]); score=0.0
        for t in q:
            f=self.tf[i].get(t,0)
            if f:
                score += self.idf.get(t,0)*f*(K1+1)/(f+K1*(1-B+B*dl/self.avgdl))
        return score
    def search(self, query, kind=None, crop=None, k=5, ignore=None):
        info=[t for t in informative_tokens(query) if not ignore or t not in ignore]
        q=list(dict.fromkeys(with_prefixes(info)))
        if not q or not self.n: return []
        ideal=sum(self.idf.get(t,0)*(K1+1) for t in q) or 1.0
        hits=[]
        for i,p in enumerate(self.passages):
            if kind and p.get('kind')!=kind: continue
            if crop and p.get('crop')!=crop: continue
            score=self._score(q,i)
            if score<=0: continue
            matched=sum(1 for t in info if t in self.doc_sets[i] or (len(t)>=5 and '~'+t[:4] in self.doc_sets[i]))
            hits.append(Hit(p,score,min(1.0,score/ideal),matched/len(info) if info else 0.0))
        return sorted(hits,key=lambda h:h.score,reverse=True)[:k]
