import importlib.util
import json

import pytest

from critic.verification import verify_claims
from generation.claim_extractor import atomic_claims
from pipeline.schemas import Draft,Evidence
from pipeline.spans import source_spans


def test_checkpoint_survives_extended_transient_destination_lock(tmp_path,monkeypatch):
    import experiments.storage as storage
    target=tmp_path/'progress.json';target.write_text('{"previous":true}',encoding='utf-8')
    replace=storage.os.replace;calls=[]
    def temporarily_locked(source,destination):
        calls.append(1)
        if len(calls)<=8:raise PermissionError('Authored transient lock fixture')
        return replace(source,destination)
    monkeypatch.setattr(storage.os,'replace',temporarily_locked)
    monkeypatch.setattr(storage.time,'sleep',lambda seconds:None)
    storage.atomic_json(target,{'completed':True})
    assert json.loads(target.read_text())=={'completed':True}
    assert len(calls)==9 and not list(tmp_path.glob('*.tmp'))


def test_persistent_checkpoint_lock_preserves_previous_valid_export(tmp_path,monkeypatch):
    import experiments.storage as storage
    target=tmp_path/'progress.json';previous=b'{"previous":true}'
    target.write_bytes(previous)
    def denied(*args):raise PermissionError('Authored persistent lock fixture')
    monkeypatch.setattr(storage.os,'replace',denied)
    monkeypatch.setattr(storage.time,'sleep',lambda seconds:None)
    with pytest.raises(PermissionError):storage.atomic_json(target,{'completed':True})
    assert target.read_bytes()==previous and not list(tmp_path.glob('*.tmp'))


def test_missing_evidence_is_uncertain_without_model_inference():
    class Never:
        def complete(self,*args,**kwargs):
            raise AssertionError('No inference is needed for an absent context')
    result=verify_claims(Never(),'q',(),[{'claim_id':'c','text':'A fact.'}])
    assert result['judgments'][0]['verdict']=='UNCERTAIN'
    assert result['attempts']==0


def test_invalid_span_reference_is_technical_not_unsupported():
    class Broken:
        def __init__(self): self.calls=0
        def complete(self,*args,**kwargs):
            self.calls+=1
            return {'text':json.dumps({'rationale':'fixture','evidence_spans':['invented'],'verdict':'SUPPORTED'})}
    client=Broken()
    result=verify_claims(client,'q',(Evidence(chunk_id='e',text='A fact.'),),[{'claim_id':'c','text':'A fact.'}])
    assert result['judgments'][0]['verdict']=='INVALID'
    assert client.calls==2 and result['attempts']==2


def test_empty_draft_cannot_be_counted_as_mitigation():
    draft=Draft(dataset='fixture',record_id='r',question='q',text='',evidence=(),generator_config_hash='g',prompt_version='p')
    with pytest.raises(ValueError,match='EMPTY_DRAFT'):
        atomic_claims(draft,object())


def test_source_anchors_preserve_unicode_decimal_and_offsets():
    text='The price is €5.5, not €6. [e1]\nThe café opened in 2020.'
    anchors=source_spans(text)
    assert len(anchors)==2
    assert all(text[row['start']:row['end']]==row['text'] for row in anchors)
    assert '€5.5' in anchors[0]['text']
    assert '[e1]' in anchors[0]['text']


def test_root_model_diagnostic_is_safe_to_import(monkeypatch):
    import experiments.model_comparison as module
    monkeypatch.setattr(module,'qualify',lambda *args,**kwargs:(_ for _ in ()).throw(AssertionError('Unexpected inference')))
    spec=importlib.util.spec_from_file_location('legacy_model_diagnostic','test_verifier_model.py')
    diagnostic=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(diagnostic)
