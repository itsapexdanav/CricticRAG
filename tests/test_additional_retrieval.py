import pytest
from pipeline.additional_retrieval import expand_evidence
from pipeline.schemas import Draft,Evidence


def test_extension_separates_initial_and_expanded_evidence():
    original=Draft(dataset='fiqa',record_id='r',question='q',text='Fact.',evidence=(Evidence(chunk_id='a',text='Initial.'),),generator_config_hash='g',prompt_version='p')
    before=original.model_dump_json()
    queries=[]
    def retrieve(query,k):
        queries.append(query)
        return [{'chunk_id':'b','text':'Extra.'}]
    result=expand_evidence(original,[{'claim_id':'c','text':'Fact.'}],['c'],retrieve,max_queries=1)
    assert original.model_dump_json()==before
    assert result['initial_evidence_hash']==original.evidence_hash
    assert result['expanded_evidence_hash']!=original.evidence_hash
    assert queries==['Fact.']
    assert len(result['expanded_evidence'])==2
    with pytest.raises(ValueError):
        expand_evidence(original.model_copy(update={'dataset':'ragtruth'}),[],[],retrieve)


def test_ragtruth_actual_annotation_alignment():
    # Development tests must not scan reserved benchmark annotations.
    import json
    from pathlib import Path
    source=Path('results/smoke/paired/smoke-20261206-v2r2/result.json')
    if not source.exists():
        pytest.skip('Saved authorized smoke records are unavailable')
    rows=[r['dataset_record'] for r in json.loads(source.read_text(encoding='utf-8')) if r['dataset']=='ragtruth']
    assert len(rows)==5
    assert len({r['id'] for r in rows})==len(rows)
    assert all(r['original_response'][label['start']:label['end']]==label['text'] for r in rows for label in r['annotations'])
