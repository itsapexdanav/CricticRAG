import json
from pathlib import Path
import pytest
from phase16.localization import patch_original,source_deletions
from phase16.evaluation import overlap_counts

def test_overlap_matching_never_double_counts_single_gold_span():
    result=overlap_counts([{'start':0,'end':10}],[(0,6),(4,10)],.1)
    assert (result['tp'],result['fp'],result['fn'])==(1,1,0)
    assert result['f1']['value']==pytest.approx(2/3)

def test_overlap_maximum_matching_handles_competing_candidates():
    result=overlap_counts([{'start':0,'end':10},{'start':10,'end':20}],[(5,15),(0,10)],.1)
    assert result['tp']==2

def test_source_patch_preserves_surviving_text_and_certificates():
    text='Alpha is safe. Beta is false. Gamma is safe.'
    output,removed,cert=patch_original(text,[{'start':15,'end':29},{'start':20,'end':25}])
    assert output==text[:15]+text[29:]
    assert removed==[[15,29]]
    assert all(output[c['output_start']:c['output_end']]==text[c['original_start']:c['original_end']] for c in cert)
    with pytest.raises(ValueError):patch_original(text,[{'start':0,'end':1000}])

def test_bad_shared_anchor_cannot_delete_supported_proposition():
    claims=[{'claim_id':'bad','start':0,'end':20},{'claim_id':'good','start':0,'end':20}]
    judgments={'bad':{'verdict':'CONTRADICTED'},'good':{'verdict':'SUPPORTED'}}
    assert source_deletions(claims,judgments,[{'start':2,'end':5}])==[]
    judgments['good']['verdict']='UNSUPPORTED'
    assert len(source_deletions(claims,judgments,[{'start':2,'end':5}]))==2
    judgments['good']['verdict']='UNCERTAIN'
    assert source_deletions(claims,judgments,[{'start':2,'end':5}])==[]

def test_source_patch_rejects_partially_overlapping_claim_anchors():
    claims=[{'claim_id':'a','start':0,'end':10},{'claim_id':'b','start':5,'end':15}]
    judgments={c['claim_id']:{'verdict':'CONTRADICTED'} for c in claims}
    assert source_deletions(claims,judgments,[{'start':6,'end':8}])==[]

def test_actual_frozen_dataset_boundary_and_source_group_disjointness():
    from phase16.data import records
    rows=records();manifest=json.loads(Path('results/development/phase16/dataset-v1/manifest.json').read_text(encoding='utf-8'))
    assert len(rows)==20 and len({r['source_id'] for r in rows})==20
    assert set(manifest['retained_original_ids'])<={r['id'] for r in rows}
    groups=[{r['source_id'] for r in manifest[name]} for name in ['development','pilot_reserved_metadata_only','final_reserved_metadata_only']]
    assert not any(groups[i]&groups[j] for i in range(3) for j in range(i+1,3))
    assert all(not {'annotations','labels','quality','verdict','decision'}&set(r) for r in rows)

def test_missing_historical_branch_has_explicit_coverage():
    from phase16.evaluation import summarize
    from metrics.phase15 import score
    claims=[{'claim_id':'a'}];labels=[{'claim_id':'a','verdict':'SUPPORTED'}]
    b={'metrics':score(claims,labels,['a']),'answer':'A','abstained':False}
    rows=[{'id':'1','dataset':'ragtruth','conditions':{'E1':b,'E5':b}},{'id':'2','dataset':'ragtruth','conditions':{'E1':b}}]
    result=summarize(rows)['datasets']['ragtruth']['conditions']
    assert result['E5']['branch_coverage']=={'available':1,'planned':2}
    assert result['E1']['branch_coverage']=={'available':2,'planned':2}

def test_public_loader_rejects_injected_gold_even_with_matching_hash(monkeypatch):
    from phase16.data import records
    from pipeline.schemas import content_hash
    original=Path.read_text
    rows=records();rows[0]['annotations']=[{'start':0,'end':1,'text':'x'}]
    manifest=json.loads(original(Path('results/development/phase16/dataset-v1/manifest.json'),encoding='utf-8'))
    manifest['public_hash']=content_hash(rows)
    def altered(path,*args,**kwargs):
        if path.as_posix().endswith('dataset-v1/inference-records.json'):return json.dumps(rows)
        if path.as_posix().endswith('dataset-v1/manifest.json'):return json.dumps(manifest)
        return original(path,*args,**kwargs)
    monkeypatch.setattr(Path,'read_text',altered)
    with pytest.raises(ValueError,match='forbidden'):records()

def test_structured_verifier_does_not_send_injected_truth_or_actions():
    from phase16.verification import verify
    from pipeline.schemas import Evidence
    class Client:
        messages=None
        def complete(self,messages,**kwargs):
            self.messages=messages
            return {'text':json.dumps({'entity_predicate_value':'Vela sells glass','quantity_unit_time':'not stated','negation_quantifier_condition_modality':'none',
                'whole_proposition_comparison':'The evidence says Vela sells glass.','evidence_spans':['V0001'],'verdict':'SUPPORTED'})}
    client=Client();claim={'claim_id':'x','text':'Vela sells glass.','human_labels':'SECRET GOLD','action':'removed','policy':'E9'}
    result=verify(client,'Assess.',(Evidence(chunk_id='e',text='Vela sells glass.'),),claim,'structured')
    assert result['verdict']=='SUPPORTED'
    request=json.loads(client.messages[1]['content'])
    assert set(request)=={'original_task','claim_id','claim','evidence'}
    assert 'SECRET GOLD' not in json.dumps(client.messages)

def test_blank_human_forms_cannot_be_imported_as_real_annotations(tmp_path):
    import subprocess,sys
    form='results/development/phase16/human-review-v1/reviewer-A-claims.jsonl'
    output=tmp_path/'must-not-exist'
    result=subprocess.run([sys.executable,'scripts/phase16_annotation_workflow.py','--reviewer-a',form,'--reviewer-b',form,'--output',str(output)],capture_output=True,text=True)
    assert result.returncode!=0 and 'annotator identity required' in result.stderr
    assert not output.exists()

def test_modal_guard_distinguishes_independent_causal_clause_from_unqualified_fact():
    from scripts.phase16_extraction_guard import guard_v2
    c={'claim_id':'x','original_text':'Hybrids may not breed true, so select vigorous plants.','text':'Select vigorous plants.'}
    assert guard_v2([c])[0]['claim_id']=='x'
    with pytest.raises(ValueError,match='modal'):
        guard_v2([{'claim_id':'y','original_text':'Vela may open a factory.','text':'Vela will open a factory.'}])
