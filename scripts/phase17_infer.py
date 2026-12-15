"""Registered new inference only; checkpoint per fixture/claim, immutable manifests."""
from pathlib import Path
import sys,argparse,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import *
from phase17.mechanisms import evidence_order
from phase16.data import records,draft
from critic.audited_verification import verify_one
from experiments.storage import RunStore,atomic_json
from generation.generator import StrictOllamaGenerator
from pipeline.schemas import Evidence,Draft,content_hash
from evaluation.answer_metrics import score_answers
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
p=argparse.ArgumentParser();p.add_argument('--stage',required=True,choices=['qwen-qualification','gemma-qualification','evaluator','E13']);args=p.parse_args()
read(BASE/'registration-v1.json');stage=args.stage
artifact=read('configs/model_candidates/phase16-'+('gemma3' if stage.startswith('gemma') or stage=='evaluator' else 'qwen3')+'.json')
fixtures=read(BASE/'fixtures-v1/answers.json' if stage=='evaluator' else BASE/'fixtures-v1/semantic.json')
claims=read(OLD/'extraction-v1/common-claims-v2.json');public=records()
root=BASE/('inference-'+stage+'-v1');code={p.as_posix():sha(p) for p in [Path(__file__),Path('phase17/mechanisms.py'),Path('critic/audited_verification.py'),Path('evaluation/answer_metrics.py')]}
manifest={'stage':stage,'artifact':artifact,'code':code,'fixture_hash':content_hash(fixtures),'public_hash':content_hash(public),'claims_hash':content_hash(claims),
 'registration_hash':sha(BASE/'registration-v1.json'),'context':8192,'output':1024 if stage!='evaluator' else 768,'seed':17,'diagnostic_only':True}
store=RunStore(root,manifest,resume=(root/'manifest.json').exists());hw=discover();life=ModelLifecycle('cuda:0',hw['gpus'][0]['uuid'])
prior=read(root/'gpu_telemetry.json') if (root/'gpu_telemetry.json').exists() else []
jobs=[]
if stage=='E13':
    for r in public:
        if r['task_type']=='Summary':jobs.extend((r['id']+':'+c['claim_id'],r,c) for c in claims[r['id']])
elif stage=='evaluator':
    jobs=[(f['id'],f,None) for f in fixtures]
    # Ten order/format/verbosity probes, fixed before observing this evaluator suite.
    base=next(f for f in fixtures if f['id']=='qualification-complete')
    for i in range(10):
        f={**base,'id':'presentation-'+str(i),'answer':base['answer'] if i<4 else ('**'+base['answer']+'**' if i<7 else base['answer']+' '+base['answer']),
          'presentation':'identical answer, varying opaque ID/order' if i<4 else 'markdown' if i<7 else 'repetition'}
        jobs.append((f['id'],f,None))
else:jobs=[(f['id'],f,None) for f in fixtures]
pending=[job for job in jobs if store.get(job[0],stage) is None]
if pending:
    try:
        with life.stage('phase17_'+stage):
            client=StrictOllamaGenerator(artifact,life,8192,manifest['output'])
            for key,r,c in pending:
                client.audit=lambda response,k=key:store.event(k,stage,{'raw_model_response':response})
                started=time.perf_counter()
                if stage=='E13':
                    evidence,units=evidence_order(draft(r).evidence,c)
                    result={**verify_one(client,r['original_prompt'],evidence,c),'units':units}
                elif stage=='evaluator':
                    d=Draft(dataset='authored',record_id=key,question=r['question'],text=r['answer'],evidence=(Evidence(chunk_id='source',text=r['context']),),generator_config_hash='authored',prompt_version='phase17-authored')
                    try:result=score_answers(client,d,{key:r['answer']},seed=17017)[key]
                    except Exception as e:result={'status':'INVALID','error':str(e)}
                else:result=verify_one(client,'Judge the single claim against the supplied source.',(Evidence(chunk_id='source',text=r['premise']),),{'claim_id':key,'text':r['claim']},stage=='gemma-qualification')
                store.put(key,stage,{**result,'seconds':time.perf_counter()-started});print(stage,key,flush=True)
    finally:
        atomic_json(root/'gpu_telemetry.json',prior+life.events);atomic_json(root/'events.json',store.errors())
save(root/'results.json',{key:store.get(key,stage) for key,_,_ in jobs});atomic_json(root/'events.json',store.errors());store.close()
print('Completed',stage,'jobs',len(jobs),'new',len(pending),flush=True)
