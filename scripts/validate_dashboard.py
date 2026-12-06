"""Render all fourteen dashboard views against a saved run, without network access."""
from pathlib import Path
import argparse
import json
import sys
import urllib.request

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from streamlit.testing.v1 import AppTest

p=argparse.ArgumentParser()
p.add_argument('--run-dir',required=True,type=Path)
p.add_argument('--output',type=Path,help='Store validation outside immutable historical run')
args=p.parse_args()
def denied(*args,**kwargs):
    raise AssertionError('Dashboard rendering attempted network access')
urllib.request.urlopen=denied
source=Path('dashboard/app.py').read_text(encoding='utf-8')
source=source.replace('runs = find_runs()',f'runs = [{{"path": {str(args.run_dir)!r}, "run_id": {args.run_dir.name!r}, "phase": "smoke"}}]')
views=['overview','query_explorer','evidence_view','claims_view','citations_view','models_view',
       'ablations_view','errors_view','gpu_view','human_view','export_view','policy_view','disagreement_view','localization_view','ragtruth_view']
checks=[]
for view in views:
    app=AppTest.from_string(source.replace('navigation.run()',f'{view}()'),default_timeout=60).run()
    checks.append({'view':view,'dataset':'All','passed':not bool(app.exception),'exceptions':[e.message for e in app.exception]})
    datasets=[v for v in next(w for w in app.selectbox if w.label=='Dataset').options if v!='All']
    for dataset in datasets:
        widget=next(w for w in app.selectbox if w.label=='Dataset')
        widget.select(dataset).run()
        checks.append({'view':view,'dataset':dataset,'passed':not bool(app.exception),'exceptions':[e.message for e in app.exception]})
    if view in {'overview','policy_view'}:
        reference=next((w for w in app.radio if w.label=='Automated reference population'),None)
        if reference is not None:
            reference.set_value('Revised Phase 1.5').run()
            checks.append({'view':view,'dataset':'ragtruth','reference':'revised','passed':not bool(app.exception),'exceptions':[e.message for e in app.exception]})
    task=next((w for w in app.selectbox if w.label=='RAGTruth task category'),None)
    if task is not None:
        for category in ['Data2txt','QA','Summary']:
            task=next(w for w in app.selectbox if w.label=='RAGTruth task category')
            task.select(category).run()
            checks.append({'view':view,'task':category,'passed':not bool(app.exception),'exceptions':[e.message for e in app.exception]})
result={'run':str(args.run_dir),'network_allowed':False,'checks':checks,'passed':all(c['passed'] for c in checks)}
target=args.output or args.run_dir/'dashboard_validation.json'
target.parent.mkdir(parents=True,exist_ok=True)
target.write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
raise SystemExit(0 if result['passed'] else 1)
