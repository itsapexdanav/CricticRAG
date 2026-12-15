"""Optional E6 evidence expansion, explicitly separate from primary shared evidence."""
from pipeline.schemas import Draft, Evidence, content_hash


def expand_evidence(draft: Draft, claims, uncertain_ids, retrieve, max_queries=2, documents_per_query=3):
    if draft.dataset != 'fiqa':
        raise ValueError('Targeted retrieval is a FiQA-only extension')
    if not 1 <= max_queries <= 3 or not 1 <= documents_per_query <= 10:
        raise ValueError('Targeted retrieval budget outside approved bounded interface')
    known = {c['claim_id']: c for c in claims}
    if set(uncertain_ids)-known.keys():
        raise ValueError('Unknown claim selected for additional retrieval')
    by_id = {e.chunk_id: e for e in draft.evidence}
    traces = []
    for cid in sorted(set(uncertain_ids))[:max_queries]:
        query = known[cid]['text']
        ranked = retrieve(query, documents_per_query)
        traces.append({'claim_id':cid,'query':query,'documents':ranked})
        for doc in ranked:
            evidence = Evidence(chunk_id=doc['chunk_id'],text=doc['text'],title=doc.get('title',''))
            if evidence.chunk_id in by_id and by_id[evidence.chunk_id].text != evidence.text:
                raise ValueError('Document ID content changed during expansion')
            by_id[evidence.chunk_id] = evidence
    return {'original_draft_id':draft.draft_id,'initial_evidence_hash':draft.evidence_hash,
            'expanded_evidence':[e.model_dump() for e in by_id.values()],
            'expanded_evidence_hash':content_hash([e.model_dump() for e in by_id.values()]),
            'additional_retrieval':traces,'budget':{'max_queries':max_queries,'documents_per_query':documents_per_query}}
