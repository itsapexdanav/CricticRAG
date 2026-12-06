"""Wait for sequential inference completion, then run independent saved-data evaluation."""
from pathlib import Path
from datetime import datetime,timezone
import json,subprocess,sys,time
base=Path('results/development/phase16');statepath=base/'postprocessing-progress.json'
while True:
    try:state=json.loads((base/'execution-progress.json').read_text(encoding='utf-8'))
    except (FileNotFoundError,json.JSONDecodeError):time.sleep(1);continue
    step=next((s for s in reversed(state['steps']) if s['name']=='controlled-development'),None)
    if step and step.get('exit_code')==0:break
    if step and step.get('exit_code',0)!=0:raise RuntimeError('Controlled run failed; resume it before evaluation')
    time.sleep(1)
steps=[('MiniCheck','scripts/phase16_minicheck.py'),('evaluation','scripts/phase16_evaluate.py'),('human-answers','scripts/phase16_human_answers.py')]
progress={'steps':[]}
if statepath.exists():progress=json.loads(statepath.read_text(encoding='utf-8'))
for name,script in steps:
    if any(v['name']==name and v.get('exit_code')==0 for v in progress['steps']):continue
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');log=base/(name+'-'+stamp+'.txt');entry={'name':name,'status':'running','log':str(log),'command':[sys.executable,'-u',script]}
    progress['steps'].append(entry);statepath.write_text(json.dumps(progress,indent=2),encoding='utf-8');print('Starting',name,flush=True)
    with log.open('w',encoding='utf-8') as sink:result=subprocess.run(entry['command'],stdout=sink,stderr=subprocess.STDOUT)
    entry.update(exit_code=result.returncode,status='completed' if result.returncode==0 else 'failed');statepath.write_text(json.dumps(progress,indent=2),encoding='utf-8')
    print(name,'exit',result.returncode,flush=True)
    if result.returncode:sys.exit(result.returncode)
progress['next_step']='Inspect analysis.json and qualification, choose provisional candidate, build reports, final dashboard/tests and actual resume validation';statepath.write_text(json.dumps(progress,indent=2),encoding='utf-8')
