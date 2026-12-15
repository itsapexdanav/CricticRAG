"""Counterbalance fresh answer presentation; no rubric/prompt revision."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import *
from experiments.storage import RunStore,atomic_json
from evaluation.answer_metrics import score_answers
from pipeline.schemas import Draft,Evidence,content_hash
from generation.generator import StrictOllamaGenerator
from gpu.lifecycle import ModelLifecycle
from gpu.discovery import discover
cases=[f for f in read(BASE/'fixtures-v1/answers.json') if f['id'] in ['qualification-complete','qualification-incomplete','qualification-incorrect']]
artifact=read('configs/model_candidates/phase16-gemma3.json')
save(BASE/'registration-order-amendment-v1.json',{'reason':'The first four fresh presentation jobs use identical single-answer prompts: they measure deterministic repetition, not changed presentation position. Add six counterbalanced presentations with unchanged rubric; no qualification tuning or revised references.',
 'cases':[f['id'] for f in cases],'orders':['forward','reverse'],'maximum_calls_without_parse_retries':6,'interpretation':'Physical execution order and opaque position ID vary jointly; independent per-answer context prevents conversational carryover. This cannot establish all judge-order biases.'})
root=BASE/'inference-order-v1';manifest={'artifact':artifact,'cases_hash':content_hash(cases),'code':sha(__file__),'amendment':sha(BASE/'registration-order-amendment-v1.json'),'context':8192,'output':768,'seed':17}
store=RunStore(root,manifest,resume=(root/'manifest.json').exists());hw=discover();life=ModelLifecycle('cuda:0',hw['gpus'][0]['uuid'])
pending=[order for order in ['forward','reverse'] if store.get(order,'order') is None]
prior=read(root/'gpu_telemetry.json') if (root/'gpu_telemetry.json').exists() else []
if pending:
    try:
        with life.stage('phase17_evaluator_counterbalanced_order'):
            client=StrictOllamaGenerator(artifact,life,8192,768)
            d=Draft(dataset='authored',record_id='order',question=cases[0]['question'],text='',evidence=(Evidence(chunk_id='source',text=cases[0]['context']),),generator_config_hash='authored',prompt_version='phase17-order')
            for order in pending:
                client.audit=lambda response,k=order:store.event(k,'order',{'raw_model_response':response})
                chosen=cases if order=='forward' else list(reversed(cases))
                # Same shuffle seed on reversed input gives counterbalanced positions.
                result=score_answers(client,d,{f['id']:f['answer'] for f in chosen},seed=17017)
                store.put(order,'order',result)
    finally:atomic_json(root/'gpu_telemetry.json',prior+life.events);atomic_json(root/'events.json',store.errors())
save(root/'results.json',{order:store.get(order,'order') for order in ['forward','reverse']});store.close();print('Six fresh counterbalanced answer presentations completed')
