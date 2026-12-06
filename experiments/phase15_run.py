"""Controlled development on exactly the saved ten smoke records; no dataset loading."""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import datetime,timezone
import importlib.metadata
import json
import os
from pathlib import Path
import random
import subprocess
import time
import zipfile
from critic.audited_verification import verify_one
from critic.correction import selective_correction
from critic.development_correction import policy,needs_secondary
from critic.evidence_selection import units,select,selected_evidence,lexical_relevance,aggregate_nli
from critic.nli import NLIVerifier
from evaluation.answer_metrics import score_answers
from evaluation.development_metrics import score,summarize,represented
from evaluation.paired_metrics import span_metrics
from experiments.storage import RunStore,atomic_json
from generation.generator import StrictOllamaGenerator
from generation.source_alignment import localize
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
from pipeline.schemas import Draft,content_hash
from retrieval.reranker import CrossEncoderReranker

SOURCE=Path('results/smoke/paired/smoke-20261206-v2r2')
CONDITIONS=['E1','E4','E4-S','E5','E5-A','E5-B','E5-C']

def load(path): return json.loads(Path(path).read_text(encoding='utf-8'))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--run-dir',type=Path,required=True)
    p.add_argument('--resume',action='store_true')
    p.add_argument('--allow-unqualified-development',action='store_true',help='Explicit diagnostic-only use of models that failed expanded fixtures; never marks them qualified')
    args=p.parse_args()
    root=args.run_dir
    # Explicit saved-record allowlist, never load a raw dataset or reserved manifest outcomes.
    original=load(SOURCE/'result.json')
    allowed={'fiqa_dev_5508','fiqa_dev_4670','fiqa_dev_10061','fiqa_dev_505','fiqa_dev_7838',
             'ragtruth_8655','ragtruth_14078','ragtruth_2968','ragtruth_11702','ragtruth_15043'}
    if {r['id'] for r in original}!=allowed or len(original)!=10: raise ValueError('Not the authorized ten smoke records')
    artifacts={role:load(f'configs/model_artifacts/{role}.json') for role in ['generator','critic','evaluator','extractor','nli','reranker']}
    qualification={role:load(f'results/development/phase15/qualification-{role}-v{2 if role=="extractor" else 3}/qualification.json') for role in ['critic','secondary','evaluator','extractor']}
    for role in ['critic','secondary','evaluator']:
        q=qualification[role]
        if q['artifact']!=artifacts['generator' if role=='secondary' else role]:
            raise ValueError(f'Artifact qualification mismatch: {role}')
        if not q['basic_capability_passed'] and not args.allow_unqualified_development:
            raise ValueError(f'Basic capability or artifact qualification failed: {role}')
    files=[f for folder in ['critic','generation','gpu','retrieval','pipeline','evaluation','experiments'] for f in Path(folder).glob('*.py')]
    hashes={f.as_posix():content_hash(f.read_text(encoding='utf-8-sig')) for f in files}
    hw=discover(); lifecycle=ModelLifecycle('cuda:0',hw['gpus'][0]['uuid'])
    settings={'context':8192,'max_tokens':768,'seed':17,'selection_k':6,'nli_threshold':.8,'threshold_grid':[.5,.6,.7,.8,.9,.95],
              'conditions':CONDITIONS,'source_hash':content_hash(original),'models':artifacts,'code':hashes,
              'diagnostic_only_unqualified_roles':[role for role,q in qualification.items() if not q['basic_capability_passed']],
              'environment':{d.metadata['Name']:d.version for d in importlib.metadata.distributions()},
              'ollama_version':lifecycle.api('/api/version')}
    if args.resume:
        manifest=load(root/'manifest.json')
        if manifest['configuration']!=settings: raise ValueError('Development resume provenance mismatch')
    else:
        manifest={'schema_version':'2.0','run_id':root.name,'phase':'development','created_at':datetime.now(timezone.utc).isoformat(),
            'configuration':settings,'models':artifacts,'hardware':hw,'source_run':str(SOURCE),
            'records':[{'id':r['id'],'dataset':r['dataset'],'source_id':r.get('source_id')} for r in original],
            'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
            'human_annotations':'pending','fixed_reference':'frozen original labels plus separately versioned revised evaluator on same population'}
    store=RunStore(root,manifest,resume=args.resume)
    if not args.resume:
        with zipfile.ZipFile(root/'source.zip','x') as archive:
            for path in files: archive.write(path,path.as_posix())
        atomic_json(root/'qualification.json',qualification)
    failed={}
    drafts={r['id']:Draft.model_validate(r['draft']) for r in original}
    for r in original:
        store.put(r['id'],'dataset',r['dataset_record']); store.put(r['id'],'draft',{'draft':r['draft']})
        store.put(r['id'],'atomic',{'claims':r['claims']})
    def checkpoint(r,stage,operation):
        if store.get(r['id'],stage) is not None: return
        start=time.perf_counter()
        try:
            result=operation(r)
            store.put(r['id'],stage,result)
            store.event(r['id'],stage,{'status':'completed','latency_seconds':time.perf_counter()-start})
        except Exception as exc:
            failed[(r['id'],stage)]=str(exc)
            store.event(r['id'],stage,{'status':'error','error_type':type(exc).__name__,'error':str(exc)})
        print(stage,r['id'],'error' if (r['id'],stage) in failed else 'completed',flush=True)
    def llm_stage(role,stage,operation,max_tokens=768):
        pending=[r for r in original if store.get(r['id'],stage) is None]
        if not pending: return
        with lifecycle.stage(stage):
            client=StrictOllamaGenerator(artifacts[role],lifecycle,8192,max_tokens=max_tokens)
            store.event('__run__',stage,{'model_warmup':client.warm_result})
            def apply(r):
                client.audit=lambda response:store.event(r['id'],stage,{'raw_model_response':response})
                return operation(r,client)
            for r in pending: checkpoint(r,stage,apply)
        atomic_json(root/'gpu_telemetry.json',lifecycle.events)
    if any(store.get(r['id'],'selection') is None for r in original):
        with lifecycle.stage('claim_evidence_selection'):
            reranker=CrossEncoderReranker()
            try:
                def selection(r):
                    pool=units(r['draft']['evidence'])
                    return {'claims':{c['claim_id']:select(c,pool,reranker) for c in r['claims']},'pool':pool,
                            'truncation_events':reranker.truncation_events,'retries':reranker.retries}
                for r in original: checkpoint(r,'selection',selection)
            finally: reranker.close()
        atomic_json(root/'gpu_telemetry.json',lifecycle.events)
    if any(store.get(r['id'],'audited_nli') is None for r in original):
        with lifecycle.stage('audited_nli'):
            nli=NLIVerifier()
            try:
                def nli_record(r):
                    output={}
                    for claim in r['claims']:
                        chosen=store.get(r['id'],'selection')['claims'][claim['claim_id']]['units']
                        scored=[]
                        for unit in chosen:
                            value=nli.predict(claim['text'],[unit])
                            scored.append({**value,'unit_id':unit['chunk_id'],'parent_id':unit['parent_id'],'text':unit['text'],
                                'start':unit['start'],'end':unit['end'],'reranker_score':unit['reranker_score'],
                                'lexical_relevance':lexical_relevance(claim['text'],unit['text']),'cited':unit['parent_id'] in claim.get('citations',[])})
                        joint={**nli.predict(claim['text'],chosen[:3]),'unit_id':'joint_top3','reranker_score':1,'lexical_relevance':1}
                        aggregates={method:aggregate_nli(scored,method=method,joint=joint) for method in ['relevant_any','weighted','citation_guided','joint']}
                        sensitivity={str(t):aggregate_nli(scored,threshold=t) for t in settings['threshold_grid']}
                        output[claim['claim_id']]={'units':scored,'joint':joint,'aggregates':aggregates,'sensitivity':sensitivity}
                    return output
                for r in original: checkpoint(r,'audited_nli',nli_record)
            finally: nli.close()
        atomic_json(root/'gpu_telemetry.json',lifecycle.events)
    def selected_review(r,client):
        return {c['claim_id']:verify_one(client,r['question'],selected_evidence(store.get(r['id'],'selection')['claims'][c['claim_id']]),c) for c in r['claims']}
    llm_stage('critic','selected_critic',selected_review)
    llm_stage('critic','localization',lambda r,client:{c['claim_id']:localize(client,drafts[r['id']],c) for c in r['claims']},max_tokens=512)
    def secondary_review(r,client):
        nli=store.get(r['id'],'audited_nli')
        return {c['claim_id']:verify_one(client,r['question'],drafts[r['id']].evidence,c) for c in r['claims']
                if needs_secondary(c['critic'],nli[c['claim_id']]['aggregates']['relevant_any'])}
    llm_stage('generator','secondary',secondary_review)
    def correction(r):
        claims=r['claims']; primary=[c['critic'] for c in claims]
        nli={cid:v['aggregates']['relevant_any'] for cid,v in store.get(r['id'],'audited_nli').items()}
        output={'E1':r['conditions']['E1'],'E5':r['conditions']['E5']}
        for condition in ['E4','E5-A','E5-B','E5-C']:
            output[condition]=policy(claims,primary,nli,store.get(r['id'],'secondary'),condition)
        output['E4-S']=selective_correction(claims,list(store.get(r['id'],'selected_critic').values()))
        for name,branch in output.items():
            branch['draft_hash']=r['draft']['text_hash']; branch['initial_evidence_hash']=r['draft']['evidence_hash']
            branch['original_claim_ids']=[c['claim_id'] for c in claims]
            branch['qualified_claim_ids']=branch.get('qualified_claim_ids',[])
            branch['actual_present_ids']=represented(claims,branch['answer'],branch.get('render_spans'),baseline=name=='E1')
        return output
    for r in original: checkpoint(r,'correction_decisions',correction)
    # Same full original evidence and claim population for ALL independent judgments.
    llm_stage('evaluator','independent',lambda r,client:{c['claim_id']:verify_one(client,r['question'],drafts[r['id']].evidence,c,True) for c in r['claims']})
    def answer_evaluation(r,client):
        branches=store.get(r['id'],'correction_decisions')
        # Score each distinct final answer once so identical answers cannot receive condition-specific ratings.
        unique={content_hash(b['answer']):b['answer'] for b in branches.values()}
        ordered=list(unique.items()); random.Random(17+int(content_hash(r['id'])[:8],16)).shuffle(ordered)
        scored=score_answers(client,drafts[r['id']],dict(ordered),seed=17+int(content_hash(r['id'])[-8:],16))
        return {condition:scored[content_hash(b['answer'])] for condition,b in branches.items()}
    llm_stage('evaluator','answer_evaluation',answer_evaluation)
    output=[]
    for original_row in original:
        r=json.loads(json.dumps(original_row)); rid=r['id']
        branches=store.get(rid,'correction_decisions') or {}
        reference=store.get(rid,'independent') or {}
        r['conditions']=json.loads(json.dumps(branches))
        r['historical_conditions']=original_row['conditions']
        r['historical_reference']=[c['independent'] for c in original_row['claims']]
        r['development_reference']=list(reference.values())
        for condition,branch in r['conditions'].items():
            branch['historical_reference_metrics']=score(r['claims'],r['historical_reference'],branch['actual_present_ids'],branch['qualified_claim_ids'])
            branch['metrics']=score(r['claims'],r['development_reference'],branch['actual_present_ids'],branch['qualified_claim_ids']) if len(reference)==len(r['claims']) else branch['historical_reference_metrics']
        for claim in r['claims']:
            cid=claim['claim_id']
            claim['historical_independent']=claim['independent']
            claim['independent']=reference.get(cid)
            claim['audited_nli']=(store.get(rid,'audited_nli') or {}).get(cid)
            claim['selected_critic']=(store.get(rid,'selected_critic') or {}).get(cid)
            claim['secondary']=(store.get(rid,'secondary') or {}).get(cid)
            claim['localization']=(store.get(rid,'localization') or {}).get(cid)
        r['answer_evaluation']=store.get(rid,'answer_evaluation')
        r['errors']=[e for e in store.errors(rid) if e.get('status')=='error']
        r['status']='error' if r['errors'] else 'completed_with_verification_failures' if any(j['verdict']=='INVALID' for j in reference.values()) else 'completed'
        r['schema_version']='2.0'; r['development']=True
        r['detection_variants']={}
        if r['dataset']=='ragtruth':
            for label in ['original','selected']:
                judged=[c for c in r['claims'] if (c['critic'] if label=='original' else c['selected_critic'])['verdict'] in {'UNSUPPORTED','CONTRADICTED'}]
                for alignment in ['sentence','localized']:
                    spans=[(c['start'],c['end']) if alignment=='sentence' else (c['localization']['start'],c['localization']['end']) for c in judged]
                    r['detection_variants'][label+'_'+alignment]={'metrics':span_metrics(r['draft']['text'],r['dataset_record']['annotations'],spans),'predicted_spans':spans}
        output.append(r)
    atomic_json(root/'result.json',output)
    atomic_json(root/'summary-v3.json',summarize(output))
    historical=json.loads(json.dumps(output))
    for row in historical:
        for branch in row['conditions'].values(): branch['metrics']=branch['historical_reference_metrics']
    atomic_json(root/'summary-frozen-reference.json',summarize(historical))
    atomic_json(root/'events.json',store.errors())
    for dataset in ['fiqa','ragtruth']:
        atomic_json(root/dataset/'queries.json',[r for r in output if r['dataset']==dataset])
    store.close()
    print(json.dumps({'status':dict(Counter(r['status'] for r in output)),'summary':str(root/'summary-v3.json')},indent=2))

if __name__=='__main__': main()
