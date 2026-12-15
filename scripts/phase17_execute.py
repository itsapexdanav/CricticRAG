"""Sequential registered GPU stages; reuse completed runs after interruption."""
from pathlib import Path
import sys,subprocess,json,datetime
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import BASE,read
from experiments.storage import atomic_json
path=BASE/'execution-progress.json';progress=read(path) if path.exists() else {'steps':[],'pilot_started':False,'final_started':False}
steps=[(n,[sys.executable,'-X','utf8','-u','scripts/phase17_infer.py','--stage',n],BASE/('inference-'+n+'-v1/results.json')) for n in ['qwen-qualification','gemma-qualification','evaluator','E13']]
steps.append(('E16',[sys.executable,'-X','utf8','-u','scripts/phase17_t5.py'],BASE/'inference-E16-v1/results.json'))
for name,command,result in steps:
    if result.exists():continue
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');log=BASE/(name+'-'+stamp+'.txt')
    step={'stage':name,'command':command,'log':str(log),'status':'running'};progress['steps'].append(step);progress['next_step']='Running '+name;atomic_json(path,progress)
    with log.open('w',encoding='utf-8') as out:code=subprocess.run(command,stdout=out,stderr=subprocess.STDOUT).returncode
    step.update(status='completed' if code==0 else 'failed',exit_code=code);atomic_json(path,progress)
    if code:raise SystemExit(code)
progress['next_step']='Build comparisons, expanded human material, dashboard, tests and reproducibility report';atomic_json(path,progress)
print('All registered inference stages completed without rerunning successful stages')
