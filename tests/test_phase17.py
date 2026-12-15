"""Phase 1.7 regression tests use toy labels only inside tests, never human artifacts."""
from copy import deepcopy
import json
import pytest
from phase17.mechanisms import align_claim,evidence_order,selective,protected_source,structured_field_check
from phase17.human import validate,agreement_report,adjudicate
from phase17.evaluation import complete_reference,human_policy_metrics
from phase17.io import BASE,OLD,read,sha,rows,counts
from pipeline.schemas import Evidence
from experiments.storage import RunStore
from metrics.phase15 import score

def claim(text='The cafe offers outdoor seating.',start=0,end=31):return {'claim_id':'C1','text':text,'start':start,'end':end,'original_text':text}
def template():return {'T':{'item_id':'T','task_type':'QA','complete_evidence':[{'chunk_id':'E','text':'The hall is open.'}],'normalized_proposition':'The hall is open.', 'annotator':'','verdict':'','extraction_fidelity':'','justification':'','evidence_quotes':[],'fidelity_reason':''}}
def supplied(person='Reviewer1',label='SUPPORTED'):
    return {**template()['T'],'annotator':person,'verdict':label,'extraction_fidelity':'FAITHFUL','justification':'The source states it.','evidence_quotes':[{'evidence_id':'E','quote':'The hall is open.'}]}

def test_failure_ledger_full_population_and_exact_anchors():
    ledger=read(BASE/'audit-v2/failure-ledger.json');source={r['id']:r for r in rows()}
    assert len(ledger)==186 and len({v['claim_id'] for v in ledger})==186
    for v in ledger:
        a=v['source_anchor'];assert source[v['record_id']]['original_response'][a['start']:a['end']]==a['quote']
        assert v['human_review_required'] and all(name in v['judgments'] for name in ['E4','E8','E9'])

def test_blinded_forms_hide_judgments_and_gold():
    forms=read(BASE/'human-v1/reviewer-A.json');assert len(forms)==186
    forbidden={'verdict_reference','judgments','automated_reference','annotations','policy','model','claim_id','record_id','priority'}
    for f in forms:
        assert not forbidden&f.keys();assert not f['verdict'] and not f['extraction_fidelity'] and not f['annotator']
    assert read(BASE/'human-v1/reviewer-B.json')==forms

def test_blank_annotations_rejected():
    with pytest.raises(ValueError,match='identity'):validate(list(template().values()),template())

def test_modified_review_source_rejected():
    v=supplied();v['normalized_proposition']='The hall is closed.'
    with pytest.raises(ValueError,match='modified'):validate([v],template())

def test_human_quote_must_be_nonempty_and_exact():
    v=supplied();v['evidence_quotes'][0]['quote']=''
    with pytest.raises(ValueError,match='quote'):validate([v],template())

def test_extraction_fidelity_is_separate_and_required():
    v=supplied();v['extraction_fidelity']=''
    with pytest.raises(ValueError,match='fidelity'):validate([v],template())

def test_duplicate_human_items_rejected():
    with pytest.raises(ValueError,match='duplicate'):validate([supplied(),supplied()],template())

def test_genuine_independent_identities_required():
    a=validate([supplied()],template())
    with pytest.raises(ValueError,match='Independent'):agreement_report(a,a,template())

def test_agreement_and_degenerate_kappa():
    a=validate([supplied()],template());b=validate([supplied('Reviewer2')],template())
    r=agreement_report(a,b,template());assert r['factual']['agreement']==1 and r['factual']['cohens_kappa'] is None
    assert r['per_label']['SUPPORTED']['agreed_count']==1

def test_blank_adjudication_rejected():
    with pytest.raises(ValueError):adjudicate([{'item_id':'T','adjudicator':''}],template())

@pytest.mark.parametrize('value,expected',[(None,'UNSUPPORTED'),(False,'SUPPORTED'),(True,'CONTRADICTED')])
def test_boolean_null_is_not_negative(value,expected):
    e=[{'chunk_id':'E','text':json.dumps({'name':'Cafe','attributes':{'RestaurantsReservations':value}})}]
    assert structured_field_check({'text':'Cafe does not take reservations.'},e)['verdict']==expected

def test_entity_bound_structured_grammar():
    e=[{'chunk_id':'E','text':json.dumps({'name':'Cafe','attributes':{'RestaurantsReservations':True}})}]
    assert structured_field_check({'text':'Other Cafe does not take reservations.'},e)['status']=='NOT_APPLICABLE'

def test_evidence_conflict_requires_traceable_quote():
    cs=[claim()];js=[{'claim_id':'C1','verdict':'CONTRADICTED','conflicting':[{'evidence_id':'E','quote':'does not'}]}]
    e=[{'chunk_id':'E','text':'The cafe is open.'}]
    assert selective(cs,js,e)[0]['action']=='REVIEW_REQUIRED'

def test_uncertain_unsupported_invalid_retained_for_review():
    for verdict in ['UNCERTAIN','UNSUPPORTED','INVALID']:
        assert selective([claim()],[{'claim_id':'C1','verdict':verdict}],[])[0]['action']=='REVIEW_REQUIRED'

def test_evaluation_label_injection_cannot_change_decisions():
    cs=[claim()];js=[{'claim_id':'C1','verdict':'UNCERTAIN'}]
    assert selective(cs,js,[])==selective([{**cs[0],'reference':'CONTRADICTED','gold_span':[0,10]}],js,[])

def test_shared_anchor_protection_and_partial_overlap():
    cs=[claim('ABCD',0,4),{**claim('CDEF',2,6),'claim_id':'C2'}]
    decisions=[{'claim_id':'C1','action':'REMOVE'},{'claim_id':'C2','action':'RETAIN'}]
    answer,removed,cert=protected_source('ABCDEF',cs,decisions)
    assert answer=='ABCDEF' and removed==[]
    decisions[1]['action']='REMOVE'
    assert protected_source('ABCDEF',cs,decisions)[1]==[]

def test_exact_token_alignment_does_not_expand_or_use_subsets():
    text='First fact. The cafe offers outdoor seating, but no parking.'
    c=claim('The cafe offers outdoor seating.',0,len(text));a=align_claim(text,c)
    assert text[a['start']:a['end']]=='The cafe offers outdoor seating'
    c['text']='The cafe offers parking.'
    assert align_claim(text,c)['method']=='unchanged_anchor'

def test_ambiguous_repeated_alignment_falls_back():
    text='A bell rang. A bell rang.';a=align_claim(text,claim('A bell rang.',0,len(text)))
    assert a['method']=='unchanged_anchor'

def test_ordered_evidence_preserves_every_character():
    evidence=(Evidence(chunk_id='E',text='Unrelated statement.\nThe lock is blue.\nTrailing text'),)
    ranked,units=evidence_order(evidence,{'text':'The lock is blue.'})
    assert ranked[0].text.strip()=='The lock is blue.'
    assert ''.join(u['text'] for u in sorted(units,key=lambda x:x['start']))==evidence[0].text

def test_missing_human_reference_propagates_unknown():
    cs=[claim(),{**claim(),'claim_id':'C2'}];labels=complete_reference(cs,[{'claim_id':'C1','verdict':'SUPPORTED'}])
    s=score(cs,labels,['C1','C2']);assert s['unknown_original']==1 and s['removal_f1_complete']['value'] is None
    assert counts(cs,labels,['C1','C2'])['unknown_retained']==1

def test_source_checkpoint_rejects_incompatible_resume(tmp_path):
    store=RunStore(tmp_path/'run',{'immutable':'A'});store.put('r','s',{'result':1});store.close()
    with pytest.raises(ValueError):RunStore(tmp_path/'run',{'immutable':'B'},resume=True)

def test_preserve_all_prior_artifact_hashes():
    s=read(BASE/'start/starting-state.json')
    assert len(s['prior187_sha256'])==187 and len(s['phase16_artifact_sha256'])==138
    assert all(sha(p)==h for group in ['prior187_sha256','phase16_artifact_sha256'] for p,h in s[group].items())

def test_reference_flip_changes_counts_on_actual_presence():
    cs=[claim()];s=counts(cs,[{'claim_id':'C1','verdict':'SUPPORTED'}],[])
    b=counts(cs,[{'claim_id':'C1','verdict':'UNSUPPORTED'}],[])
    assert s['fp']==1 and b['tp']==1 and s['tn']==b['fn']==0

def test_partial_human_import_cannot_erase_unreviewed_claims():
    cs=[claim(),{**claim(),'claim_id':'C2'}]
    records=[{'id':'test-only','claims':cs,'conditions':{'E':{'actual_present_ids':['C1','C2']}}}]
    result=human_policy_metrics(records,{'C1':{'verdict':'SUPPORTED','extraction_fidelity':'FAITHFUL'}})['test-only']
    assert result['all_original_claims']['E']['unknown_original']==1
    assert result['all_original_claims']['E']['removal_f1_complete']['value'] is None
    assert result['faithful_reviewed_subset']['E']['original_claim_count']==1

def test_toy_annotation_workflow_updates_only_temporary_status(tmp_path,monkeypatch):
    """Exercise imports on an authored toy source, never the research population."""
    import runpy,sys
    from pathlib import Path
    import phase17.io as io
    toy={'id':'unit-test-only','task_type':'QA','question':'Is the hall open?','original_response':'The hall is open.',
      'evidence':[{'chunk_id':'E','text':'The hall is open.'}],
      'claims':[{'claim_id':'TOY','text':'The hall is open.','original_text':'The hall is open.','start':0,'end':17}]}
    monkeypatch.setattr(io,'BASE',tmp_path);monkeypatch.setattr(io,'rows',lambda:[deepcopy(toy)])
    io.save(tmp_path/'audit-v2/failure-ledger.json',[{'record_id':toy['id'],'claim_id':'TOY','priority_reasons':[],
      'automated_reference':{'verdict':'SUPPORTED'},'judgments':{}}])
    script=str(Path('scripts/phase17_human.py').resolve())
    monkeypatch.setattr(sys,'argv',[script]);runpy.run_path(script,run_name='__main__')
    source=io.read(tmp_path/'human-v1/reviewer-A.json')[0]
    for person,label in [('A','SUPPORTED'),('B','UNCERTAIN')]:
        value={**source,'annotator':'UNIT_TEST_'+person,'verdict':label,'extraction_fidelity':'FAITHFUL',
          'justification':'Authored unit test only.','evidence_quotes':[{'evidence_id':'E','quote':'The hall is open.'}]}
        io.save(tmp_path/(person+'.json'),[value])
    monkeypatch.setattr(sys,'argv',[script,'--reviewer-a',str(tmp_path/'A.json'),'--reviewer-b',str(tmp_path/'B.json'),'--output',str(tmp_path/'analysis')])
    runpy.run_path(script,run_name='__main__')
    status=io.read(tmp_path/'human-import-status.json')['claims']
    assert status['genuine_reviewer_annotations']==2 and status['paired_items']==1
    assert not io.read(tmp_path/'analysis/adjudication-pending.json')[0]['verdict']
    assert not (BASE/'human-import-status.json').exists()
