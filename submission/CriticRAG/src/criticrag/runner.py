"""Shared transactional benchmark executor; never loads reference-label files."""
from pathlib import Path
import time,json
from .data import ROOT,read,sha,save,load_public
from .runtime import MiniCheck
from pipeline.schemas import Draft,Evidence,content_hash
from pipeline.spans import source_spans
from generation.audited_extraction import audited_atomic_claims
from generation.generator import StrictOllamaGenerator
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
from gpu.policy import GPUExecutionError
from experiments.storage import RunStore,atomic_json
from critic.audited_verification import verify_one
from phase16.verification import verify as structured_verify
from critic.correction import selective_correction

def make_draft(r):
    return Draft(dataset=r['dataset'],record_id=r['id'],question=r['original_prompt'],text=r.get('original_response',r.get('claim','')),
      evidence=tuple(Evidence(**e) for e in r['evidence']),generator_config_hash='official-original-response',prompt_version='frozen-submission-v1')
def fallback(r,reason):
    d=make_draft(r)
    return {'claims':[{'claim_id':'C-'+content_hash([r['id'],s['start'],s['end'],'fallback-source-v1'])[:24],'answer_id':d.draft_id,
      'text':s['text'],'original_text':s['text'],'start':s['start'],'end':s['end'],'source_sentence':s['text'],'citations':[],'claim_type':'source_sentence_fallback_not_validated_atomic',
      'extraction_model':'deterministic-source-only','extraction_prompt_version':'phase16-failed-extraction-fallback-v1'} for s in source_spans(r['original_response'])],
      'status':'fallback','reason':reason,'semantic_atomicity':'unvalidated original sentence fallback, not silent exclusion'}
def code_inventory():
    paths=[Path(__file__),Path(__file__).with_name('runtime.py'),Path(__file__).with_name('data.py')]
    paths += [Path(p) for p in ['generation/audited_extraction.py','generation/claim_extractor.py','generation/generator.py','generation/token_budget.py','critic/audited_verification.py','critic/correction.py','critic/verification.py','phase16/verification.py','pipeline/schemas.py','pipeline/spans.py','gpu/lifecycle.py','gpu/policy.py']]
    # Submission export keeps these immutable shared packages under src/.
    paths=[p if p.exists() else Path('src')/p for p in paths]
    result={}
    for index,p in enumerate(paths):
        logical=['criticrag/runner.py','criticrag/runtime.py','criticrag/data.py'][index] if index<3 else str(p).replace('src\\','').replace('src/','').replace('\\','/')
        result[logical]=sha(p)
    return result
def execute(dataset,population,method='all'):
    allrows=load_public(dataset);rows=[r for r in allrows if r['population']==population]
    if not rows:raise ValueError('No frozen records in population')
    protocol=read(ROOT/'protocol.json');models=protocol['models'];config=protocol['configuration'];hardware=discover()
    root=ROOT/'runs'/dataset/population
    manifest={'schema_version':'2.0','run_id':dataset+'-'+population+'-exploratory-v1','phase':'exploratory-'+population,'dataset':dataset,'records':[{'id':r['id'],'dataset':dataset,'source_id':r['source_id']} for r in rows],
      'protocol_sha256':sha(ROOT/'protocol.json'),'public_hash':content_hash(rows),'models':models,'configuration':config,'code':code_inventory(),
      'hardware_uuid':hardware['gpus'][0]['uuid'],'hardware':hardware,'label_isolation':'Inference loads only strict public schema; original human spans and official labels loaded only in aggregation'}
    if (root/'manifest.json').exists():
        old=read(root/'manifest.json')
        for key in ['protocol_sha256','public_hash','models','configuration','code','hardware_uuid']:
            if old[key]!=manifest[key]:raise ValueError('Frozen resume incompatibility:'+key)
        manifest=old
    store=RunStore(root,manifest,resume=(root/'manifest.json').exists());life=ModelLifecycle('cuda:0',hardware['gpus'][0]['uuid'])
    oldgpu=read(root/'gpu_telemetry.json') if (root/'gpu_telemetry.json').exists() else []
    def persist(full=False):
        if full:
            atomic_json(root/'events.json',store.errors());atomic_json(root/'gpu_telemetry.json',oldgpu+life.events)
        atomic_json(root/'progress.json',{'dataset':dataset,'population':population,'method':method,'last_checkpoint':store.db.execute('SELECT record_id,stage FROM stages ORDER BY rowid DESC LIMIT1'.replace('LIMIT1','LIMIT 1')).fetchone(),'stages':store.db.execute('SELECT stage,count(*) FROM stages GROUP BY stage').fetchall(),'resume':'python main.py evaluate --dataset '+dataset+' --population '+population+' --method '+method})
    try:
        if dataset=='ragtruth':
            pending=[r for r in rows if store.get(r['id'],'extraction') is None]
            if pending:
                with life.stage('atomic_extraction'):
                    client=StrictOllamaGenerator(models['extractor'],life,config['extractor_context'],config['extractor_output'])
                    for r in pending:
                        client.audit=lambda response,k=r['id']:store.event(k,'extraction',{'raw_model_response':response})
                        started=time.perf_counter()
                        try:
                            cs,meta=audited_atomic_claims(make_draft(r),client)
                            result={'claims':cs,'metadata':meta,'status':'completed'} if cs else fallback(r,'Empty atomic extraction')
                        except GPUExecutionError as e:
                            if 'CONTEXT_BUDGET' not in str(e):raise
                            result=fallback(r,str(e))
                        except ValueError as e:result=fallback(r,str(e))
                        store.put(r['id'],'extraction',{**result,'seconds':time.perf_counter()-started});persist();print('extraction',r['id'],len(result['claims']),flush=True)
                persist(True)
        else:
            for r in rows:
                if store.get(r['id'],'extraction') is None:store.put(r['id'],'extraction',{'claims':[{'claim_id':r['id'],'text':r['claim']}],'status':'not_applicable_official_supplied_claim'})
        selected=['E8','E9','reference','MiniCheck'] if method=='all' and dataset=='ragtruth' else ['E8','E9','MiniCheck'] if method=='all' else [method]
        for stage in selected:
            if stage=='reference' and dataset!='ragtruth':raise ValueError('No replacement labels allowed for LLM-AggreFact')
            jobs=[(r,c) for r in rows for c in store.get(r['id'],'extraction')['claims'] if store.get(c['claim_id'],stage) is None]
            if not jobs:continue
            with life.stage(stage):
                if stage=='MiniCheck':client=MiniCheck(models['MiniCheck'])
                else:client=StrictOllamaGenerator(models[stage],life,config['reference_context'] if stage=='reference' else config['verifier_context'],config['reference_output'] if stage=='reference' else config['verifier_output'])
                for r,c in jobs:
                    started=time.perf_counter()
                    if stage=='MiniCheck':result=client.assess('\n\n'.join(e['text'] for e in r['evidence']),c['text'])
                    else:
                        client.audit=lambda response,k=c['claim_id']:store.event(k,stage,{'raw_model_response':response})
                        try:
                            evidence=make_draft(r).evidence
                            result=structured_verify(client,r['original_prompt'],evidence,c,'structured') if stage=='E9' else verify_one(client,r['original_prompt'],evidence,c,stage=='reference')
                        except GPUExecutionError as e:
                            if 'CONTEXT_BUDGET' not in str(e):raise
                            result={'claim_id':c['claim_id'],'verdict':'INVALID','rationale':str(e),'supporting':[],'conflicting':[],'technical_failure':'CONTEXT_BUDGET','attempts':0}
                    store.put(c['claim_id'],stage,{**result,'seconds':time.perf_counter()-started});persist();print(stage,r['id'],c['claim_id'],flush=True)
                if stage=='MiniCheck':client.close()
            persist(True)
        output=[]
        for r in rows:
            cs=store.get(r['id'],'extraction')['claims'];predictions={}
            for stage in ['E8','E9','MiniCheck','reference']:
                values=[store.get(c['claim_id'],stage) for c in cs]
                if all(v is not None for v in values):predictions[stage]=values
            result={**r,'claims':cs,'extraction':store.get(r['id'],'extraction'),'predictions':predictions,'conditions':{}}
            if dataset=='ragtruth':
                result['conditions']['E1']={'answer':r['original_response'],'actual_present_ids':[c['claim_id'] for c in cs],'qualified_claim_ids':[],'ledger':[],'abstained':False}
                for stage,values in predictions.items():
                    if stage=='reference':continue
                    js=values if stage!='MiniCheck' else [{'claim_id':c['claim_id'],'verdict':'SUPPORTED' if v['supported'] is True else 'UNSUPPORTED' if v['supported'] is False else 'INVALID'} for c,v in zip(cs,values)]
                    b=selective_correction(cs,js);b.update(actual_present_ids=[c['claim_id'] for c in cs if c['text'] in b['answer']],qualified_claim_ids=[]);result['conditions'][stage]=b
            output.append(result)
        atomic_json(root/'result-inference-only.json',output);persist(True)
    finally:
        persist(True);store.close()
    return root
