"""Final read-only evidence checks plus actual no-inference resume."""
from pathlib import Path
import hashlib,json,sqlite3,subprocess,sys,zipfile,ast
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pipeline.schemas import content_hash
from metrics.phase15 import represented,score
from phase16.data import records
from experiments.storage import atomic_json
base=Path('results/development/phase16');root=base/'controlled-v2';dest=base/'validation';dest.mkdir(exist_ok=True)
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
checks=[]
def check(name,value,details=None):checks.append({'name':name,'passed':bool(value),'details':details})
start=read(base/'start/starting-state.json');old=start['phase15_evidence_sha256']
changed=[p for p,h in old.items() if not Path(p).exists() or sha(p)!=h]
check('all_phase15_and_smoke_artifacts_unchanged',not changed,{'files':len(old),'changed':changed})
public=records();manifest=read(base/'dataset-v1/manifest.json')
groups=[{r['source_id'] for r in manifest[key]} for key in ['development','pilot_reserved_metadata_only','final_reserved_metadata_only']]
check('source_group_partitions_disjoint',not any(groups[i]&groups[j] for i in range(3) for j in range(i+1,3)))
rows=read(base/'comparison-v1/result.json')
check('all20_authorized_records_accounted',len(rows)==20 and {r['id'] for r in rows}=={r['id'] for r in public})
check('original42_ids_and_claims_unchanged',all([(c['claim_id'],c['text'],c['start'],c['end']) for c in r['claims']]==[(c['claim_id'],c['text'],c['start'],c['end']) for c in next(v for v in rows if v['id']==r['id'])['claims']] for r in read('results/development/phase15/comparison-v2/result.json') if r['dataset']=='ragtruth'))
check('original5_E4_E5_answers_and_evidence_unchanged',all(all(next(v for v in rows if v['id']==r['id'])['conditions'][name]['answer']==r['conditions'][name]['answer'] for name in ['E4','E5']) and next(v for v in rows if v['id']==r['id'])['draft']['evidence']==r['draft']['evidence'] for r in read('results/development/phase15/comparison-v2/result.json') if r['dataset']=='ragtruth'))
check('original_human_span_offsets_exact',all(r['original_response'][g['start']:g['end']]==g['text'] for r in rows for g in r['dataset_record']['annotations']))
check('all_claim_source_offsets_exact',all(r['original_response'][c['start']:c['end']]==c['original_text'] for r in rows for c in r['claims']))
errors=[];partial=[]
for r in rows:
    for name,b in r['conditions'].items():
        if name=='E1':actual=[c['claim_id'] for c in r['claims'] if r['original_response'][c['start']:c['end']]==c['original_text']]
        elif b.get('source_patch_projection'):
            actual=[c['claim_id'] for c in r['claims'] if not any(max(c['start'],a)<min(c['end'],z) for a,z in b['removed_original_spans'])]
            for cert in b['survival_certificates']:
                if b['answer'][cert['output_start']:cert['output_end']]!=r['original_response'][cert['original_start']:cert['original_end']]:errors.append([r['id'],name,'survivor mismatch'])
            partial.extend((r['id'],cid) for cid in b.get('partial_claim_ids',[]))
        else:actual=represented(r['claims'],b['answer'],b.get('render_spans'))
        if set(actual)!=set(b['actual_present_ids']):errors.append([r['id'],name,'actual representation mismatch'])
        if score(r['claims'],r['development_reference'],actual,b.get('qualified_claim_ids',[]))!=b['metrics']:errors.append([r['id'],name,'metric mismatch'])
check('all_actual_output_metrics_and_source_survivors_match',not errors,errors)
check('source_deletions_do_not_partially_delete_common_claims',not partial,partial)
check('no_unintentional_empty_answers',all(b['answer'].strip() for r in rows for b in r['conditions'].values()))
check('no_new_E5_gate_run',sum('E5' in r['conditions'] for r in rows)==5)
parent=base/'controlled-v1'
db1=sqlite3.connect(f'file:{(parent/"state.sqlite").resolve().as_posix()}?mode=ro',uri=True)
db2=sqlite3.connect(f'file:{(root/"state.sqlite").resolve().as_posix()}?mode=ro',uri=True)
prior_stages=db1.execute('SELECT record_id,stage,checksum FROM stages').fetchall()
check('all65_successful_parent_checkpoints_reused_exactly',len(prior_stages)==65 and all(db2.execute('SELECT checksum FROM stages WHERE record_id=? AND stage=?',(rid,stage)).fetchone()==(digest,) for rid,stage,digest in prior_stages))
prior_events=db1.execute('SELECT id,timestamp,record_id,stage,payload FROM events ORDER BY id').fetchall()
check('all_parent_raw_events_reused_without_mutation',prior_events==db2.execute('SELECT id,timestamp,record_id,stage,payload FROM events WHERE id<=? ORDER BY id',(len(prior_events),)).fetchall(),{'parent_events':len(prior_events)})
db1.close();db2.close()
def snap():
    db=sqlite3.connect(f'file:{(root/"state.sqlite").resolve().as_posix()}?mode=ro',uri=True)
    stages=db.execute('SELECT record_id,stage,checksum FROM stages ORDER BY record_id,stage').fetchall();events=db.execute('SELECT count(*) FROM events').fetchone()[0];db.close()
    return {'stages':stages,'events':events,'result':sha(root/'result-inference-only.json'),'telemetry':sha(root/'gpu_telemetry.json')}
before=snap();process=subprocess.run([sys.executable,'scripts/phase16_run.py'],capture_output=True,text=True);after=snap()
check('actual_completed_run_resume_exits',process.returncode==0,process.stdout+process.stderr)
check('resume_no_new_calls_or_checkpoint_or_result_or_telemetry_changes',before==after,{'before_events':before['events'],'after_events':after['events'],'stages':len(before['stages'])})
calls=[];gpu=[]
for path in [root,base/'extraction-v1',base/'minicheck-v1',base/'answer-judge-probe-v1',*sorted((base/'benchmark').glob('*'))]:
    if (path/'events.json').exists():events=read(path/'events.json')
    elif (path/'qualification.json').exists():events=read(path/'qualification.json').get('events',[])
    else:events=[]
    calls.extend(e['raw_model_response'] for e in events if 'raw_model_response' in e)
    if (path/'gpu_telemetry.json').exists():gpu.extend(read(path/'gpu_telemetry.json'))
check('all_recorded_llm_placement_checks_full_gpu',all(c['placement_before']['size_vram']>=c['placement_before']['size'] and c['placement_after']['size_vram']>=c['placement_after']['size'] for c in calls),{'calls':len(calls)})
check('before_after_token_bounds_recorded',all(c['input_token_bound']>=c['usage']['prompt_tokens'] for c in calls))
check('human_review_blank_and_complete',read(base/'human-review-v1/status.json')['actual_human_annotations']==0 and read(base/'human-review-v1/status.json')['claims']==42)
check('pilot_final_lab_still_forbidden',all(read('configs/phase16-development.json')[key] is False for key in ['pilot','final','lab']))
check('dashboard_final_saved_views_pass',read(base/'dashboard-final-validation.json')['passed'])
import xml.etree.ElementTree as ET
suites=ET.parse(base/'final-tests.xml').getroot().findall('testsuite')
test_counts={key:sum(int(s.get(key,0)) for s in suites) for key in ['tests','failures','errors','skipped']}
check('final_gpu_enabled_test_suite_passed',test_counts['tests']==55 and all(test_counts[k]==0 for k in ['failures','errors','skipped']),test_counts)
import importlib.metadata
installed={d.metadata['Name']:d.version for d in importlib.metadata.distributions()}
check('environment_versions_unchanged',installed==read(base/'start/environment-current.json'))
files=sorted({p for folder in ['phase16','critic','generation','gpu','retrieval','pipeline','evaluation','experiments','scripts','tests','dashboard','configs','ingestion','distributed','metrics','docs'] for p in Path(folder).rglob('*') if p.is_file() and p.suffix in {'.py','.yaml','.json','.ps1','.md'} and '__pycache__' not in p.parts})
files+=[Path(p) for p in ['README.md','pyproject.toml','requirements-v2.lock.txt','requirements-v2.txt']]
for p in files:
    if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'),filename=str(p))
check('all_source_python_parses',True)
archive=dest/'source-phase16.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as out:
    for p in files:out.write(p,p.as_posix())
atomic_json(dest/'source-sha256.json',{p.as_posix():sha(p) for p in files})
atomic_json(dest/'validation.json',{'passed':all(c['passed'] for c in checks),'checks':checks,'source_archive_sha256':sha(archive),
 'git_head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'git_dirty':bool(subprocess.check_output(['git','status','--porcelain'],text=True)),
 'gpu_peak_sampled_device_bytes':max(c['gpu_telemetry']['peak_device_used_bytes'] for c in calls),'gpu_sample_errors':[e for stage in gpu for e in stage.get('sample_errors',[])],
 'interpretation':'Local engineering reproducibility only; capability and human validation remain unresolved'})
print(json.dumps({'passed':all(c['passed'] for c in checks),'checks':checks},indent=2));raise SystemExit(0 if all(c['passed'] for c in checks) else 1)
