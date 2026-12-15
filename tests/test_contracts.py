import json

import pytest

from critic.correction import selective_correction, filter_claims
from critic.verification import verification_messages
from evaluation.paired_metrics import paired_claim_metrics, retrieval_metrics, span_metrics, classification, bootstrap_paired
from experiments.storage import RunStore
from experiments.sampling import grouped_sample
from generation.claim_extractor import atomic_claims
from generation.generator import structured_call
from gpu.policy import GPUExecutionError, require_cuda, adaptive_batches
from pipeline.schemas import Draft, Evidence, Claim, Judgment, content_hash


@pytest.fixture
def draft():
    return Draft(dataset='fixture', record_id='r1', question='Facts?', text='It was founded in 2010. [e1]',
                 evidence=(Evidence(chunk_id='e1', text='It was founded in 2010.'),),
                 generator_config_hash='fixture', prompt_version='test')


def test_draft_integrity_and_freezing(draft):
    assert Draft.model_validate_json(draft.model_dump_json()) == draft
    with pytest.raises(ValueError):
        Draft.model_validate({**draft.model_dump(), 'text': 'Changed'})
    with pytest.raises(ValueError):
        draft.text = 'Changed'
    assert draft.draft_id != Draft.model_validate({**draft.model_dump(exclude={'draft_id','text_hash','evidence_hash'}), 'record_id':'r2'}).draft_id


def test_offsets(draft):
    claim = Claim(claim_id='c1', answer_id=draft.draft_id, original_text='It was founded in 2010.', text='It was founded in 2010.',
                  start=0,end=23,source_sentence=draft.text,extraction_model='fixture',extraction_prompt_version='fixture')
    # Python offsets count original characters and include exact punctuation.
    claim = claim.model_copy(update={'end':len(claim.original_text)})
    claim.validate_source(draft)
    with pytest.raises(ValueError):
        claim.model_copy(update={'start':1}).validate_source(draft)


def test_judgment_requires_real_evidence(draft):
    for row in [dict(claim_id='c1', verdict='SUPPORTED', rationale='none'),
                dict(claim_id='c1', verdict='CONTRADICTED', rationale='none'),
                dict(claim_id='c1', verdict='SUPPORTED', rationale='fake',supporting=[{'evidence_id':'e1','quote':'Invented'}])]:
        with pytest.raises(ValueError):
            Judgment.model_validate(row).validate_evidence(draft.evidence)


def claim(cid, text='A supported fact.'):
    return {'claim_id':cid,'text':text,'citations':[]}


@pytest.mark.parametrize('verdict,assist,action',[
    ('SUPPORTED','SUPPORTED','retained'),('SUPPORTED','CONTRADICTED','withheld'),
    ('UNSUPPORTED','UNSUPPORTED','removed'),('UNSUPPORTED','SUPPORTED','withheld'),
    ('CONTRADICTED','CONTRADICTED','removed'),('UNCERTAIN','UNCERTAIN','withheld'),('INVALID','UNSUPPORTED','withheld')])
def test_correction_states(verdict,assist,action):
    result=selective_correction([claim('c1')],[{'claim_id':'c1','verdict':verdict,'conflicting':[{'quote':'conflict'}] if verdict=='CONTRADICTED' else []}],{'c1':{'verdict':assist}})
    assert result['ledger'][0]['action']==action
    assert result['answer'].strip()
    assert result['abstained']==(action!='retained')
    assert result['technical_failures']==int(verdict=='INVALID')


def test_preservation_and_abstention():
    result=selective_correction([claim('a','Keep this.'),claim('b','Remove this.')],
        [{'claim_id':'a','verdict':'SUPPORTED'},{'claim_id':'b','verdict':'UNSUPPORTED'}])
    assert result['answer']=='Keep this.'
    assert result['retained_claim_ids']==['a']
    assert result['removed_claim_ids']==['b']
    assert filter_claims([claim('a')],[{'claim_id':'a','verdict':'UNSUPPORTED'}])['abstained']
    with pytest.raises(ValueError):
        selective_correction([claim('a')],[])


def test_paired_denominators():
    claims=[claim(x) for x in ['a','b','c','d']]
    labels=[{'claim_id':cid,'verdict':v} for cid,v in zip(['a','b','c','d'],['SUPPORTED','SUPPORTED','UNSUPPORTED','CONTRADICTED'])]
    metric=paired_claim_metrics(claims,labels,['a','c'])
    assert metric['supported_retention']=={'numerator':1,'denominator':2,'value':0.5}
    assert metric['final_unsupported_rate']['value']==0.5
    assert metric['fixed_denominator_residual_rate']['value']==0.25
    assert metric['removal_precision']['value']==0.5
    assert metric['removal_recall']['value']==0.5
    assert metric['removal_f1']['value']==0.5
    assert paired_claim_metrics([],[],[])['draft_unsupported_rate']['value'] is None


def test_missing_reference_is_not_zero():
    metric=paired_claim_metrics([claim('a'),claim('b')],[{'claim_id':'a','verdict':'SUPPORTED'},{'claim_id':'b','verdict':'INVALID'}],[])
    assert metric['evaluation_coverage']['value']==0.5
    assert metric['removal_precision']['value'] is None
    assert metric['unjudged_removed']==1


def test_retrieval_and_spans():
    metric=retrieval_metrics(['b','a','c'],{'a':1,'d':1},ks=[3,10])
    assert metric['3']['recall']['value']==0.5
    assert metric['3']['precision']['value']==pytest.approx(1/3)
    assert metric['10']['eligible'] is False
    assert metric['mrr']['value']==0.5
    spans=span_metrics('abcdefghij',[{'start':2,'end':6}],[(4,8),(5,9)])
    assert spans['character_precision']['value']==0.4  # 2/5 distinct predicted chars
    assert spans['character_recall']['value']==0.5
    with pytest.raises(ValueError):
        span_metrics('abc',[],[(0,4)])


def test_blinded_envelope(draft):
    rows=[{**claim('x'), 'critic_verdict':'SUPPORTED','action':'removed','condition':'E5','rationale':'secret'}]
    payload=json.loads(verification_messages(draft.question,draft.evidence,rows,independent=True)[1]['content'])
    assert payload['claim']=='A supported fact.' and payload['claim_id']=='x'
    assert not any(word in json.dumps(payload) for word in ['secret','removed','E5','critic_verdict'])


def test_storage_resume_and_immutability(tmp_path):
    store=RunStore(tmp_path/'run',{'id':'fixture'})
    store.put('r','draft',{'text':'original'})
    store.put('r','draft',{'text':'original'})
    with pytest.raises(ValueError):
        store.put('r','draft',{'text':'changed'})
    store.event('r','critic',{'error':'timeout'})
    store.close()
    with pytest.raises(FileExistsError):
        RunStore(tmp_path/'run',{'id':'fixture'})
    resumed=RunStore(tmp_path/'run',{'id':'fixture'},resume=True)
    assert resumed.get('r','draft')=={'text':'original'}
    assert resumed.errors()[0]['error']=='timeout'
    assert resumed.db.execute('SELECT COUNT(*) FROM stages').fetchone()[0]==1
    resumed.close()
    with pytest.raises(ValueError):
        RunStore(tmp_path/'run',{'id':'wrong'},resume=True)


def test_structured_recovery_and_extraction(draft):
    class Client:
        model='fixture'
        def __init__(self): self.calls=0
        def complete(self,*args,**kwargs):
            self.calls+=1
            if self.calls==1: return {'text':'invalid json'}
            return {'text':json.dumps({'claims':[{'text':'It was founded in 2010.','source_ids':['S0001']}]})}
    client=Client()
    claims,meta=atomic_claims(draft,client)
    assert client.calls==2 and meta['attempts']==2
    assert claims[0]['start']==0 and claims[0]['end']==len(draft.text)
    assert claims[0]['answer_id']==draft.draft_id
    assert claims[0]['citations']==['e1']


def test_gpu_rejects_cpu_and_bounded_oom():
    import torch
    with pytest.raises(GPUExecutionError):
        require_cuda('cpu')
    retries=[]
    def operation(items):
        if len(items)>1: raise torch.OutOfMemoryError('fixture')
        return items
    assert adaptive_batches([1,2,3],operation,4,retries.append)==[1,2,3]
    assert [r['batch_size'] for r in retries]==[2,1]
    with pytest.raises(GPUExecutionError):
        adaptive_batches([1],lambda _:(_ for _ in ()).throw(torch.OutOfMemoryError('fixture')),1)


def test_group_sampling_and_bootstrap():
    rows=[{'id':str(i),'source_id':str(i//2),'task_type':'QA'} for i in range(20)]
    first=grouped_sample(rows,4,17)
    assert first==grouped_sample(rows,4,17)
    second=grouped_sample(rows,4,18,{r['source_id'] for r in first})
    assert not {r['source_id'] for r in first}&{r['source_id'] for r in second}
    metric=bootstrap_paired({'a':[1],'b':[1]},repetitions=100)
    assert metric['ci95']==[1,1]
