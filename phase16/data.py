"""Inference data boundary: no human spans, labels, model verdicts or actions."""
import json
from pathlib import Path
from pipeline.schemas import Draft,content_hash

PUBLIC={'id','response_id','dataset','source_id','task_type','split','original_prompt','original_response','source_context','evidence','generating_model','temperature','dataset_revision'}
def records():
    root=Path('results/development/phase16/dataset-v1')
    rows=json.loads((root/'inference-records.json').read_text(encoding='utf-8'))
    manifest=json.loads((root/'manifest.json').read_text(encoding='utf-8'))
    assert content_hash(rows)==manifest['public_hash']
    assert len(rows)==20 and {r['response_id'] for r in rows}=={m['id'] for m in manifest['development']}
    if any(set(r)!=PUBLIC or r['dataset']!='ragtruth' for r in rows):raise ValueError('Inference record contains forbidden or missing fields')
    return rows
def draft(r):
    return Draft(dataset='ragtruth',record_id=r['id'],question=r['original_prompt'],text=r['original_response'],
        evidence=tuple(r['evidence']),generator_config_hash='official-original-response:'+r['generating_model'],prompt_version='phase16-original-ragtruth')
