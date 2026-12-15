"""Final integrity, numeric reconstruction, isolated export checks and no-call resumes."""
from pathlib import Path
from collections import Counter
import subprocess,sys,sqlite3,json,hashlib,xml.etree.ElementTree as ET,os,ast
from .data import ROOT,read,sha
from .runner import code_inventory
from .aggregate import binary_metrics
from experiments.storage import atomic_json
from pipeline.schemas import content_hash
def snapshot(root):
    db=sqlite3.connect(f'file:{(root/"state.sqlite").resolve().as_posix()}?mode=ro',uri=True)
    stages=db.execute('SELECT record_id,stage,checksum FROM stages ORDER BY record_id,stage').fetchall();events=db.execute('SELECT id,timestamp,record_id,stage,payload FROM events ORDER BY id').fetchall();db.close()
    return {'stages':stages,'events':events,'files':{n:sha(root/n) for n in ['result-inference-only.json','events.json','gpu_telemetry.json']}}
def validate():
    checks=[]
    def check(name,value,details=None):checks.append({'name':name,'passed':bool(value),'details':details})
    old=read('results/development/phase17/start/starting-state.json')
    for name in ['prior187_sha256','phase16_artifact_sha256']:
        changed=[p for p,h in old[name].items() if not Path(p).exists() or sha(p)!=h];check(name,not changed,{'files':len(old[name]),'changed':changed})
    phase17=read('results/development/phase17/validation/artifacts-sha256.json');changed=[p for p,h in phase17.items() if not Path(p).exists() or sha(p)!=h]
    check('all_phase17_artifacts_preserved',not changed,{'files':len(phase17),'changed':changed})
    backup=read('submission_history/checkpoint.json');check('complete_verified_recovery_checkpoint_recorded',backup['files']>46000 and Path(backup['archive']).stat().st_size>16_000_000_000,{'files':backup['files'],'sha256':backup['archive_sha256'],'verification':backup['verification']})
    protocol=read(ROOT/'protocol.json');current=code_inventory();calls=[];run_counts={};numeric=[]
    if (ROOT/'checkpoint-io/change.json').exists():
        io=read(ROOT/'checkpoint-io/change.json')
        check('checkpoint_IO_recovery_is_documented_and_tested',sha('experiments/storage.py')==io['after_sha256'] and io['tests_passed']==7 and io['frozen_metric_and_model_code_unchanged'])
    if (ROOT/'resume-metric-freeze.json').exists():
        frozen=read(ROOT/'resume-metric-freeze.json')['sha256']
        check('resumed_metric_definitions_unchanged',all(sha(p)==h for p,h in frozen.items()),{'files':len(frozen)})
    for audit_name,run_path in [('resume-audit-20261207.json','ragtruth/final'),('resume-audit-aggrefact-test.json','llm-aggrefact/test')]:
        if not (ROOT/audit_name).exists():continue
        audit=read(ROOT/audit_name);p=ROOT/'runs'/run_path/'state.sqlite'
        db=sqlite3.connect(f'file:{p.resolve().as_posix()}?mode=ro',uri=True)
        prior=all(db.execute('SELECT checksum FROM stages WHERE record_id=? AND stage=?',(rid,stage)).fetchone()==(h,) for rid,stage,h in audit['stages_before'])
        events=db.execute('SELECT id,timestamp,record_id,stage,payload FROM events ORDER BY id LIMIT ?',(audit['event_count_before'],)).fetchall();db.close()
        event_hash=hashlib.sha256(json.dumps(events,ensure_ascii=False).encode()).hexdigest()
        check(run_path+'_interrupted_prior_stages_and_raw_events_preserved',prior and event_hash==audit['events_sha256_before'],{'stages':len(audit['stages_before']),'events':len(events)})
    for ds,pop,n in [('ragtruth','pilot',15),('ragtruth','final',100),('llm-aggrefact','development',50),('llm-aggrefact','test',300)]:
        root=ROOT/'runs'/ds/pop;rows=read(root/'result-inference-only.json');manifest=read(root/'manifest.json');run_counts[ds+'/'+pop]=len(rows)
        check(ds+'/'+pop+'_frozen_coverage',len(rows)==n and manifest['code']==current and manifest['protocol_sha256']==sha(ROOT/'protocol.json'))
        expected={'E8','E9','MiniCheck'}|({'reference'} if ds=='ragtruth' else set())
        check(ds+'/'+pop+'_all_methods_same_records',all(expected<=set(r['predictions']) and all(len(r['predictions'][m])==len(r['claims']) for m in expected) for r in rows))
        specialist=[v for r in rows for v in r['predictions']['MiniCheck']]
        completed_specialist=[v for v in specialist if v.get('status')=='completed']
        check(ds+'/'+pop+'_MiniCheck_CUDA_and_window_budget',all(v.get('parameters_cuda') and v.get('buffers_cuda') and all(w['input_tokens']<=2048 for w in v['windows']) for v in completed_specialist),{'pairs':len(specialist),'completed':len(completed_specialist),'invalid':len(specialist)-len(completed_specialist)})
        if ds=='llm-aggrefact':check(pop+'_supplied_claim_no_extraction',all(len(r['claims'])==1 and r['claims'][0]['text']==r['claim'] and r['extraction']['status']=='not_applicable_official_supplied_claim' and 'reference' not in r['predictions'] for r in rows))
        raw=[e['raw_model_response'] for e in read(root/'events.json') if 'raw_model_response' in e];calls.extend(raw)
        check(ds+'/'+pop+'_fullGPU',all(c['placement_before']['size_vram']>=c['placement_before']['size'] and c['placement_after']['size_vram']>=c['placement_after']['size'] for c in raw),{'calls':len(raw)})
        check(ds+'/'+pop+'_no_silent_truncation',all(c['input_token_bound']>=c['usage']['prompt_tokens'] and c['input_token_bound']+c['request']['options']['num_predict']<=c['context'] for c in raw))
        exposure=[]
        for c in raw:
            for message in c['request']['messages']:
                if message['role']!='user':continue
                try:payload=json.loads(message['content'])
                except (ValueError,TypeError):continue
                if isinstance(payload,dict) and {'annotations','label','official_support_label','reference','primary_verdict','correction_action'}&payload.keys():exposure.append('unexpected top-level reference field')
        check(ds+'/'+pop+'_gold_payload_isolation',not exposure)
        db=sqlite3.connect(f'file:{(root/"state.sqlite").resolve().as_posix()}?mode=ro',uri=True)
        valid=all(content_hash(json.loads(p))==h for p,h in db.execute('SELECT payload,checksum FROM stages'));db.close();check(ds+'/'+pop+'_transaction_checksums',valid)
        before=snapshot(root)
        command=[sys.executable,'-X','utf8','main.py','evaluate','--dataset',ds,'--population',pop,'--method','all']
        result=subprocess.run(command,capture_output=True,text=True,encoding='utf-8');after=snapshot(root)
        check(ds+'/'+pop+'_actual_no_call_resume',result.returncode==0 and before==after,{'returncode':result.returncode,'stage_count':len(before['stages']),'event_count':len(before['events']),'stdout':result.stdout,'stderr':result.stderr})
        evaluated=read(ROOT/'evaluations'/ds/pop/'result.json');analysis=read(ROOT/'evaluations'/ds/pop/'analysis.json')
        if ds=='llm-aggrefact':
            for method in ['E8','E9','MiniCheck']:
                m=binary_metrics([r for r in evaluated if r['method']==method]);numeric.append(m==analysis['methods'][method]['micro'])
        else:
            for method in ['E1','E8','E9','MiniCheck']:
                cm=Counter()
                for r in evaluated:
                    ref={v['claim_id']:v['verdict'] for v in r['development_reference']};b=r['conditions'][method]
                    actual={c['claim_id'] for c in r['claims'] if (r['original_response'][c['start']:c['end']]==c['original_text'] if method=='E1' else c['text'] in b['answer'])}
                    if actual!=set(b['actual_present_ids']):numeric.append(False)
                    for c in r['claims']:
                        label=ref[c['claim_id']]
                        if label not in {'SUPPORTED','UNSUPPORTED','CONTRADICTED'}:continue
                        kept=c['claim_id'] in actual;cm['tn' if label=='SUPPORTED' and kept else 'fp' if label=='SUPPORTED' else 'fn' if kept else 'tp']+=1
                target=analysis['All']['correction']['datasets']['ragtruth']['conditions'][method]['confusion_evaluable'];numeric.append(all(cm[k]==target.get(k,0) for k in ['tp','fp','fn','tn']))
    check('all_final_metrics_reconstruct_from_raw_presence_or_official_labels',all(numeric))
    check('all_new_calls_fullGPU',all(c['placement_before']['size_vram']>=c['placement_before']['size'] and c['placement_after']['size_vram']>=c['placement_after']['size'] for c in calls),{'calls':len(calls)})
    for ds in ['ragtruth','llm-aggrefact']:
        values=read(ROOT/'datasets'/ds/'public.json');groups={pop:{r['source_id'] for r in values if r['population']==pop} for pop in {r['population'] for r in values}}
        g=list(groups.values());check(ds+'_source_group_separation',not (g[0]&g[1]))
        if ds=='ragtruth':
            splits={pop:dict(Counter(r['split'] for r in values if r['population']==pop)) for pop in ['pilot','final']}
            check('RAGTruth_official_train_pilot_test_heldout',splits=={'pilot':{'train':15},'final':{'test':100}},splits)
    aggmanifest=read(ROOT/'datasets/llm-aggrefact/manifest.json')
    check('AggreFact_RAGTruth_excluded',all('ragtruth' not in r['constituent'].casefold() for r in aggmanifest['records']))
    for pop,count in [('development',25),('test',150)]:check('AggreFact_'+pop+'_balanced',Counter(r['official_label_for_sampling'] for r in aggmanifest['records'] if r['population']==pop)=={0:count,1:count})
    check('no_fabricated_human_labels',not (Path('results/development/phase17/human-import-status.json').exists()) and read('results/development/phase17/human-v1/status.json')['genuine_annotations']==0)
    check('simple_manuscript_and_figures_exist',Path('docs/FINAL_METHOD_AND_METRICS.pdf').read_bytes().startswith(b'%PDF') and len(list((ROOT/'figures').glob('*.svg')))>=9)
    check('paper_numbers_from_saved_tables',read(ROOT/'paper-provenance.json')['table_sha256']==sha(ROOT/'paper-tables.json'))
    source=Path('submission/CriticRAG');violations=[]
    for p in source.rglob('*'):
        if p.is_file() and p.name in {'.env','token','stored_tokens'}:violations.append(str(p))
        if p.is_file() and p.suffix in {'.safetensors','.bin','.gguf'}:violations.append(str(p))
    check('submission_excludes_weights_credentials_and_private_runtime',not violations,violations)
    # Test the clean export with an isolated process and prove imports come from it.
    code="from pathlib import Path; import sys; root=Path.cwd(); sys.path.insert(0,str(root/'src')); sys.path.insert(0,str(root)); import criticrag.runner,criticrag.aggregate,critic.verification,phase16.evaluation,experiments.storage; names=['criticrag.runner','criticrag.aggregate','critic.verification','phase16.evaluation','experiments.storage']; assert all(Path(sys.modules[n].__file__).resolve().is_relative_to(root) for n in names); print('All critical imports resolve inside clean export')"
    result=subprocess.run([sys.executable,'-X','utf8','-c',code],cwd=source,capture_output=True,text=True,encoding='utf-8');check('clean_export_import_origins',result.returncode==0,result.stdout+result.stderr)
    # Resume the copied completed pilot; mutable GPU free memory is not provenance.
    copied=source/ROOT/'runs/ragtruth/pilot';before=snapshot(copied)
    result=subprocess.run([sys.executable,'-X','utf8','main.py','evaluate','--dataset','ragtruth','--population','pilot','--method','all'],cwd=source,capture_output=True,text=True,encoding='utf-8')
    check('clean_export_actual_completed_resume',result.returncode==0 and before==snapshot(copied),{'returncode':result.returncode,'output':result.stdout+result.stderr})
    tests=ET.parse(ROOT/'essential-tests.xml').getroot().findall('testsuite');tc={k:sum(int(s.get(k,0)) for s in tests) for k in ['tests','failures','errors','skipped']}
    check('clean_essential_tests_pass',tc['tests']>20 and tc['failures']==tc['errors']==0,tc)
    check('six_dashboard_pages_all_available_populations',read(ROOT/'dashboard-validation.json')['passed'],{'checks':len(read(ROOT/'dashboard-validation.json')['checks'])})
    check('lab_remains_unauthorized',protocol['laboratory_authorized'] is False)
    # A direct credential scan reports file paths only, never matching material.
    import re
    flagged=[]
    for p in source.rglob('*'):
        if p.is_file() and p.suffix in {'.py','.json','.md','.toml','.txt'}:
            if re.search(rb'(?:hf_|sk-)[A-Za-z0-9]{30,}',p.read_bytes()):flagged.append(str(p))
    check('no_provider_credential_strings_in_submission',not flagged,flagged)
    result={'passed':all(c['passed'] for c in checks),'checks':checks,'record_counts':run_counts,'new_model_calls':len(calls),
      'scientific_readiness':False,'interpretation':'Local engineering and completed-checkpoint reproducibility only; no clean-host or scientific validation claim'}
    atomic_json(ROOT/'validation.json',result);print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[c for c in checks if not c['passed']]},indent=2))
    if not result['passed']:raise SystemExit(1)
    return result
