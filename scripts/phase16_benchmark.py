"""Resume-safe progressive qualification; no RAGTruth access or prompt tuning."""
from pathlib import Path
from collections import Counter
import argparse,json,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.storage import RunStore,atomic_json
from pipeline.schemas import Evidence,content_hash
from phase16.verification import verify
from generation.generator import StrictOllamaGenerator
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle

p=argparse.ArgumentParser();p.add_argument('--artifact',required=True);p.add_argument('--name',required=True);p.add_argument('--modes',nargs='+',default=['ordinary','structured']);args=p.parse_args()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'));artifact=read(args.artifact)
fixtures=Path('results/development/phase16/capability-fixtures-v2');root=Path('results/development/phase16/benchmark')/args.name
cases={s:read(fixtures/(s+'.json')) for s in ['prompt-development','qualification']}
manifest={'artifact':artifact,'fixture_hash':content_hash(cases),'code_hash':content_hash(Path('phase16/verification.py').read_text(encoding='utf-8')),'modes':args.modes,'context':8192,'output':1024,'seed':17}
store=RunStore(root,manifest,resume=(root/'manifest.json').exists());hw=discover();life=ModelLifecycle('cuda:0',hw['gpus'][0]['uuid'])
try:
    for mode in args.modes:
        pending=[(split,c) for split,cs in cases.items() for c in cs if store.get(c['id'],mode) is None]
        if not pending:continue
        with life.stage(args.name+'_'+mode):
            client=StrictOllamaGenerator(artifact,life,8192,1024)
            for split,c in pending:
                client.audit=lambda response,cid=c['id']:store.event(cid,mode,{'raw_model_response':response})
                start=time.perf_counter();j=verify(client,'Assess only source support.',(Evidence(chunk_id='e1',text=c['premise']),),{'claim_id':c['id'],'text':c['claim']},mode)
                store.put(c['id'],mode,{'split':split,'category':c['category'],'critical':c['critical'],'expected':c['expected'],'judgment':j,'correct':j['verdict']==c['expected'],'seconds':time.perf_counter()-start})
                print(args.name,mode,c['id'],j['verdict'],j['verdict']==c['expected'],flush=True)
        atomic_json(root/'gpu_telemetry.json',life.events)
    results={}
    for mode in args.modes:
        results[mode]={}
        for split,cs in cases.items():
            values=[store.get(c['id'],mode) for c in cs];correct=sum(v['correct'] for v in values);critical=sum(not v['correct'] and v['critical'] for v in values);invalid=sum(v['judgment']['verdict']=='INVALID' for v in values)
            results[mode][split]={'correct':correct,'total':len(values),'critical_failures':critical,'invalid':invalid,'qualified':correct/len(values)>=.95 and critical==0 and invalid==0,
                'categories':{cat:{'correct':sum(v['correct'] for v in values if v['category']==cat),'total':sum(v['category']==cat for v in values)} for cat in sorted({v['category'] for v in values})},'cases':values}
    atomic_json(root/'qualification.json',{'artifact':artifact,'hardware':hw,'results':results,'events':store.errors()})
finally:
    if life.events:atomic_json(root/'gpu_telemetry.json',life.events)
    store.close()
