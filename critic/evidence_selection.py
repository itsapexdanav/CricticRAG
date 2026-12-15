"""Claim-specific views of immutable initial evidence, with exact source offsets."""
from __future__ import annotations
import re
from pipeline.spans import source_spans

def units(evidence, max_chars=700):
    output=[]
    for passage in evidence:
        for span in source_spans(passage['text']):
            # Exact bounded windows, preferably on whitespace; no evidence lost in the pool.
            start=span['start']
            while start<span['end']:
                end=min(start+max_chars,span['end'])
                if end<span['end']:
                    boundary=passage['text'].rfind(' ',start+max_chars//2,end)
                    if boundary>start: end=boundary
                output.append({'chunk_id':f"U{len(output)+1:05d}",'parent_id':passage['chunk_id'],
                    'start':start,'end':end,'text':passage['text'][start:end],'retrieval_score':0.0})
                start=end
    return output

def lexical_relevance(claim,text):
    stop={'the','a','an','is','are','was','were','in','of','to','and','or','it','for','on','with','by','be','has','have','as','that','this','not','does','do'}
    tokens=lambda s:{w.lower() for w in re.findall(r"[A-Za-z]+|\d+(?:\.\d+)?",s) if w.lower() not in stop}
    a,b=tokens(claim),tokens(text)
    return len(a&b)/len(a) if a else 0.0

def select(claim,pool,reranker,k=6):
    ranked=reranker.rerank(claim['text'],pool)
    chosen=ranked[:k]
    # Citations add evidence only; they do not establish support or suppress competitors.
    cited=set(claim.get('citations',[]))
    for item in ranked:
        if item['parent_id'] in cited and item not in chosen:
            chosen.append(item)
            if len(chosen)>=k+2: break
    return {'units':chosen,'pool_count':len(pool),'selection':'pinned CUDA BGE reranker top6 + at most2 cited units',
            'all_ranks':[{'unit_id':u['chunk_id'],'score':u['reranker_score'],'parent_id':u['parent_id']} for u in ranked],
            'original_evidence_unchanged':True}

def selected_evidence(selection):
    from pipeline.schemas import Evidence
    return tuple(Evidence(chunk_id=u['chunk_id'],text=u['text']) for u in selection['units'])

def aggregate_nli(scored,threshold=.8,method='relevant_any',joint=None):
    """Neutrality never becomes contradiction; discordant positive evidence stays uncertain."""
    eligible=[s for s in scored if s['lexical_relevance']>0 and s['reranker_score']>=.05]
    if method=='citation_guided':
        eligible=[s for s in eligible if s.get('cited')]
    if method=='joint':
        eligible=[joint] if joint else []
    if not eligible:
        return {'verdict':'UNCERTAIN','reason':'No relevant evidence admitted','support_units':[],'conflict_units':[]}
    if method=='weighted':
        weight=sum(s['reranker_score'] for s in eligible)
        ent=sum(s['max_entailment']*s['reranker_score'] for s in eligible)/weight
        con=sum(s['max_contradiction']*s['reranker_score'] for s in eligible)/weight
    else:
        ent=max(s['max_entailment'] for s in eligible)
        con=max(s['max_contradiction'] for s in eligible)
    supported=[s['unit_id'] for s in eligible if s['max_entailment']>=threshold]
    conflicts=[s['unit_id'] for s in eligible if s['max_contradiction']>=threshold]
    verdict='UNCERTAIN' if ent>=threshold and con>=threshold else 'SUPPORTED' if ent>=threshold else 'CONTRADICTED' if con>=threshold else 'UNSUPPORTED' if ent<1-threshold and con<1-threshold else 'UNCERTAIN'
    return {'verdict':verdict,'max_entailment':ent,'max_contradiction':con,'threshold':threshold,
            'support_units':supported,'conflict_units':conflicts,'method':method,
            'limitation':'Uncalibrated auxiliary probabilities; conflict still requires semantic verification.'}
