"""RAGTruth-only controlled development. This process never opens human annotation files."""
from pathlib import Path
import json,sys,time,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase16.data import records,draft
from phase16.verification import verify
from phase16.localization import locate,patch_original,source_deletions
from critic.correction import selective_correction
from generation.generator import StrictOllamaGenerator
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
from experiments.storage import RunStore,atomic_json
from pipeline.schemas import content_hash
from evaluation.answer_metrics import score_answers

if not Path('results/development/phase16/extraction-v1/common-claims-v2.json').exists():
    subprocess.run([sys.executable,'scripts/phase16_common_population.py'],check=True)
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'));rows=records();claims=read('results/development/phase16/extraction-v1/common-claims-v2.json')
root=Path('results/development/phase16/controlled-v2');artifacts={name:read(path) for name,path in {'E4':'configs/model_artifacts/critic.json','E8':'configs/model_candidates/phase16-qwen3.json','E9':'configs/model_candidates/phase16-qwen3.json','independent':'configs/model_candidates/phase16-gemma3.json'}.items()}
code={p.as_posix():content_hash(p.read_text(encoding='utf-8')) for p in Path('phase16').glob('*.py')}
hw=discover();life=ModelLifecycle('cuda:0',hw['gpus'][0]['uuid'])
manifest={'schema_version':'2.0','phase':'phase16-development','run_id':'phase16-controlled-v2','records':[{'id':r['id'],'dataset':'ragtruth','source_id':r['source_id']} for r in rows],
 'configuration':{'public_hash':content_hash(rows),'claims_hash':content_hash(claims),'artifacts':artifacts,'code':code,'context':8192,'independent_pending_context':12288,'output':1024,'seed':17},'hardware':hw,'models':artifacts,
 'reused_from':'results/development/phase16/controlled-v1','reuse_contract':'All completed primary stages and first5 independent judgments copied exactly; first5 evaluator context8192, pending15 context12288; inputs/code/models unchanged; actual per-call settings retained',
 'diagnostic_only':True,'qualification_requirement':'Any critical failure blocks scientific readiness; no mandatory NLI; original E5 only on five historical records'}
if (root/'manifest.json').exists():
    recorded=read(root/'manifest.json')
    if recorded['configuration']!=manifest['configuration'] or recorded['models']!=artifacts:
        raise ValueError('Resume input, code, model or configuration mismatch')
    if recorded['hardware']['gpus'][0]['uuid']!=hw['gpus'][0]['uuid']:
        raise ValueError('Resume GPU identity mismatch')
    # Dynamic available RAM/VRAM is not part of immutable provenance on resume.
    manifest=recorded
store=RunStore(root,manifest,resume=(root/'manifest.json').exists())
if store.db.execute('SELECT count(*) FROM stages').fetchone()[0]==0:
    import sqlite3
    parent=Path(manifest['reused_from']);prior=read(parent/'manifest.json')
    for key in ['public_hash','claims_hash','artifacts','code','context','output','seed']:
        if prior['configuration'][key]!=manifest['configuration'][key]:raise ValueError('Prior completed stages not compatible')
    source=sqlite3.connect(f'file:{(parent/"state.sqlite").resolve().as_posix()}?mode=ro',uri=True);source.backup(store.db);source.close()
    atomic_json(root/'gpu_telemetry.json',read(parent/'gpu_telemetry.json'))
    atomic_json(root/'reuse.json',{'parent_manifest_hash':content_hash(prior),'stage_count':store.db.execute('SELECT count(*) FROM stages').fetchone()[0],
        'event_count':store.db.execute('SELECT count(*) FROM events').fetchone()[0],'reason':'Evaluator input8510+output1024 exceeded8192; pending evaluator context12288; no truncation or successful inference repeated'})
    print('Reused completed parent checkpoints without inference',flush=True)
prior_gpu=read(root/'gpu_telemetry.json') if (root/'gpu_telemetry.json').exists() else []
old={r['id']:r for r in read('results/development/phase15/comparison-v2/result.json') if r['dataset']=='ragtruth'}
for stage,mode in [('E4','ordinary'),('E8','ordinary'),('E9','structured'),('independent','ordinary')]:
    pending=[r for r in rows if store.get(r['id'],stage) is None]
    # Historical E4 exact primary judgments are reused on the five original IDs, not rejudged.
    if stage=='E4':
        for r in pending:
            if r['id'] in old:store.put(r['id'],stage,{'judgments':[{k:v for k,v in c['critic'].items()} for c in old[r['id']]['claims']],'reused':True})
        pending=[r for r in pending if r['id'] not in old]
    if pending:
        with life.stage(stage):
            client=StrictOllamaGenerator(artifacts[stage],life,12288 if stage=='independent' else 8192,1024)
            for r in pending:
                start=time.perf_counter();client.audit=lambda response,rid=r['id']:store.event(rid,stage,{'raw_model_response':response})
                js=[verify(client,r['original_prompt'],draft(r).evidence,c,mode,stage=='independent') for c in claims[r['id']]]
                store.put(r['id'],stage,{'judgments':js,'seconds':time.perf_counter()-start,'reused':False});print(stage,r['id'],len(js),flush=True)
        atomic_json(root/'gpu_telemetry.json',prior_gpu+life.events)
pending=[r for r in rows if store.get(r['id'],'E10') is None]
if pending:
    with life.stage('E10_direct_localization'):
        client=StrictOllamaGenerator(artifacts['E8'],life,8192,1024)
        for r in pending:
            client.audit=lambda response,rid=r['id']:store.event(rid,'E10',{'raw_model_response':response})
            store.put(r['id'],'E10',locate(client,r));print('E10',r['id'],flush=True)
    atomic_json(root/'gpu_telemetry.json',prior_gpu+life.events)
output=[]
for r in rows:
    cs=claims[r['id']];branches={'E1':{'answer':r['original_response'],'abstained':False,'actual_present_ids':[c['claim_id'] for c in cs],'ledger':[],'original_claim_ids':[c['claim_id'] for c in cs],'qualified_claim_ids':[]}}
    for name in ['E4','E8','E9']:
        b=selective_correction(cs,store.get(r['id'],name)['judgments']);b['actual_present_ids']=[c['claim_id'] for c in cs if c['text'] in b['answer']];b['qualified_claim_ids']=[];branches[name]=b
    if r['id'] in old:branches['E5']=old[r['id']]['conditions']['E5']
    local=store.get(r['id'],'E10');judgments={j['claim_id']:j for j in store.get(r['id'],'E9')['judgments']}
    # Integrated source-preserving deletion requires both structured bad claim and overlapping direct error prediction.
    accepted=source_deletions(cs,judgments,local['spans'])
    answer,removed,cert=patch_original(r['original_response'],accepted)
    final=answer if answer.strip() else 'I cannot provide a reliable factual answer from the supplied evidence.'
    present=[c['claim_id'] for c in cs if all(not(max(c['start'],a)<min(c['end'],b)) for a,b in removed)]
    branches['E11']={'answer':final,'abstained':not bool(answer.strip()),'actual_present_ids':present,'qualified_claim_ids':[],
      'source_patch_projection':True,'removed_original_spans':removed,'survival_certificates':cert,'new_factual_content':'none added; exact deletion only',
      'partial_claim_ids':[c['claim_id'] for c in cs if c['claim_id'] not in present and any(r['original_response'][i] and not any(a<=i<b for a,b in removed) for i in range(c['start'],c['end']))],
      'ledger':[{'claim_id':c['claim_id'],'action':'retained' if c['claim_id'] in present else 'removed','reason':'Full source-anchor deletion requires every overlapping claim to be structured-bad plus a direct error quote; unresolved content retained'} for c in cs]}
    enriched=[{**c,'critic':next(j for j in store.get(r['id'],'E4')['judgments'] if j['claim_id']==c['claim_id']),
        'independent':next(j for j in store.get(r['id'],'independent')['judgments'] if j['claim_id']==c['claim_id'])} for c in cs]
    output.append({**r,'question':r['original_prompt'],'draft':draft(r).model_dump(mode='json'),'claims':enriched,'conditions':branches,'localization':local,
        'policy_judgments':{name:store.get(r['id'],name) for name in ['E4','E8','E9','independent']},'status':'completed','human_validation':'pending'})
    store.put(r['id'],'decisions',branches)
pending=[r for r in output if store.get(r['id'],'answer_evaluation') is None]
if pending:
    with life.stage('full_task_answer_evaluation'):
        client=StrictOllamaGenerator(artifacts['independent'],life,8192,768)
        for r in pending:
            client.audit=lambda response,rid=r['id']:store.event(rid,'answer_evaluation',{'raw_model_response':response})
            d=draft(r).model_copy(update={'evidence':()});unique={content_hash(b['answer']):b['answer'] for b in r['conditions'].values()}
            try:
                scored=score_answers(client,d,unique,seed=16017);result={n:scored[content_hash(b['answer'])] for n,b in r['conditions'].items()}
            except Exception as e:result={'status':'INVALID','error':str(e)}
            store.put(r['id'],'answer_evaluation',result);print('rubric',r['id'],flush=True)
    atomic_json(root/'gpu_telemetry.json',prior_gpu+life.events)
for r in output:r['answer_evaluation']=store.get(r['id'],'answer_evaluation')
atomic_json(root/'result-inference-only.json',output);atomic_json(root/'events.json',store.errors());store.close()
print('Completed inference-only run; human evaluation remains separate')
