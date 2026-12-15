"""Refresh interruption recovery from actual transactional checkpoints."""
from pathlib import Path
import sys,sqlite3
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import *
from experiments.storage import atomic_json
progress=read(BASE/'progress.json');progress['execution']=read(BASE/'execution-progress.json') if (BASE/'execution-progress.json').exists() else {}
progress['checkpoints']={}
for p in BASE.glob('*/state.sqlite'):
    db=sqlite3.connect(f'file:{p.resolve().as_posix()}?mode=ro',uri=True)
    stages=db.execute('SELECT record_id,stage,checksum FROM stages ORDER BY rowid').fetchall()
    progress['checkpoints'][p.parent.name]={'completed':len(stages),'last_successful_checkpoint':stages[-1] if stages else None};db.close()
progress['stage']=progress['execution'].get('next_step','audit')
progress['resume_command']='.venv\\Scripts\\python.exe -X utf8 -u scripts/phase17_execute.py'
progress['human_validation']='pending genuine independent annotations; all prepared scientific labels blank'
atomic_json(BASE/'progress.json',progress)
print(progress['stage'])
