"""Render the clean six-page dashboard from saved artifacts with network denied."""
from pathlib import Path
import sys,json,urllib.request
from streamlit.testing.v1 import AppTest
from .data import ROOT
from experiments.storage import atomic_json
def validate():
    def denied(*args,**kwargs):raise AssertionError('Dashboard attempted network access/inference')
    urllib.request.urlopen=denied
    path=Path('submission/CriticRAG/dashboard/app.py').resolve();source=path.read_text(encoding='utf-8')
    source=source.replace("ROOT=Path(__file__).resolve().parents[1]",'ROOT=Path('+repr(str(path.parents[1]))+')')
    checks=[]
    for view in ['overview','benchmarks','methodology','inspect','performance','research']:
        app=AppTest.from_string(source.replace('navigation.run()',view+'()'),default_timeout=90).run()
        for dataset in ['ragtruth','llm-aggrefact']:
            next(w for w in app.selectbox if w.label=='Dataset').select(dataset).run()
            widget=next((w for w in app.selectbox if w.label=='Evaluation population'),None)
            if widget is None:
                checks.append({'view':view,'dataset':dataset,'passed':False,'reason':'Missing completed population'});continue
            populations=list(widget.options)
            for population in populations:
                next(w for w in app.selectbox if w.label=='Evaluation population').select(population).run()
                checks.append({'view':view,'dataset':dataset,'population':population,'passed':not bool(app.exception),'exceptions':[e.message for e in app.exception]})
                task=next((w for w in app.selectbox if w.label=='Task'),None)
                if task is not None:
                    for category in ['QA','Data2txt','Summary']:
                        next(w for w in app.selectbox if w.label=='Task').select(category).run()
                        checks.append({'view':view,'dataset':dataset,'population':population,'task':category,'passed':not bool(app.exception),'exceptions':[e.message for e in app.exception]})
    result={'passed':all(c['passed'] for c in checks),'checks':checks,'network_allowed':False,'pages':6}
    atomic_json(ROOT/'dashboard-validation.json',result);print(json.dumps({'passed':result['passed'],'checks':len(checks),'failures':[c for c in checks if not c['passed']]}))
    if not result['passed']:raise SystemExit(1)
