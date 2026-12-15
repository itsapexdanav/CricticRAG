from contextlib import contextmanager
import json

import yaml


def test_full_paired_orchestration_and_resume_without_regeneration(tmp_path,monkeypatch):
    """An offline contract test, explicitly uses fake models/data, never a research result."""
    import experiments.run_paired as module
    from pipeline.schemas import content_hash
    monkeypatch.chdir(tmp_path)
    docs=[{'_id':f'd{i}','title':'','text':'The company was founded in 2010.'} for i in range(12)]
    corpus=tmp_path/'corpus'
    corpus.mkdir()
    (corpus/'corpus.jsonl').write_text('\n'.join(json.dumps(d) for d in docs))
    records=[{'id':f'{dataset}_{i}','dataset':dataset,'question':'When founded?','relevance':{'d0':1},
              'original_response':'The company was founded in 2010.','generation_metadata':{'model':'fixture'},
              'evidence':[{'chunk_id':'d0','text':docs[0]['text']}],'annotations':[],'source_id':f's{i}'}
             for dataset in ['fiqa','ragtruth'] for i in range(5)]
    artifacts={role:{'tag':role,'digest':role,'repo':role,'details':{'family':role}} for role in ['generator','extractor','critic','evaluator','embedding','reranker','nli']}
    monkeypatch.setattr(module,'artifact',lambda role:artifacts[role])
    monkeypatch.setattr(module,'qualification_required',lambda *args:None)
    monkeypatch.setattr(module,'prepare_manifests',lambda:{'fixture_only':True})
    monkeypatch.setattr(module,'selected_records',lambda *_:records)
    monkeypatch.setattr(module,'discover',lambda:{'gpus':[{'uuid':'fixture'}]})
    monkeypatch.setattr(module.subprocess,'check_output',lambda *a,**k:'fixture-git')
    class Lifecycle:
        device='cuda:0'
        events=[]
        def __init__(self,*a): pass
        def api(self,*args): return {'version':'fixture'}
        @contextmanager
        def stage(self,*a): yield None
    monkeypatch.setattr(module,'ModelLifecycle',Lifecycle)
    class Search:
        retries=[]
        cache_metadata={'fixture_only':True}
        truncation_events=[]
        def __init__(self,*a,**k): pass
        def close(self): pass
        def rerank(self,q,items): return items
    monkeypatch.setattr(module,'BM25',Search)
    monkeypatch.setattr(module,'DenseSearch',Search)
    monkeypatch.setattr(module,'CrossEncoderReranker',Search)
    monkeypatch.setattr(module,'hybrid_search',lambda q,b,d,documents,**kw:[{**doc,'retrieval_score':1,'source_ranks':{}} for doc in documents])
    calls=[]
    class Client:
        warm_result={'fixture_only':True}
        def __init__(self,artifact,*a,**k): self.model=artifact['tag']; self.audit=None
        def complete(self,*a,**k):
            calls.append(self.model)
            return {'text':'The company was founded in 2010. [d0]'}
    monkeypatch.setattr(module,'StrictOllamaGenerator',Client)
    def atomic(draft,client):
        quote='The company was founded in 2010.'
        return [{'claim_id':draft.draft_id[:12]+'-C0001','answer_id':draft.draft_id,'text':quote,'original_text':quote,
                 'start':0,'end':len(quote),'source_sentence':draft.text,'citations':['d0'],'extraction_model':'fixture','extraction_prompt_version':'fixture'}],{}
    monkeypatch.setattr(module,'atomic_claims',atomic)
    def judged(client,question,evidence,claims,**kw):
        return {'judgments':[{'claim_id':c['claim_id'],'verdict':'SUPPORTED','supporting':[{'evidence_id':'d0','quote':docs[0]['text']}],'conflicting':[],'rationale':'fixture'} for c in claims]}
    monkeypatch.setattr(module,'verify_claims',judged)
    monkeypatch.setattr(module,'evaluate_claims',lambda client,draft,claims:judged(client,draft.question,draft.evidence,claims))
    monkeypatch.setattr(module,'score_answers',lambda *a,**k:{'fixture_only':True})
    class NLI(Search):
        def predict(self,*a,**k): return {'verdict':'SUPPORTED','fixture_only':True}
    monkeypatch.setattr(module,'NLIVerifier',NLI)
    config={'phase':'smoke','conditions':['E1','E5'],'fiqa_root':str(corpus),
            'retrieval':{'candidate_k':12,'evaluation_k':10,'context_k':5},'nli_threshold':0.8,
            'roles':{role:{'context':8192,'max_tokens':512} for role in ['generator','extractor','critic','evaluator']}}
    config_path=tmp_path/'config.yaml'
    config_path.write_text(yaml.safe_dump(config))
    result=module.run(config_path,tmp_path/'run')
    assert len(result)==10
    assert all(r['status']=='completed' for r in result)
    assert calls==['generator']*5
    for row in result:
        assert row['conditions']['E1']['draft_hash']==row['conditions']['E5']['draft_hash']
        assert row['conditions']['E1']['original_claim_ids']==row['conditions']['E5']['original_claim_ids']
    resumed=module.run(config_path,tmp_path/'run',resume=True)
    assert calls==['generator']*5
    assert [r['draft']['draft_id'] for r in resumed]==[r['draft']['draft_id'] for r in result]
    from experiments.storage import RunStore
    checkpoint=RunStore(tmp_path/'run',resume=True)
    checkpoint.event('fiqa_0','draft',{'raw_model_response':{'text':result[0]['draft']['text']}})
    checkpoint.db.execute("DELETE FROM stages WHERE record_id='fiqa_0' AND stage='draft'")
    checkpoint.db.commit()
    checkpoint.close()
    recovered=module.run(config_path,tmp_path/'run',resume=True)
    assert calls==['generator']*5  # Recover the recorded response rather than generate twice.
    assert recovered[0]['draft']['draft_id']==result[0]['draft']['draft_id']
    original_result=(tmp_path/'run'/'result.json').read_bytes()
    import pytest
    with pytest.raises(FileExistsError):
        module.run(config_path,tmp_path/'run')
    assert (tmp_path/'run'/'result.json').read_bytes()==original_result
    config['roles']['generator']['context']=4096
    config_path.write_text(yaml.safe_dump(config))
    with pytest.raises(ValueError):
        module.run(config_path,tmp_path/'run',resume=True)
    assert (tmp_path/'run'/'result.json').read_bytes()==original_result
