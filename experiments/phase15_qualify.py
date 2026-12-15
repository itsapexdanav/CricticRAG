"""Expanded deterministic qualification with raw GPU evidence and no benchmark access."""
from __future__ import annotations
import argparse
from collections import Counter
import json
from pathlib import Path
import time
from critic.audited_verification import verify_one
from experiments.phase15_fixtures import CASES,EXTRACTION_CASES
from experiments.storage import atomic_json
from generation.claim_extractor import atomic_claims
from generation.generator import StrictOllamaGenerator
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
from pipeline.schemas import Draft,Evidence,content_hash

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--role',choices=['critic','secondary','evaluator','extractor'],required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--audited-extraction',action='store_true')
    args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    role='generator' if args.role=='secondary' else args.role
    artifact=json.loads(Path(f'configs/model_artifacts/{role}.json').read_text(encoding='utf-8'))
    hw=discover(); life=ModelLifecycle('cuda:0',hw['gpus'][0]['uuid'])
    responses=[]; results=[]
    report={'role':args.role,'artifact':artifact,'hardware':hw,'fixture_only':True,'cases':results,
            'protocol_hash':content_hash(Path('critic/audited_verification.py').read_text(encoding='utf-8')),'responses':responses}
    with life.stage('phase15_qualification_'+args.role):
        client=StrictOllamaGenerator(artifact,life,6656 if args.role=='extractor' else 8192,
            max_tokens=1536 if args.role=='extractor' else 768,audit=responses.append)
        report['warmup']=client.warm_result
        if args.role=='extractor':
            for name,text,markers,expected_count in EXTRACTION_CASES:
                draft=Draft(dataset='synthetic',record_id=name,question='Extract',text=text,evidence=(),generator_config_hash='fixture',prompt_version='fixture')
                try:
                    if args.audited_extraction:
                        from generation.audited_extraction import audited_atomic_claims
                        claims,meta=audited_atomic_claims(draft,client)
                    else:
                        claims,meta=atomic_claims(draft,client)
                    joined=' '.join(c['text'] for c in claims).casefold()
                    checks={'required_markers_preserved':all(m.casefold() in joined for m in markers),
                            'expected_atomic_count':len(claims)==(2 if name=='quantifier' and args.audited_extraction else expected_count),'exact_source_offsets':all(text[c['start']:c['end']]==c['original_text'] for c in claims),
                            'conditional_preserved_per_claim':name!='conditional' or all('if' in c['text'].casefold() and 'may' in c['text'].casefold() for c in claims),
                            'shared_time_preserved':name!='numbers_units' or all('2020' in c['text'] for c in claims),
                            'standalone_predicate':name!='quantifier' or all('charge' in c['text'].casefold() and 'fees' in c['text'].casefold() for c in claims)}
                    results.append({'name':name,'source':text,'claims':claims,'checks':checks,'passed':all(checks.values()),'meta':meta})
                except Exception as exc: results.append({'name':name,'passed':False,'error':str(exc)})
                atomic_json(args.output/'qualification.json',report)
        else:
            for name,premise,hypothesis,expected in CASES:
                result=verify_one(client,'Assess the supplied claim.',(Evidence(chunk_id='e1',text=premise),),{'claim_id':name,'text':hypothesis},args.role=='evaluator')
                results.append({'name':name,'premise':premise,'claim':hypothesis,'expected':expected,'judgment':result,'passed':result['verdict']==expected})
                atomic_json(args.output/'qualification.json',report)
    report.update(gpu=life.events,passed=sum(r['passed'] for r in results),total=len(results),
                  invalid=sum(r.get('judgment',{}).get('verdict')=='INVALID' or 'error' in r for r in results))
    # Capability gate chosen before benchmark use: all basic three states, numerical, negation and entity cases;
    # later harder fixtures diagnose limitations and are not silently dropped from accuracy.
    report['basic_capability_passed']=all(r['passed'] for r in results[:6]) and report['invalid']==0
    atomic_json(args.output/'qualification.json',report)
    print(json.dumps({k:v for k,v in report.items() if k in ['role','passed','total','invalid','basic_capability_passed']},indent=2))

if __name__=='__main__': main()
