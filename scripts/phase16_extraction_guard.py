"""Post-hoc guard scope diagnostic on saved outputs; no new model inference."""
import re

def guard_v2(claims):
    review=[]
    for c in claims:
        source=c['original_text'].casefold();text=c['text'].casefold()
        if re.match(r'^\s*if\b',source) and not re.search(r'\bif\b',text):raise ValueError('Conditional qualifier missing')
        if re.search(r'\b(?:do|does|did)\.?$',text):raise ValueError('Incomplete elliptical predicate')
        if re.search(r'\b(?:may|might|could)\b',source) and not re.search(r'\b(?:may|might|could|possible|possibly|can)\b',text):
            if re.search(r'\b(?:and|but|so|which|while|whereas)\b|;',source):
                review.append({'claim_id':c['claim_id'],'reason':'Modal scope across source clauses is ambiguous to lexical guard; human fidelity review required'})
            else:raise ValueError('Single-clause modal qualifier missing')
    return review

if __name__=='__main__':
    from pathlib import Path
    import json,sqlite3,sys
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from phase16.data import records,draft
    from generation.claim_extractor import atomic_claims
    from experiments.storage import atomic_json
    base=Path('results/development/phase16');variants=json.loads((base/'extraction-v1/variants.json').read_text(encoding='utf-8'));rows={r['id']:r for r in records()}
    db=sqlite3.connect(f'file:{(base/"extraction-v1/state.sqlite").resolve().as_posix()}?mode=ro',uri=True);output=[]
    for rid,values in variants.items():
        for name,result in values.items():
            if result['status']!='INVALID':continue
            raw=db.execute('SELECT payload FROM events WHERE record_id=? AND stage=? ORDER BY id',(rid,name)).fetchall()
            candidate=next((json.loads(v[0])['raw_model_response'] for v in raw if 'raw_model_response' in json.loads(v[0])),None)
            if candidate is None:continue
            class Replay:
                model='saved-'+name+'-no-inference'
                def complete(self,*args,**kwargs):return candidate
            try:
                claims,meta=atomic_claims(draft(rows[rid]),Replay());review=guard_v2(claims)
                item={'id':rid,'variant':name,'status':'REVIEW_REQUIRED' if review else 'STRUCTURAL_GUARDS_PASS','claims':claims,'review':review,'metadata':meta}
            except Exception as e:item={'id':rid,'variant':name,'status':'rejected','error':str(e)}
            output.append(item)
    db.close();atomic_json(base/'extraction-guard-v2-replay.json',{'new_model_calls':0,'common_population_changed':False,'interpretation':'Versioned guard-scope correction on saved raw outputs; ambiguous scope routed to review, not declared semantically faithful','cases':output})
    print([(v['id'],v['variant'],v['status']) for v in output])
