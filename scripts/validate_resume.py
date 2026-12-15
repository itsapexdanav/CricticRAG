"""Resume a completed run and record whether inference/checkpoints change."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import sqlite3
import subprocess
import sys

p=argparse.ArgumentParser()
p.add_argument('--run-dir',required=True,type=Path)
p.add_argument('--config',default='configs/smoke-v2.yaml')
args=p.parse_args()
root=args.run_dir
def snapshot():
    connection=sqlite3.connect(f'file:{(root/"state.sqlite").as_posix()}?mode=ro',uri=True)
    stages=connection.execute('SELECT record_id,stage,checksum FROM stages ORDER BY record_id,stage').fetchall()
    event_rows=connection.execute('SELECT payload FROM events ORDER BY id').fetchall()
    connection.close()
    calls=[json.loads(row[0]) for row in event_rows if 'raw_model_response' in json.loads(row[0])]
    return {'stages':stages,'model_calls':len(calls),'generation_calls':sum('raw_model_response' in q and q['raw_model_response']['request']['model'].startswith('qwen') for q in calls),
            'result_sha256':hashlib.sha256((root/'result.json').read_bytes()).hexdigest(),
            'telemetry_sha256':hashlib.sha256((root/'gpu_telemetry.json').read_bytes()).hexdigest()}
before=snapshot()
environment={**os.environ,'MPLCONFIGDIR':str(Path('.cache/matplotlib').resolve())}
command=[sys.executable,'-u','-m','experiments.run_paired','--config',args.config,'--run-dir',str(root),'--resume']
with (root/'resume.log').open('w',encoding='utf-8') as sink:
    process=subprocess.run(command,stdout=sink,stderr=subprocess.STDOUT,env=environment)
after=snapshot()
result={'command':command,'returncode':process.returncode,'before':before,'after':after,'no_new_inference':before['model_calls']==after['model_calls'],
        'immutable_checkpoints_unchanged':before['stages']==after['stages'],'derived_results_unchanged':before['result_sha256']==after['result_sha256'],
        'gpu_evidence_preserved':before['telemetry_sha256']==after['telemetry_sha256']}
result['passed']=process.returncode==0 and all(result[k] for k in ['no_new_inference','immutable_checkpoints_unchanged','derived_results_unchanged','gpu_evidence_preserved'])
(root/'resume_validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ['before','after']},indent=2))
raise SystemExit(0 if result['passed'] else 1)
