import pytest
from critic.audited_verification import CompactJudgment,verify_one,messages
from critic.evidence_selection import aggregate_nli,units
from critic.development_correction import policy,render
from evaluation.development_metrics import score,summarize,represented
from pipeline.schemas import Evidence

def test_removed_unknown_reference_preserves_evaluable_confusion():
    claims=[{'claim_id':str(i)} for i in range(42)]
    labels=[{'claim_id':str(i),'verdict':'UNSUPPORTED' if i<10 else 'SUPPORTED' if i<41 else 'INVALID'} for i in range(42)]
    result=score(claims,labels,[str(i) for i in range(32,41)])
    assert result['confusion_evaluable']=={'tp':10,'fp':22,'fn':0,'tn':9}
    assert result['removal_precision_evaluable']['value']==10/32
    assert result['removal_f1_evaluable']['value']==20/42
    assert result['removal_precision_complete']['value'] is None
    assert result['removal_precision_bounds']==[10/33,11/33]
    assert score(claims,labels,[])['final_unsupported_rate']['value'] is None

def test_summary_keeps_counts_of_incomplete_rows():
    claims=[{'claim_id':str(i)} for i in range(3)]
    labels=[{'claim_id':'0','verdict':'UNSUPPORTED'},{'claim_id':'1','verdict':'SUPPORTED'},{'claim_id':'2','verdict':'INVALID'}]
    base={'answer':'original','abstained':False,'metrics':score(claims,labels,['0','1','2'])}
    corrected={'answer':'abstain','abstained':True,'metrics':score(claims,labels,[])}
    rows=[{'id':'x','dataset':'fiqa','conditions':{'E1':base,'E5':corrected}}]
    result=summarize(rows)['datasets']['fiqa']['conditions']['E5']
    assert result['metrics']['removal_precision_evaluable']['micro']['value']==.5
    assert result['metrics']['removal_precision_complete']['micro']=={'numerator':1,'denominator':3,'value':None}

def test_nli_irrelevant_conflict_does_not_veto_relevant_support():
    rows=[{'unit_id':'a','max_entailment':.95,'max_contradiction':.01,'lexical_relevance':.8,'reranker_score':.9},
          {'unit_id':'b','max_entailment':.001,'max_contradiction':.999,'lexical_relevance':0,'reranker_score':.001}]
    assert aggregate_nli(rows)['verdict']=='SUPPORTED'
    rows[1].update(lexical_relevance=.8,reranker_score=.9)
    assert aggregate_nli(rows)['verdict']=='UNCERTAIN'
    assert aggregate_nli([])['verdict']=='UNCERTAIN'

def test_evidence_units_are_exact_and_cover_full_passage():
    text='A fact. '+('A long statement '*100)
    chunks=units([{'chunk_id':'e','text':text}])
    assert ''.join(c['text'] for c in chunks)==text
    assert all(text[c['start']:c['end']]==c['text'] for c in chunks)

def test_actual_render_retention_and_qualifying_is_not_truth_change():
    claims=[{'claim_id':'a','text':'Acme pays a dividend.','citations':['e']}]
    result=render(claims,{'a':('qualified','Unresolved evidence')})
    assert represented(claims,result['answer'],result['render_spans'])==['a']
    assert represented(claims,'Deleted',result['render_spans'])==[]
    metrics=score(claims,[{'claim_id':'a','verdict':'UNSUPPORTED'}],['a'],['a'])
    assert metrics['final_unsupported_rate']['value']==1

def test_compact_evaluator_retries_truncation_and_missing_conflict():
    import json
    class Client:
        calls=0
        def complete(self,*args,**kwargs):
            self.calls+=1
            if self.calls==1: raise ValueError('OUTPUT_TRUNCATED')
            if self.calls==2: return {'text':json.dumps({'verdict':'CONTRADICTED','evidence_spans':[],'rationale':'wrong'})}
            return {'text':json.dumps({'verdict':'CONTRADICTED','evidence_spans':['V0001'],'rationale':'2010 differs from 1998.'})}
    client=Client()
    evidence=(Evidence(chunk_id='e',text='Founded in 2010.'),)
    claim={'claim_id':'x','text':'Founded in 1998.','decision':'removed','nli':'SUPPORTED','condition':'E5'}
    result=verify_one(client,'When?',evidence,claim,independent=True)
    assert result['verdict']=='CONTRADICTED' and result['attempts']==3
    payload=json.loads(messages('When?',evidence,claim,True)[1]['content'])
    assert set(payload)=={'question','evidence','claim_id','claim'}
    with pytest.raises(ValueError): CompactJudgment(verdict='SUPPORTED',evidence_spans=['V0001'],rationale='x'*361)

def test_atomic_export_recovers_transient_windows_lock(tmp_path,monkeypatch):
    import experiments.storage as storage
    target=tmp_path/'result.json'
    target.write_text('{"old":true}')
    replace=storage.os.replace
    calls=[]
    def locked_once(source,destination):
        calls.append(1)
        if len(calls)==1:
            assert target.read_text()=='{"old":true}'
            raise PermissionError('simulated temporary destination lock')
        return replace(source,destination)
    monkeypatch.setattr(storage.os,'replace',locked_once)
    monkeypatch.setattr(storage.time,'sleep',lambda _:None)
    storage.atomic_json(target,{'new':True})
    assert len(calls)==2 and 'new' in target.read_text()

def test_extraction_conditional_and_ellipsis_guards():
    from generation.audited_extraction import semantic_guards
    with pytest.raises(ValueError,match='Conditional'):
        semantic_guards([{'original_text':'If profits rise, Acme may pay a dividend.','text':'Profits rise.'}])
    with pytest.raises(ValueError,match='predicate'):
        semantic_guards([{'original_text':'Some funds charge fees, but not all do.','text':'Not all funds do.'}])
    semantic_guards([{'original_text':'If profits rise, Acme may pay a dividend.','text':'If profits rise, Acme may pay a dividend.'}])

def test_complete_f1_accounts_for_retained_unknown_reference():
    from metrics.phase15 import score,summarize
    claims=[{'claim_id':c} for c in ['bad','good','unknown']]
    labels=[{'claim_id':c,'verdict':v} for c,v in [('bad','UNSUPPORTED'),('good','SUPPORTED'),('unknown','INVALID')]]
    metrics=score(claims,labels,['good','unknown'])
    assert metrics['removal_precision_complete']['value']==1
    assert metrics['removal_f1_evaluable']['value']==1
    assert metrics['removal_f1_complete']['value'] is None
    branch={'metrics':metrics,'abstained':False,'answer':'Some answer'}
    summary=summarize([{'id':'x','dataset':'fiqa','conditions':{'E1':branch}}])
    assert summary['datasets']['fiqa']['conditions']['E1']['metrics']['removal_f1_complete']['micro']['value'] is None
    labels[0]['verdict']='TYPO'
    with pytest.raises(ValueError,match='Unknown reference'):
        score(claims,labels,['good'])
