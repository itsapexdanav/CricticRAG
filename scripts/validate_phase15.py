"""Read-only evidence invariants plus an actual completed-run resume check."""
from pathlib import Path
import hashlib
import json
import sqlite3
import subprocess
import sys
import zipfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pipeline.schemas import content_hash
from metrics.phase15 import represented,score
from experiments.storage import atomic_json

base=Path('results/development/phase15'); root=base/'controlled-v1'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
checks=[]
def check(name,value,details=None):
    checks.append({'name':name,'passed':bool(value),'details':details})
def snapshot():
    db=sqlite3.connect(f'file:{(root/"state.sqlite").resolve().as_posix()}?mode=ro',uri=True)
    stages=db.execute('SELECT record_id,stage,checksum FROM stages ORDER BY record_id,stage').fetchall()
    events=db.execute('SELECT COUNT(*) FROM events').fetchone()[0];db.close()
    return {'stages':stages,'event_count':events,'exports':{p.name:sha(p) for p in root.glob('*.json')}}
before=snapshot()
process=subprocess.run([sys.executable,'-m','experiments.phase15_run','--run-dir',str(root),'--resume','--allow-unqualified-development'],capture_output=True,text=True)
after=snapshot()
check('actual_resume_exit',process.returncode==0,process.stdout+process.stderr)
check('resume_no_new_events_or_changed_checkpoints_or_exports',before==after,{'before_events':before['event_count'],'after_events':after['event_count'],'stages':len(before['stages'])})
historic=read(base/'audit-v1/historical-sha256.json')
changed=[p for p,h in historic.items() if not Path(p).exists() or sha(p)!=h]
check('all_historical_files_unchanged',not changed,{'files':len(historic),'changed':changed})
rows=read(base/'comparison-v2/result.json'); originals=read('results/smoke/paired/smoke-20261206-v2r2/result.json')
check('same_ten_records',len(rows)==10 and {r['id'] for r in rows}=={r['id'] for r in originals})
check('same_84_claims_and_original_drafts',sum(len(r['claims']) for r in rows)==84 and all(r['draft']==o['draft'] and [c['claim_id'] for c in r['claims']]==[c['claim_id'] for c in o['claims']] for r,o in zip(rows,originals)))
check('all_ten_conditions',all(set(r['conditions'])=={'E1','E2','E3','E4','E4-P','E4-S','E5','E5-A','E5-B','E5-C'} for r in rows))
representation=[];metric_errors=[]
for r in rows:
    for name,b in r['conditions'].items():
        if b.get('source_span_projection'):
            actual=[c['claim_id'] for c in r['claims'] if c['original_text'] in b['answer']]
        else: actual=represented(r['claims'],b['answer'],b.get('render_spans'),baseline=name=='E1')
        if set(actual)!=set(b['actual_present_ids']): representation.append((r['id'],name))
        for ref,field in [('development_reference','metrics'),('historical_reference','historical_reference_metrics')]:
            if score(r['claims'],r[ref],actual,b.get('qualified_claim_ids',[]))!=b[field]:metric_errors.append((r['id'],name,ref))
check('actual_text_representation_matches_all_100_branches',not representation,representation)
check('all_metrics_recompute_with_both_reference_versions',not metric_errors,metric_errors)
check('localization_exact_original_substrings',all(r['draft']['text'][c['localization']['start']:c['localization']['end']]==c['localization']['quote'] for r in rows for c in r['claims']))
check('independent_references_cover_all_claims',all({j['claim_id'] for j in r['development_reference']}=={c['claim_id'] for c in r['claims']} for r in rows))
check('full_task_rubrics_cover_all_conditions',all(set(r['answer_evaluation'])==set(r['conditions']) for r in rows))
check('no_pilot_or_final_authorization',read('configs/phase_approvals.json')['allowed_phases']==['smoke'])
events=read(base/'comparison-v2/events.json');calls=[e['raw_model_response'] for e in events if 'raw_model_response' in e]
check('all_recorded_llm_calls_fully_gpu_resident',all(c['placement_before']['size_vram']>=c['placement_before']['size'] and c['placement_after']['size_vram']>=c['placement_after']['size'] for c in calls),{'calls':len(calls)})
check('human_material_audit_passed',read(base/'human-material-audit.json')['passed'])
dest=base/'validation';dest.mkdir(exist_ok=True)
files=sorted({p for folder in ['critic','generation','gpu','retrieval','pipeline','evaluation','experiments','scripts','tests','dashboard','configs','ingestion','distributed','metrics','docs'] for p in Path(folder).rglob('*') if p.is_file() and p.suffix in {'.py','.yaml','.json','.ps1','.md'} and '__pycache__' not in p.parts})
files+= [Path(p) for p in ['README.md','pyproject.toml','requirements-v2.lock.txt','requirements-v2.txt']]
archive=dest/'source-phase15.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as out:
    for p in files:out.write(p,p.as_posix())
atomic_json(dest/'source-sha256.json',{p.as_posix():sha(p) for p in files})
result={'passed':all(c['passed'] for c in checks),'checks':checks,'source_archive_sha256':sha(archive),'git_head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'git_dirty':bool(subprocess.check_output(['git','status','--porcelain'],text=True))}
atomic_json(dest/'validation.json',result)
print(json.dumps(result,indent=2));raise SystemExit(0 if result['passed'] else 1)
