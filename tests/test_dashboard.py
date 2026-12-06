import json

from dashboard.loaders import load_run, find_runs, flatten_claims
from dashboard.exports import jsonl, csv, latex
from experiments.storage import RunStore


def test_saved_result_loaders_and_exports(tmp_path):
    root=tmp_path/'run'
    store=RunStore(root,{'schema_version':'2.0','run_id':'fixture','phase':'smoke','records':[{'id':'r','dataset':'fiqa'}]})
    store.put('r','dataset',{'question':'q'})
    store.close()
    manifest,rows,telemetry=load_run(root)
    assert rows[0]['status']=='pending'
    assert find_runs(tmp_path)[0]['run_id']=='fixture'
    (root/'result.json').write_text(json.dumps([{'id':'r','dataset':'fiqa','status':'error','claims':[],'conditions':{}}]))
    _,rows,_=load_run(root)
    assert rows[0]['status']=='error'
    assert json.loads(jsonl(rows))['id']=='r'
    assert b'fiqa' in csv(rows)
    assert 'tabular' in latex(rows)
    assert flatten_claims(rows)==[]


def test_dashboard_has_no_inference_on_load(monkeypatch):
    import urllib.request
    def denied(*args,**kwargs):
        raise AssertionError('Dashboard attempted network/model inference')
    monkeypatch.setattr(urllib.request,'urlopen',denied)
    from streamlit.testing.v1 import AppTest
    app=AppTest.from_file('dashboard/app.py',default_timeout=30).run()
    assert not app.exception
