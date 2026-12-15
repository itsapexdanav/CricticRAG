"""Render legacy pages and every Phase1.7 section using only saved data."""
from pathlib import Path
import sys,json,urllib.request,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from streamlit.testing.v1 import AppTest
from dashboard.phase17 import SECTIONS
from experiments.storage import atomic_json
p=argparse.ArgumentParser();p.add_argument('--run-dir',required=True,type=Path);p.add_argument('--output',required=True,type=Path);args=p.parse_args()
def denied(*a,**k):raise AssertionError('Saved dashboard attempted network inference/access')
urllib.request.urlopen=denied
source=Path('dashboard/app.py').read_text(encoding='utf-8')
source=source.replace('runs = find_runs()',f'runs = [{{"path": {str(args.run_dir)!r}, "run_id": {args.run_dir.name!r}, "phase": "saved"}}]')
views=['overview','query_explorer','evidence_view','claims_view','citations_view','models_view','ablations_view','errors_view','gpu_view','human_view','export_view','policy_view','disagreement_view','localization_view','ragtruth_view','reliability_view'];checks=[]
def check(app,**case):checks.append({**case,'passed':not bool(app.exception),'exceptions':[e.message for e in app.exception]})
for view in views:
    app=AppTest.from_string(source.replace('navigation.run()',view+'()'),default_timeout=90).run();check(app,view=view,dataset='All')
    datasets=[v for v in next(w for w in app.selectbox if w.label=='Dataset').options if v!='All']
    for dataset in datasets:next(w for w in app.selectbox if w.label=='Dataset').select(dataset).run();check(app,view=view,dataset=dataset)
app=AppTest.from_string(source.replace('navigation.run()','reliability_view()'),default_timeout=90).run()
for section in SECTIONS:
    next(w for w in app.selectbox if w.label=='Phase 1.7 analysis').select(section).run()
    for task in ['All','QA','Data2txt','Summary']:
        next(w for w in app.selectbox if w.label=='Phase 1.7 task').select(task).run();check(app,section=section,task=task)
result={'run':str(args.run_dir),'network_allowed':False,'checks':checks,'passed':all(v['passed'] for v in checks)}
atomic_json(args.output,result);print(json.dumps({'passed':result['passed'],'checks':len(checks),'failures':[v for v in checks if not v['passed']]}));raise SystemExit(0 if result['passed'] else 1)
