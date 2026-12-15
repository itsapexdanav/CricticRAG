"""Actual no-call resume, artifact preservation and final engineering invariants."""
from pathlib import Path
import sys,sqlite3,subprocess,ast,zipfile,importlib.metadata,xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import *
from experiments.storage import atomic_json
from phase17.mechanisms import explicit_conflict
from metrics.phase15 import score
from gpu.discovery import discover
dest=BASE/'validation';dest.mkdir(exist_ok=True);checks=[]
def check(name,value,details=None):checks.append({'name':name,'passed':bool(value),'details':details})
start=read(BASE/'start/starting-state.json')
hardware=discover();atomic_json(dest/'hardware-closeout.json',hardware)
prior_hardware=read(OLD/'controlled-v2/manifest.json')['hardware']
check('same_verified_local_GPU_at_closeout',hardware['gpus'][0]['uuid']==prior_hardware['gpus'][0]['uuid'],{'current':hardware['gpus'][0],'recording':'Current discovery plus per-stage fullCUDA placement/telemetry; initial physical host is the verified Phase1.6 host'})
for name in ['prior187_sha256','phase16_artifact_sha256']:
    changed=[p for p,h in start[name].items() if not Path(p).exists() or sha(p)!=h]
    check(name+'_unchanged',not changed,{'files':len(start[name]),'changed':changed})
rs=read(BASE/'comparison-v1/result.json');prior=rows();lookup={r['id']:r for r in prior}
check('same20_records_186_claims',len(rs)==20 and sum(len(r['claims']) for r in rs)==186 and all([(c['claim_id'],c['text'],c['start'],c['end']) for c in r['claims']]==[(c['claim_id'],c['text'],c['start'],c['end']) for c in lookup[r['id']]['claims']] for r in rs))
check('all205_branches_and_E5_only5',sum(len(r['conditions']) for r in rs)==205 and sum('E5' in r['conditions'] for r in rs)==5)
problems=[];structural=[]
for r in rs:
    for name,b in r['conditions'].items():
        if b.get('source_patch_projection'):
            present=[c['claim_id'] for c in r['claims'] if not any(max(c['start'],a)<min(c['end'],z) for a,z in b['removed_original_spans'])]
            for cert in b['survival_certificates']:
                if b['answer'][cert['output_start']:cert['output_end']]!=r['original_response'][cert['original_start']:cert['original_end']]:problems.append([r['id'],name,'source certificate'])
            for c in r['claims']:
                hits=[i for i in range(c['start'],c['end']) if any(a<=i<z for a,z in b['removed_original_spans'])]
                if hits and len(hits)!=c['end']-c['start']:problems.append([r['id'],name,'partial deletion'])
        elif name=='E1':present=[c['claim_id'] for c in r['claims'] if r['original_response'][c['start']:c['end']]==c['original_text']]
        else:
            normal=lambda t:' '.join(t.split())
            present=[c['claim_id'] for c in r['claims'] if normal(c['text']) in normal(b['answer'])]
        if set(present)!=set(b['actual_present_ids']):problems.append([r['id'],name,'actual representation'])
        if score(r['claims'],r['development_reference'],present,b.get('qualified_claim_ids',[]))!=b['metrics']:problems.append([r['id'],name,'metrics'])
        if not b['answer'].strip():problems.append([r['id'],name,'empty answer'])
    for decision in r['conditions']['E12']['ledger']:
        if decision['action']=='REMOVE':
            j=next(j for j in r['policy_judgments']['E8']['judgments'] if j['claim_id']==decision['claim_id'])
            if not explicit_conflict(j,r['evidence']):structural.append([r['id'],decision['claim_id']])
check('actual_outputs_metrics_survivors_and_no_partial_deletion',not problems,problems)
check('selective_removal_requires_traceable_conflict',not structural,structural)
check('old_control_answers_unchanged',all(all(r['conditions'][n]['answer']==lookup[r['id']]['conditions'][n]['answer'] for n in lookup[r['id']]['conditions']) for r in rs))
units_ok=True
e13=read(BASE/'inference-E13-v1/results.json')
for r in rs:
    if r['task_type']!='Summary':continue
    for c in r['claims']:
        units=e13[r['id']+':'+c['claim_id']]['units']
        for e in r['evidence']:
            reconstructed=''.join(u['text'] for u in sorted([u for u in units if u['evidence_id']==e['chunk_id']],key=lambda u:u['start']))
            units_ok &= reconstructed==e['text']
check('E13_preserves_every_source_character_and_all_units',units_ok)
def snapshot(root):
    db=sqlite3.connect(f'file:{(root/"state.sqlite").resolve().as_posix()}?mode=ro',uri=True)
    stages=db.execute('SELECT record_id,stage,checksum FROM stages ORDER BY record_id,stage').fetchall();events=db.execute('SELECT id,timestamp,record_id,stage,payload FROM events ORDER BY id').fetchall();db.close()
    return {'stages':stages,'events':events,'outputs':{p.name:sha(p) for p in root.glob('*.json')}}
commands=[('replay',[sys.executable,'-X','utf8','scripts/phase17_replay.py'],BASE/'replay-v1')]
commands += [(stage,[sys.executable,'-X','utf8','scripts/phase17_infer.py','--stage',stage],BASE/('inference-'+stage+'-v1')) for stage in ['qwen-qualification','gemma-qualification','evaluator','E13']]
commands += [('E16',[sys.executable,'-X','utf8','scripts/phase17_t5.py'],BASE/'inference-E16-v1'),('order',[sys.executable,'-X','utf8','scripts/phase17_order_probe.py'],BASE/'inference-order-v1')]
for stage,command,root in commands:
    before=snapshot(root);proc=subprocess.run(command,capture_output=True,text=True,encoding='utf-8');after=snapshot(root)
    check(stage+'_actual_resume_no_changes',proc.returncode==0 and before==after,{'returncode':proc.returncode,'stages':len(before['stages']),'events':len(before['events']),'output':proc.stdout+proc.stderr})
proc=subprocess.run([sys.executable,'scripts/phase16_run.py'],capture_output=True,text=True)
restored=[]
# SQLite closes may remove empty WAL/shared-memory cache files. Preserve their
# exact archived bytes without replacing any changed database or experiment data.
with zipfile.ZipFile(BASE/'start/phase16-artifacts.zip') as archived:
    for p,h in start['phase16_artifact_sha256'].items():
        if not Path(p).exists() and p.endswith(('-shm','-wal')):
            value=archived.read(p)
            import hashlib
            if hashlib.sha256(value).hexdigest()!=h:raise ValueError('Archived sidecar checksum mismatch')
            Path(p).write_bytes(value);restored.append(p)
changed=[p for p,h in start['phase16_artifact_sha256'].items() if sha(p)!=h]
check('phase16_actual_resume_preserves_all138_artifacts',proc.returncode==0 and not changed,{'returncode':proc.returncode,'changed':changed,'transient_SQLite_sidecars_restored_from_exact_archived_bytes':restored,'output':proc.stdout+proc.stderr})
cost=read(BASE/'cost.json');check('new200_LLM_calls_all_fullGPU',cost['new_llm_calls']==cost['new_full_gpu_llm_calls']==200)
check('specialized234_pairs_all_CUDA',cost['stages']['E16']['pairs']==234 and cost['stages']['E16']['all_parameters_cuda'])
llmcalls=[]
for root in BASE.glob('inference-*-v1'):
    if (root/'events.json').exists():llmcalls.extend(e['raw_model_response'] for e in read(root/'events.json') if 'raw_model_response' in e)
check('all_new_token_bounds_cover_actual_prompts',len(llmcalls)==200 and all(c['input_token_bound']>=c['usage']['prompt_tokens'] and c['input_token_bound']+c['request']['options']['num_predict']<=c['context'] for c in llmcalls))
forms=read(BASE/'human-v1/reviewer-A.json');check('186_blinded_blank_human_claims',len(forms)==186 and all(not i['verdict'] and not i['annotator'] and not i['extraction_fidelity'] and not {'annotations','judgments','reference','model','policy','claim_id','record_id'}&i.keys() for i in forms))
check('101_actual_blank_answer_forms',read(BASE/'answer-human-v1/status.json')['actual_answer_items']==101 and all(not v['annotator'] and not v['factual_consistency'] for v in read(BASE/'answer-human-v1/reviewer-A.json')))
check('independent_fixture_review_honestly_pending',read(BASE/'fixture-review-v1/status-v2.json')['independent_reviews']==0 and not read(BASE/'fixture-review-v1/status-v2.json')['labels_authoritative'])
manifest=start['dataset_manifest'];partitions=[{r['source_id'] for r in manifest[k]} for k in ['development','pilot_reserved_metadata_only','final_reserved_metadata_only']]
check('source_partitions_still_disjoint_no_scaling',not any(partitions[i]&partitions[j] for i in range(3) for j in range(i+1,3)) and all(read('configs/phase16-development.json')[k] is False for k in ['pilot','final','lab']))
dashboard=read(BASE/('dashboard-validation-v3.json' if (BASE/'dashboard-validation-v3.json').exists() else 'dashboard-validation-v2.json'))
check('all84_dashboard_checks_pass',dashboard['passed'] and len(dashboard['checks'])==84)
check('historical_dashboard_passes',read(BASE/'dashboard-historical-validation.json')['passed'])
suites=ET.parse(BASE/('final-tests-v2.xml' if (BASE/'final-tests-v2.xml').exists() else 'final-tests.xml')).getroot().findall('testsuite');counts={k:sum(int(s.get(k,0)) for s in suites) for k in ['tests','failures','errors','skipped']}
check('full_tests_GPU_enabled_passed',counts['tests']>=81 and all(counts[k]==0 for k in ['failures','errors','skipped']),counts)
installed={d.metadata['Name']:d.version for d in importlib.metadata.distributions()};check('dependency_versions_unchanged',installed==start['dependencies'])
proc=subprocess.run([sys.executable,'-m','pip','check'],capture_output=True,text=True);check('pip_check',proc.returncode==0,proc.stdout+proc.stderr)
files=sorted({p for folder in ['phase17','phase16','critic','generation','gpu','retrieval','pipeline','evaluation','experiments','scripts','tests','dashboard','configs','docs','metrics','ingestion','distributed'] for p in Path(folder).rglob('*') if p.is_file() and p.suffix in {'.py','.json','.yaml','.md','.ps1'} and '__pycache__' not in p.parts})
files += [Path(p) for p in ['README.md','pyproject.toml','requirements-v2.txt','requirements-v2.lock.txt']]
for p in files:
    if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'),filename=str(p))
check('all_source_parses',True)
archive=dest/'source-phase17.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for p in files:z.write(p,p.as_posix())
atomic_json(dest/'source-sha256.json',{p.as_posix():sha(p) for p in files})
atomic_json(dest/'validation.json',{'passed':all(c['passed'] for c in checks),'checks':checks,'source_archive_sha256':sha(archive),'git_head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
 'git_dirty':bool(subprocess.check_output(['git','status','--porcelain'],text=True)),'old_source_changes': [p for p,h in start['phase16_source_sha256'].items() if sha(p)!=h],
 'interpretation':'Local source/checkpoint reproducibility, not clean-host installation or stochastic replication; no scientific readiness claim'})
print(__import__('json').dumps({'passed':all(c['passed'] for c in checks),'checks':len(checks),'failures':[c for c in checks if not c['passed']]},indent=2));raise SystemExit(0 if all(c['passed'] for c in checks) else 1)
