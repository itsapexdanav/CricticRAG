import json
import time

import pytest

from distributed.queue import TaskQueue
from evaluation.human_annotations import agreement, export_template, import_annotations
from evaluation.run_summary import summarize_run
from pipeline.paired import branch
from pipeline.schemas import Draft, Evidence


def test_worker_recovery_and_duplicate_prevention(tmp_path, monkeypatch):
    queue=TaskQueue(tmp_path/'queue.sqlite')
    queue.register('w',{'cuda':True,'gpu_uuid':'fixture','models':{'critic':'digest'}})
    task_id=queue.submit({'kind':'fixture'},'critic','digest')
    assert queue.submit({'kind':'fixture'},'critic','digest')==task_id
    first=queue.lease('w',1)
    with pytest.raises(ValueError):
        queue.complete(task_id,'other',first['lease'],{'ok':True})
    queue.fail(task_id,'w',first['lease'],'fixture worker failed')
    second=queue.lease('w',1)
    assert first['lease']!=second['lease']
    with pytest.raises(ValueError):
        queue.complete(task_id,'w',first['lease'],{'ok':True})
    queue.complete(task_id,'w',second['lease'],{'ok':True})
    queue.complete(task_id,'w',second['lease'],{'ok':True})
    assert queue.health()['tasks']=={'completed':1}
    task2=queue.submit({'kind':'timeout'},'critic','digest',max_attempts=1)
    leased=queue.lease('w',1)
    queue.db.execute('UPDATE tasks SET expires=0 WHERE id=?',(task2,))
    queue.db.commit()
    assert queue.lease('w') is None
    assert queue.health()['tasks']['failed']==1


def test_controller_authentication(tmp_path):
    from fastapi.testclient import TestClient
    from distributed.controller import create_app
    client=TestClient(create_app(tmp_path/'controller.sqlite',token='fixture-token'))
    assert client.get('/health').status_code==401
    assert client.get('/health',headers={'Authorization':'Bearer fixture-token'}).status_code==200


def test_human_labels_are_actual_inputs():
    assert agreement({}, {})['cohens_kappa'] is None
    stats=agreement({'a':'SUPPORTED','b':'UNSUPPORTED','c':'SUPPORTED','d':'UNSUPPORTED'},
                    {'a':'SUPPORTED','b':'SUPPORTED','c':'SUPPORTED','d':'UNSUPPORTED'})
    assert stats['agreement']==0.75
    assert stats['cohens_kappa']==0.5
    records=[{'id':'r','question':'q','draft':{'evidence':[{'chunk_id':'e','text':'fact'}]},
              'claims':[{'claim_id':'c','text':'fact','original_text':'fact','start':0,'end':4,'critic':'must not export','decision':'removed'}]}]
    template=export_template(records)
    assert template[0]['verdict'] is None
    assert 'critic' not in json.dumps(template) and 'removed' not in json.dumps(template)
    with pytest.raises(ValueError):
        import_annotations(template,template)
    filled={**template[0],'annotator':'human-a','verdict':'SUPPORTED','evidence_ids':['e']}
    assert import_annotations([filled],template)[0]['verdict']=='SUPPORTED'
    with pytest.raises(ValueError):
        import_annotations([filled,filled],template)


def test_paired_branch_and_dataset_separation():
    draft=Draft(dataset='fixture',record_id='r',question='q',text='A. B.',evidence=(Evidence(chunk_id='e',text='A.'),),generator_config_hash='g',prompt_version='p')
    claims=[{'claim_id':'a','text':'A.','citations':[]},{'claim_id':'b','text':'B.','citations':[]}]
    labels=[{'claim_id':'a','verdict':'SUPPORTED'},{'claim_id':'b','verdict':'UNSUPPORTED'}]
    base=branch(draft,claims,claims,[],labels,'E1')
    critic=branch(draft,claims,claims,labels,labels,'E5',{'a':{'verdict':'SUPPORTED'},'b':{'verdict':'UNSUPPORTED'}})
    assert base['answer']==draft.text
    assert base['draft_hash']==critic['draft_hash']
    assert base['original_claim_ids']==critic['original_claim_ids']
    assert critic['metrics']['supported_retention']['value']==1
    assert critic['metrics']['fixed_denominator_residual_rate']['value']==0
    summary=summarize_run([{'id':'r','dataset':'fiqa','status':'completed','claims':[], 'conditions':{'E1':base,'E5':critic}},
                           {'id':'r2','dataset':'ragtruth','status':'error','claims':[], 'conditions':{}}])
    assert summary['datasets']['ragtruth']['failed_records']==1
    assert summary['datasets']['fiqa']['conditions']['E5']['original_claim_count']==2
