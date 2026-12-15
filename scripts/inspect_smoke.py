"""Read persisted smoke checkpoints without contacting any backend."""
import argparse
import json
from collections import Counter
from pathlib import Path
import sqlite3

p = argparse.ArgumentParser()
p.add_argument('run_dir', type=Path)
args = p.parse_args()
c = sqlite3.connect(f'file:{(args.run_dir / "state.sqlite").as_posix()}?mode=ro', uri=True)
print('Stages:', c.execute('SELECT stage,count(*) FROM stages GROUP BY stage').fetchall())
print('Latest events:')
for rid, stage, payload in c.execute('SELECT record_id,stage,payload FROM events ORDER BY id DESC LIMIT 5'):
    value=json.loads(payload)
    print(rid,stage,{k:v for k,v in value.items() if k in ('error','message','status','attempt')})
for (payload,) in c.execute('SELECT payload FROM stages WHERE stage=?',('result',)):
    value=json.loads(payload)
    print(value['id'],value['status'],value.get('errors'))
