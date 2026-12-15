"""Sequential deadline-bounded orchestration with persistent recovery commands."""
from pathlib import Path
from datetime import datetime,timezone
import subprocess,sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from finalization.data import ROOT,read
from experiments.storage import atomic_json
path=ROOT/'execution-progress.json';state=read(path) if path.exists() else {'steps':[]}
steps=[('ragtruth','pilot'),('ragtruth','final'),('llm-aggrefact','development'),('llm-aggrefact','test')]
for dataset,population in steps:
    if not (ROOT/'datasets'/dataset/'manifest.json').exists():
        state['pending_access']=dataset;continue
    result=ROOT/'runs'/dataset/population/'result-inference-only.json'
    if result.exists() and all({'E8','E9','MiniCheck'}<=set(r['predictions']) and (dataset!='ragtruth' or 'reference' in r['predictions']) for r in read(result)):continue
    command=[sys.executable,'-X','utf8','-u','main.py','evaluate','--dataset',dataset,'--population',population,'--method','all']
    log=ROOT/(dataset+'-'+population+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'.log')
    step={'dataset':dataset,'population':population,'command':command,'log':str(log),'status':'running'};state['steps'].append(step);state['next_step']='Running '+dataset+'/'+population;atomic_json(path,state)
    with log.open('w',encoding='utf-8') as sink:code=subprocess.run(command,stdout=sink,stderr=subprocess.STDOUT).returncode
    step.update(status='completed' if code==0 else 'failed',exit_code=code);atomic_json(path,state)
    if code:raise SystemExit(code)
state['next_step']='Prepare missing authorized dataset access if pending; otherwise aggregate, dashboard, manuscript and package';state['resume_command']='.venv\\Scripts\\python.exe -X utf8 -u finalization/execute.py';atomic_json(path,state)
print(state['next_step'])
