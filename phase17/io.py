from pathlib import Path
import hashlib,json
from experiments.storage import atomic_json
BASE=Path('results/development/phase17')
OLD=Path('results/development/phase16')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,value):
    p=Path(p)
    if p.exists():
        if read(p)!=value:raise ValueError(f'Immutable artifact differs: {p}')
    else:atomic_json(p,value)
def rows():return read(OLD/'comparison-v1/result.json')
def union(spans):return set(i for a,b in spans for i in range(a,b))
def ratio(a,b):return {'numerator':a,'denominator':b,'value':a/b if b else None}
def counts(claims,reference,present):
    ref={j['claim_id']:j['verdict'] for j in reference};present=set(present)
    cm={k:0 for k in ['tp','fp','fn','tn','unknown_retained','unknown_removed']}
    for c in claims:
        v=ref.get(c['claim_id']);kept=c['claim_id'] in present
        key=('tn' if kept else 'fp') if v=='SUPPORTED' else (('fn' if kept else 'tp') if v in {'UNSUPPORTED','CONTRADICTED'} else ('unknown_retained' if kept else 'unknown_removed'))
        cm[key]+=1
    return cm
