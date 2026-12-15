"""Validate saved smoke engineering invariants; never judge research effectiveness."""
from pathlib import Path
import argparse
from collections import Counter
import json
import sqlite3
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pipeline.schemas import Draft,Claim,content_hash

p=argparse.ArgumentParser()
p.add_argument('--run-dir',required=True,type=Path)
args=p.parse_args()
root=args.run_dir
rows=json.loads((root/'result.json').read_text(encoding='utf-8'))
manifest=json.loads((root/'manifest.json').read_text(encoding='utf-8'))
events=json.loads((root/'events.json').read_text(encoding='utf-8'))
c=sqlite3.connect(f'file:{(root/"state.sqlite").as_posix()}?mode=ro',uri=True)
checks={}
checks['exactly_ten_unique_manifest_records']=len(rows)==len({r['id'] for r in rows})==10 and {r['id'] for r in rows}=={r['id'] for r in manifest['records']}
checks['five_each']=Counter(r['dataset'] for r in rows)=={'fiqa':5,'ragtruth':5}
checks['stage_checksums']=all(content_hash(json.loads(payload))==checksum for payload,checksum in c.execute('SELECT payload,checksum FROM stages'))
drafts=[]
for row in rows:
    draft=Draft.model_validate(row['draft'])
    drafts.append(draft)
    for claim in row['claims']:
        Claim.model_validate({k:v for k,v in claim.items() if k in Claim.model_fields}).validate_source(draft)
checks['draft_and_claim_source_integrity']=len(drafts)==10
paired=[r for r in rows if {'E1','E5'}<=r.get('conditions',{}).keys()]
checks['all_ten_have_paired_branches']=len(paired)==10
checks['paired_identity_and_population']=all(r['conditions']['E1']['draft_hash']==r['conditions']['E5']['draft_hash']==r['draft']['text_hash'] and r['conditions']['E1']['initial_evidence_hash']==r['conditions']['E5']['initial_evidence_hash']==r['draft']['evidence_hash'] and r['conditions']['E1']['original_claim_ids']==r['conditions']['E5']['original_claim_ids']==[q['claim_id'] for q in r['claims']] for r in paired)
checks['original_ledger_preserved']=all({q['claim_id'] for q in branch['ledger']}=={q['claim_id'] for q in r['claims']} for r in paired for branch in r['conditions'].values())
checks['nonempty_answers']=all(b['answer'].strip() for r in paired for b in r['conditions'].values())
checks['explicit_abstention']=all(b['retained_claim_ids'] or b['abstained'] for r in paired for b in r['conditions'].values())
checks['ten_ranked_fiqa_documents']=all(len(r['retrieval']['documents'])>=10 for r in rows if r['dataset']=='fiqa')
checks['ragtruth_original_responses']=all(r['draft']['text']==r['dataset_record']['original_response'] and r['retrieval'] is None for r in rows if r['dataset']=='ragtruth')
checks['decisions_before_independent']=all(next(i for i,e in enumerate(events) if e['record_id']==r['id'] and e['stage']=='correction_decisions' and e.get('status')=='completed')<next(i for i,e in enumerate(events) if e['record_id']==r['id'] and e['stage']=='independent' and 'raw_model_response' in e) for r in paired)
calls=[e['raw_model_response'] for e in events if 'raw_model_response' in e]
checks['observed_calls_fully_resident']=bool(calls) and all(q['placement_before']['size_vram']>=q['placement_before']['size'] and q['placement_after']['size_vram']>=q['placement_after']['size'] for q in calls)
independent=[e['raw_model_response'] for e in events if e['stage']=='independent' and 'raw_model_response' in e]
envelopes=[json.loads(q['request']['messages'][1]['content']) for q in independent]
checks['independent_payload_isolation']=bool(envelopes) and all(set(e)=={'question','evidence','claim_id','claim'} for e in envelopes)
for r in paired:
    stored=c.execute('SELECT payload FROM stages WHERE record_id=? AND stage=?',(r['id'],'correction_decisions')).fetchone()
    decisions=json.loads(stored[0])
    assert all(b['answer']==decisions[name]['answer'] and b['retained_claim_ids']==decisions[name]['retained_claim_ids'] for name,b in r['conditions'].items())
checks['independent_did_not_change_decisions']=True
result={'checks':checks,'all_engineering_invariants_passed':all(checks.values()),'status':dict(Counter(r['status'] for r in rows)),
        'observed_local_llm_calls':len(calls),'immutable_draft_hashes':{r['id']:r['draft']['text_hash'] for r in rows},
        'warning':'INVALID/UNCERTAIN labels and scientific effectiveness are separate from these engineering invariants'}
(root/'acceptance.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
raise SystemExit(0 if result['all_engineering_invariants_passed'] else 1)
