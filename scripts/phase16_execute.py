"""Sequential GPU execution with durable progress and immutable per-call checkpoints."""
from pathlib import Path
import json,subprocess,sys,time
from datetime import datetime,timezone
base=Path('results/development/phase16')
steps=[('qwen3-benchmark',['scripts/phase16_benchmark.py','--artifact','configs/model_candidates/phase16-qwen3.json','--name','qwen3-v2']),
 ('gemma3-benchmark',['scripts/phase16_benchmark.py','--artifact','configs/model_candidates/phase16-gemma3.json','--name','gemma3-v2']),
 ('extraction',['scripts/phase16_extract.py']),('controlled-development',['scripts/phase16_run.py'])]
state={'phase':'Phase1.6','pilot_started':False,'final_started':False,'steps':[]}
path=base/'execution-progress.json'
if path.exists():state=json.loads(path.read_text(encoding='utf-8'))
for name,command in steps:
    old=next((s for s in state['steps'] if s['name']==name and s.get('exit_code')==0),None)
    if old:continue
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');log=base/(name+'-'+stamp+'.txt')
    item={'name':name,'started_at':stamp,'command':[sys.executable,'-u']+command,'log':str(log),'status':'running'}
    state['steps'].append(item);state['next_step']=name;path.write_text(json.dumps(state,indent=2),encoding='utf-8')
    print('Starting',name,flush=True)
    with log.open('w',encoding='utf-8') as sink:result=subprocess.run(item['command'],stdout=sink,stderr=subprocess.STDOUT)
    item.update(exit_code=result.returncode,status='completed' if result.returncode==0 else 'failed');path.write_text(json.dumps(state,indent=2),encoding='utf-8')
    print(name,'exit',result.returncode,flush=True)
    if result.returncode:sys.exit(result.returncode)
state['next_step']='Run evaluation-only aggregation, human materials, dashboard tests and report';path.write_text(json.dumps(state,indent=2),encoding='utf-8')
