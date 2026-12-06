"""Run optional E6 on immutable FiQA drafts from an existing run, never generate anew."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from critic.correction import selective_correction
from critic.nli import NLIVerifier
from critic.verification import verify_claims
from evaluation.independent import evaluate_claims
from evaluation.paired_metrics import paired_claim_metrics
from experiments.run_paired import artifact
from experiments.storage import RunStore, atomic_json
from generation.generator import StrictOllamaGenerator
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
from pipeline.additional_retrieval import expand_evidence
from pipeline.schemas import Draft, Evidence, content_hash
from retrieval.bm25 import BM25
from retrieval.dense_search import DenseSearch
from retrieval.hybrid import hybrid_search


def run_extension(base: Path, output: Path, resume=False):
    original_manifest=json.loads((base/'manifest.json').read_text(encoding='utf-8'))
    if original_manifest['phase']!='smoke':
        raise PermissionError('Only authorized smoke records may be used at the current approval gate')
    records=[r for r in json.loads((base/'result.json').read_text(encoding='utf-8')) if r['dataset']=='fiqa' and r.get('draft') and r.get('claims')]
    if not records:
        raise ValueError('No immutable FiQA draft/claim records available')
    manifest={'schema_version':'2.0','run_id':output.name,'phase':'smoke-extension','condition':'E6','base_run':str(base),
              'base_manifest_hash':content_hash(original_manifest),'records':[{'id':r['id'],'dataset':'fiqa'} for r in records],
              'configuration':original_manifest['configuration'],'models':original_manifest['models']}
    store=RunStore(output,manifest,resume=resume)
    lifecycle=ModelLifecycle('cuda:0',discover()['gpus'][0]['uuid'])
    errors={}
    def process(stage,operation):
        for row in records:
            if row['id'] in errors or store.get(row['id'],stage) is not None:
                continue
            try:
                store.put(row['id'],stage,operation(row))
            except Exception as exc:
                errors[row['id']]=f'{type(exc).__name__}: {exc}'
                store.event(row['id'],stage,{'status':'error','error':errors[row['id']]})
    documents=[]
    root=Path(original_manifest['configuration']['fiqa_root'])
    for line in (root/'corpus.jsonl').read_text(encoding='utf-8').splitlines():
        row=json.loads(line)
        documents.append({'chunk_id':row['_id'],'text':(row.get('title','')+' '+row['text']).strip(),'title':row.get('title','')})
    with lifecycle.stage('E6_targeted_retrieval'):
        bm25=BM25(documents)
        dense=DenseSearch(documents)
        try:
            def expand(row):
                unresolved=[c['claim_id'] for c in row['claims'] if (c.get('decision') or {}).get('action')=='withheld' and (c.get('critic') or {}).get('verdict')!='INVALID']
                return expand_evidence(Draft.model_validate(row['draft']),row['claims'],unresolved,
                    lambda query,k:hybrid_search(query,bm25,dense,documents,k=k,candidate_k=50))
            process('expanded_context',expand)
        finally:
            dense.close()
        del dense,bm25,documents
    def expanded(row):
        return tuple(Evidence.model_validate(e) for e in store.get(row['id'],'expanded_context')['expanded_evidence'])
    with lifecycle.stage('E6_critic'):
        client=StrictOllamaGenerator(artifact('critic'),lifecycle,**original_manifest['configuration']['roles']['critic'])
        def review(row):
            client.audit=lambda response:store.event(row['id'],'critic',{'raw_model_response':response})
            return verify_claims(client,row['question'],expanded(row),row['claims'])
        process('expanded_critic',review)
    with lifecycle.stage('E6_nli'):
        nli=NLIVerifier(threshold=original_manifest['configuration']['nli_threshold'])
        try:
            process('expanded_nli',lambda row:{c['claim_id']:nli.predict(c['text'],[e.model_dump() for e in expanded(row)]) for c in row['claims']})
        finally:
            nli.close()
    with lifecycle.stage('E6_independent_evaluation'):
        client=StrictOllamaGenerator(artifact('evaluator'),lifecycle,**original_manifest['configuration']['roles']['evaluator'])
        def evaluate(row):
            client.audit=lambda response:store.event(row['id'],'independent',{'raw_model_response':response})
            draft=Draft.model_validate(row['draft'])
            original=evaluate_claims(client,draft,row['claims'])
            expanded_draft=Draft(dataset=draft.dataset,record_id=draft.record_id,question=draft.question,text=draft.text,
                                 evidence=expanded(row),generator_config_hash=draft.generator_config_hash,prompt_version=draft.prompt_version)
            changed=evaluate_claims(client,expanded_draft,row['claims'])
            return {'original_evidence':original,'expanded_evidence':changed}
        process('independent_both_contexts',evaluate)
    results=[]
    for row in records:
        rid=row['id']
        if rid in errors:
            results.append({'id':rid,'dataset':'fiqa','status':'error','error':errors[rid],'draft':row['draft']})
            continue
        correction=selective_correction(row['claims'],store.get(rid,'expanded_critic')['judgments'],store.get(rid,'expanded_nli'))
        reference=store.get(rid,'independent_both_contexts')
        results.append({'id':rid,'dataset':'fiqa','status':'completed','condition':'E6','draft':row['draft'],'claims':row['claims'],
                        'expansion':store.get(rid,'expanded_context'),'correction':correction,
                        'metrics_original_evidence':paired_claim_metrics(row['claims'],reference['original_evidence']['judgments'],correction['retained_claim_ids']),
                        'metrics_expanded_evidence':paired_claim_metrics(row['claims'],reference['expanded_evidence']['judgments'],correction['retained_claim_ids'])})
    atomic_json(output/'result.json',results)
    atomic_json(output/'gpu_telemetry.json',lifecycle.events)
    atomic_json(output/'events.json',store.errors())
    store.close()
    return results


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-run',type=Path,required=True)
    parser.add_argument('--run-dir',type=Path,required=True)
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    run_extension(args.base_run,args.run_dir,args.resume)
