from __future__ import annotations
import math, re
from collections import Counter

def tokenize(text: str) -> list[str]: return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text.lower())

class BM25:
    """Small dependency-free Okapi BM25 implementation for reproducible local runs."""
    def __init__(self, documents: list[dict], k1: float=1.5, b: float=.75, device: str="cuda:0"):
        self.device = device
        if device != "cpu":
            from gpu.policy import require_cuda
            require_cuda(device)
        self.documents=documents; self.k1=k1; self.b=b
        self.tokens=[tokenize(d["text"]) for d in documents]
        self.lengths=[len(t) for t in self.tokens]; self.avg=sum(self.lengths)/max(1,len(self.lengths))
        self.tf=[Counter(t) for t in self.tokens]; df=Counter()
        for c in self.tf: df.update(c.keys())
        self.idf={w:math.log(1+(len(documents)-n+.5)/(n+.5)) for w,n in df.items()}
        self.by_id = {d["chunk_id"]: d for d in documents}
        self.postings = {}
        for i, counts in enumerate(self.tf):
            for term, frequency in counts.items():
                self.postings.setdefault(term, []).append((i, frequency))
        self.tokens = None
        if device != "cpu":
            self.tf = None
    def search(self, query: str, k: int=5) -> list[dict]:
        if k < 1:
            raise ValueError("k must be positive")
        if self.device != "cpu":
            return self._cuda_search(query, k)
        q=set(tokenize(query)); scored=[]
        for i,doc in enumerate(self.documents):
            s=0.0
            for term in q:
                f=self.tf[i].get(term,0)
                if f: s += self.idf.get(term,0)*f*(self.k1+1)/(f+self.k1*(1-self.b+self.b*self.lengths[i]/max(1,self.avg)))
            scored.append({"chunk_id":doc["chunk_id"],"score":s})
        return sorted(scored,key=lambda x:(-x["score"],x["chunk_id"]))[:k]

    def _cuda_search(self, query: str, k: int) -> list[dict]:
        import torch
        from gpu.policy import require_cuda, stable_topk
        device = require_cuda(self.device)
        lengths = torch.tensor(self.lengths, device=device, dtype=torch.float64)
        scores = torch.zeros(len(self.documents), device=device, dtype=torch.float64)
        for term in sorted(set(tokenize(query))):
            posting = self.postings.get(term, [])
            for start in range(0, len(posting), 65536):
                block = posting[start:start + 65536]
                idx = torch.tensor([p[0] for p in block], device=device, dtype=torch.long)
                frequency = torch.tensor([p[1] for p in block], device=device, dtype=torch.float64)
                values = self.idf[term] * frequency * (self.k1 + 1) / (frequency + self.k1 * (
                    1 - self.b + self.b * lengths[idx] / max(1, self.avg)))
                scores.index_add_(0, idx, values)
        ids = [d["chunk_id"] for d in self.documents]
        return [{"chunk_id": ids[i], "score": scores[i].item()} for i in stable_topk(scores, ids, k)]
