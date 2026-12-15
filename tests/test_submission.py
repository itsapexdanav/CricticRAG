"""Submission adapter/runtime boundaries; authored unit fixtures only."""
from copy import deepcopy
import pytest
from finalization.data import load_public,ROOT,read
from finalization.runner import fallback,make_draft,code_inventory
from pipeline.schemas import content_hash
from finalization.aggregate import binary_metrics,grouped_ci

def test_frozen_ragtruth_populations_and_source_separation():
    values=load_public('ragtruth');p=read(ROOT/'protocol.json')
    assert len(values)==115
    groups=[{r['source_id'] for r in p['sampling']['ragtruth_development_reused']},*[{r['source_id'] for r in values if r['population']==pop} for pop in ['pilot','final']]]
    assert not any(groups[i]&groups[j] for i in range(3) for j in range(i+1,3))
    assert sum(r['population']=='pilot' for r in values)==15 and sum(r['population']=='final' for r in values)==100

def test_public_adapter_excludes_reference_fields():
    values=load_public('ragtruth')
    assert all(not {'annotations','label','quality','reference'}&set(r) for r in values)

def test_fallback_preserves_exact_original_sentences_and_offsets():
    r={'id':'TOY','dataset':'ragtruth','original_prompt':'Summarize.','original_response':'If rain starts, the game may end.\nThe hall is open.','evidence':[]}
    value=fallback(r,'authored test only')
    assert value['status']=='fallback' and len(value['claims'])==2
    assert all(r['original_response'][c['start']:c['end']]==c['original_text']==c['text'] for c in value['claims'])
    assert value['claims'][0]['text']=='If rain starts, the game may end.'

def test_official_claim_is_not_reextracted_or_regenerated():
    r={'id':'TOY','dataset':'llm-aggrefact','original_prompt':'Judge claim.','claim':'The hall is open.','evidence':[{'chunk_id':'E','text':'The hall is open.'}]}
    d=make_draft(r);assert d.text==r['claim'] and d.evidence[0].text==r['evidence'][0]['text']

def test_portable_code_identifiers_have_no_absolute_workspace_paths():
    inventory=code_inventory();assert inventory and all(not (':' in p or p.startswith('/')) for p in inventory)
    assert {'criticrag/runner.py','criticrag/runtime.py','criticrag/data.py'}<=inventory.keys()

def test_no_reference_judge_allowed_for_claim_benchmark():
    protocol=read(ROOT/'protocol.json')
    assert protocol['binary_contract']['UNCERTAIN']=='abstention'
    assert protocol['binary_contract']['INVALID']=='invalid'
    assert protocol['binary_contract']['forced_mapping'] is None
    assert 'official labels only' in protocol['evaluation']['aggrefact_reference']

def test_binary_abstentions_and_invalid_are_not_silently_dropped():
    values=[{'official_support_label':label,'verdict':state} for label,state in [(0,'UNSUPPORTED'),(0,'UNCERTAIN'),(1,'SUPPORTED'),(1,'INVALID')]]
    result=binary_metrics(values)
    assert result['accuracy_full']['value']==.5 and result['balanced_accuracy_full']==.5
    assert result['answered_accuracy']['value']==1 and result['classification_coverage']['value']==.5
    assert result['confusion_answered']=={'tp':1,'fp':0,'fn':0,'tn':1}
    assert result['unclassified_by_reference']=={'positive':1,'negative':1}

def test_no_answered_predictions_keep_undefined_selective_scores():
    values=[{'official_support_label':label,'verdict':'INVALID'} for label in [0,1]]
    result=binary_metrics(values)
    assert result['accuracy_full']['value']==0 and result['balanced_accuracy_full']==0
    assert result['answered_f1']['value'] is None and result['answered_specificity']['value'] is None

def test_group_bootstrap_resamples_documents_not_nested_claims():
    values=[{'source_id':'A','v':1},{'source_id':'A','v':1},{'source_id':'B','v':0},{'source_id':'B','v':0}]
    result=grouped_ci(values,lambda sample:sum(r['v'] for r in sample)/len(sample),repetitions=100)
    assert result['source_groups']==2 and result['ci95']==[0,1]
