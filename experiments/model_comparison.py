"""Progressive deterministic model qualification, separate from research samples."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
from generation.generator import StrictOllamaGenerator, answer_prompt,protocol_hash
from generation.claim_extractor import atomic_claims
from critic.verification import verify_claims
from pipeline.schemas import Draft, Evidence, content_hash
from experiments.storage import atomic_json


def qualify(role, artifact, context=4096, max_tokens=None):
    hardware=discover()
    card=hardware['gpus'][0]
    lifecycle=ModelLifecycle('cuda:0',card['uuid'])
    responses=[]
    contract_file=Path('generation/claim_extractor.py' if role=='extractor' else 'generation/generator.py' if role=='generator' else 'critic/verification.py')
    report={'role':role,'artifact':artifact,'hardware':hardware,'timestamp':datetime.now(timezone.utc).isoformat(),'fixture_only':True,
            'contract_hash':protocol_hash(role),'context':context}
    try:
        with lifecycle.stage('qualification_'+role):
            token_limit=max_tokens or (1536 if role=='extractor' else 512)
            client=StrictOllamaGenerator(artifact,lifecycle,context=context,max_tokens=token_limit,audit=lambda r:responses.append(r))
            report['max_tokens']=token_limit
            report['warm']=client.warm_result
            evidence=(Evidence(chunk_id='e1',text='The company was founded in 2010. It provides cloud storage services.'),)
            if role=='generator':
                response=client.complete(answer_prompt('When was the company founded?', [e.model_dump() for e in evidence]))
                report['checks']={'correct_year':'2010' in response['text'],'citation':'[e1]' in response['text'],'no_incorrect_year':'1998' not in response['text']}
            elif role=='extractor':
                draft=Draft(dataset='fixture',record_id='compound',question='Company facts',text='The company was founded in 2010, operates in 15 countries, and earns $5 million annually.',evidence=evidence,generator_config_hash='fixture',prompt_version='fixture')
                claims,meta=atomic_claims(draft,client)
                report['extraction']=claims
                report['checks']={'three_atomic_claims':len(claims)==3,'correct_offsets':all(draft.text[c['start']:c['end']]==c['original_text'] for c in claims),'dates_preserved':any('2010' in c['text'] for c in claims),'country_count_preserved':any('15' in c['text'] for c in claims),'revenue_preserved':any('5' in c['text'] for c in claims)}
            else:
                claims=[{'claim_id':'c1','text':'The company was founded in 2010.'},{'claim_id':'c2','text':'The company operates in 15 countries.'},{'claim_id':'c3','text':'The company was founded in 1998.'}]
                result=verify_claims(client,'Company facts',evidence,claims,independent=role in {'evaluator','secondary'})
                report['judgments']=result
                report['checks']={c['claim_id']:j['verdict']==expected for c,j,expected in zip(claims,result['judgments'],['SUPPORTED','UNSUPPORTED','CONTRADICTED'])}
            report['passed']=all(report['checks'].values())
    except Exception as exc:
        report.update(passed=False,error=f'{type(exc).__name__}: {exc}')
    report['responses']=responses
    report['lifecycle']=lifecycle.events
    report['cpu_fallback_count']=0 if responses and all(r['placement_after']['size_vram']>=r['placement_after']['size'] for r in responses) else None
    target=Path('results/qualification')/f"{role}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.json"
    atomic_json(target,report)
    print(json.dumps({'path':str(target),'passed':report['passed'],'checks':report.get('checks'),'error':report.get('error')},indent=2))
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--role',choices=['generator','extractor','critic','evaluator','secondary'],required=True)
    parser.add_argument('--context',type=int,default=4096)
    parser.add_argument('--artifact',type=Path)
    parser.add_argument('--max-tokens',type=int)
    args=parser.parse_args()
    artifact=json.loads((args.artifact or Path('configs/model_artifacts')/(args.role+'.json')).read_text(encoding='utf-8'))
    report=qualify(args.role,artifact,args.context,args.max_tokens)
    raise SystemExit(0 if report['passed'] else 1)

if __name__=='__main__':
    main()
