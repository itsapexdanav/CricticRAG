"""Refresh persistent research status from actual immutable checkpoints."""
from pathlib import Path
import json,sqlite3,subprocess
base=Path('results/development/phase16')
def read(path,default=None):return json.loads(path.read_text(encoding='utf-8')) if path.exists() else default
state=read(base/'progress.json',{})
state['git_checkpoint']=subprocess.check_output(['git','log','-1','--format=%H'],text=True).strip()
state['execution']=read(base/'execution-progress.json',{})
state['checkpoint_counts']={}
for p in base.rglob('state.sqlite'):
    db=sqlite3.connect(f'file:{p.resolve().as_posix()}?mode=ro',uri=True)
    state['checkpoint_counts'][p.parent.as_posix()]={stage:n for stage,n in db.execute('SELECT stage,count(*) FROM stages GROUP BY stage')};db.close()
state['human_validation']='pending real independent annotation';state['pilot_started']=False;state['final_started']=False
state['critical_qualification']='All tested new protocols failed predefined critical capability gate; no readiness claim'
(base/'progress.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
print(json.dumps({'execution_next':state['execution'].get('next_step'),'checkpoints':state['checkpoint_counts']},indent=2))
