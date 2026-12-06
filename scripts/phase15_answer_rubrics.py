"""Score all observed answers against the complete original task, with no labels."""
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from evaluation.answer_metrics import score_answers
from experiments.storage import RunStore,atomic_json
from generation.generator import StrictOllamaGenerator
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
from pipeline.schemas import Draft,content_hash

read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
records=read('results/development/phase15/controlled-v1/result.json')
additions=[read('results/development/phase15/'+p+'/branches.json') for p in ['sentence-ablations-v1','prompt-control-v1']]
artifact=read('configs/model_artifacts/evaluator.json')
root=Path('results/development/phase15/answer-rubric-v1')
manifest={'schema_version':'phase15-full-task-rubric','artifact':artifact,'records_hash':content_hash(records),
          'additions_hash':content_hash(additions),'protocol':'full original RAGTruth prompt (already includes source); FiQA question and evidence; unique answer hashes; seed17; unqualified automated judge'}
store=RunStore(root,manifest,resume=(root/'manifest.json').exists())
hw=discover(); life=ModelLifecycle('cuda:0',hw['gpus'][0]['uuid'])
pending=[r for r in records if store.get(r['id'],'rubric') is None]
if pending:
    with life.stage('full_task_answer_rubric'):
        client=StrictOllamaGenerator(artifact,life,8192,768)
        for r in pending:
            branches=dict(r['conditions'])
            for extra in additions: branches.update(extra[r['id']])
            draft=Draft.model_validate(r['draft'])
            if r['dataset']=='ragtruth':
                # Original prompt contains task constraints and source; no truncation or duplicate evidence.
                draft=draft.model_copy(update={'question':r['dataset_record']['original_prompt'],'evidence':()})
            client.audit=lambda response,rid=r['id']:store.event(rid,'rubric',{'raw_model_response':response})
            unique={content_hash(b['answer']):b['answer'] for b in branches.values()}
            scores=score_answers(client,draft,unique,seed=17+int(content_hash(r['id'])[:8],16))
            store.put(r['id'],'rubric',{name:scores[content_hash(b['answer'])] for name,b in branches.items()})
            print(r['id'],len(unique),'unique full-task answers',flush=True)
    atomic_json(root/'gpu_telemetry.json',life.events)
atomic_json(root/'scores.json',{r['id']:store.get(r['id'],'rubric') for r in records})
atomic_json(root/'events.json',store.errors());store.close()
