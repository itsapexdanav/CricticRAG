"""Versioned combined comparison from controlled and sentence-ablation artifacts."""
from copy import deepcopy
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from metrics.phase15 import score,summarize
from experiments.storage import atomic_json
from pipeline.schemas import content_hash

source=Path('results/development/phase15/controlled-v1')
sentences=Path('results/development/phase15/sentence-ablations-v1')
prompt=Path('results/development/phase15/prompt-control-v1')
root=Path('results/development/phase15/comparison-v2')
if root.exists() and any(root.iterdir()):
    raise FileExistsError('Comparison artifacts already exist; preserve them')
root.mkdir(parents=True,exist_ok=True)
read=lambda path:json.loads(Path(path).read_text(encoding='utf-8'))
rows=read(source/'result.json'); additions=read(sentences/'branches.json')
for rid,branches in read(prompt/'branches.json').items(): additions[rid].update(branches)
for row in rows:
    row['short_question_answer_evaluation']=row['answer_evaluation']
    row['answer_evaluation']=read('results/development/phase15/answer-rubric-v1/scores.json')[row['id']]
    for branch in row['conditions'].values():
        branch['metrics']=score(row['claims'],row['development_reference'],branch['actual_present_ids'],branch['qualified_claim_ids'])
        branch['historical_reference_metrics']=score(row['claims'],row['historical_reference'],branch['actual_present_ids'],branch['qualified_claim_ids'])
    for name,branch in additions[row['id']].items():
        assert branch['draft_hash']==row['draft']['text_hash'] and branch['initial_evidence_hash']==row['draft']['evidence_hash']
        branch['metrics']=score(row['claims'],row['development_reference'],branch['actual_present_ids'])
        branch['historical_reference_metrics']=score(row['claims'],row['historical_reference'],branch['actual_present_ids'])
        row['conditions'][name]=branch
manifest=read(source/'manifest.json')
manifest['run_id']=root.name
manifest['derived_from']=[str(source),str(sentences),str(prompt),'results/development/phase15/answer-rubric-v1']
manifest['parent_results_hash']=content_hash(read(source/'result.json'))
manifest['sentence_branches_hash']=content_hash(additions)
manifest['comparison_conditions']=sorted(rows[0]['conditions'])
manifest['answer_rubric']='Full original task; answer-rubric-v1; historical short-task scores preserved separately'
atomic_json(root/'manifest.json',manifest)
atomic_json(root/'result.json',rows)
atomic_json(root/'summary-v3.json',summarize(rows))
frozen=deepcopy(rows)
for r in frozen:
    for branch in r['conditions'].values(): branch['metrics']=branch['historical_reference_metrics']
atomic_json(root/'summary-frozen-reference.json',summarize(frozen))
atomic_json(root/'gpu_telemetry.json',read(source/'gpu_telemetry.json')+read(sentences/'gpu_telemetry.json')+read(prompt/'gpu_telemetry.json')+read('results/development/phase15/answer-rubric-v1/gpu_telemetry.json'))
atomic_json(root/'events.json',read(source/'events.json')+read(sentences/'events.json')+read(prompt/'events.json')+read('results/development/phase15/answer-rubric-v1/events.json'))
for dataset in ['fiqa','ragtruth']:
    atomic_json(root/dataset/'queries.json',[r for r in rows if r['dataset']==dataset])
print('Combined comparison saved:',root)
