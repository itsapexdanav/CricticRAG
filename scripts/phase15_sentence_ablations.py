"""E2/E3 on saved original sentence candidates with exact source-text rendering."""
from pathlib import Path
import json
import sqlite3
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from critic.audited_verification import verify_one
from experiments.storage import RunStore,atomic_json
from generation.generator import StrictOllamaGenerator
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
from pipeline.schemas import Draft,content_hash

source=Path('results/smoke/paired/smoke-20261206-v2r2')
records=json.loads((source/'result.json').read_text(encoding='utf-8'))
root=Path('results/development/phase15/sentence-ablations-v1')
artifacts={role:json.loads(Path(f'configs/model_artifacts/{role}.json').read_text(encoding='utf-8')) for role in ['generator','critic']}
manifest={'schema_version':'phase15-sentence','run_id':root.name,'source_hash':content_hash(records),'artifacts':artifacts,
          'prompt_hash':content_hash(Path('critic/audited_verification.py').read_text(encoding='utf-8')),
          'qualification':'diagnostic only; expanded capability failures disclosed'}
store=RunStore(root,manifest,resume=(root/'manifest.json').exists())
db=sqlite3.connect(f'file:{(source/"state.sqlite").as_posix()}?mode=ro',uri=True)
sentences={r['id']:json.loads(db.execute('SELECT payload FROM stages WHERE record_id=? AND stage=?',(r['id'],'sentence')).fetchone()[0])['claims'] for r in records}
db.close()
hw=discover(); life=ModelLifecycle('cuda:0',hw['gpus'][0]['uuid'])
for condition,role in [('E2','generator'),('E3','critic')]:
    pending=[r for r in records if store.get(r['id'],condition) is None]
    if not pending: continue
    with life.stage(condition+'_sentence_verification'):
        client=StrictOllamaGenerator(artifacts[role],life,8192,768)
        for record in pending:
            started=time.perf_counter()
            client.audit=lambda response,rid=record['id']:store.event(rid,condition,{'raw_model_response':response})
            draft=Draft.model_validate(record['draft'])
            judgments=[verify_one(client,record['question'],draft.evidence,c) for c in sentences[record['id']]]
            kept={j['claim_id'] for j in judgments if j['verdict']=='SUPPORTED'}
            text='\n'.join(c['original_text'] for c in sentences[record['id']] if c['claim_id'] in kept)
            answer=text or 'I cannot provide a reliable factual answer from the supplied evidence.'
            present=[c['claim_id'] for c in record['claims'] if c['original_text'] in answer]
            branch={'answer':answer,'abstained':not bool(present),'retained_claim_ids':present,'actual_present_ids':present,
                'qualified_claim_ids':[],'source_span_projection':True,'sentence_judgments':judgments,
                'sentence_claims':sentences[record['id']],
                'ledger':[{'claim_id':c['claim_id'],'action':'retained' if c['claim_id'] in present else 'withheld',
                           'reason':'Exact original source span present in rendered supported sentence' if c['claim_id'] in present else 'Source span not fully present; sentence-level decision projection'} for c in record['claims']],
                'draft_hash':record['draft']['text_hash'],'initial_evidence_hash':record['draft']['evidence_hash'],
                'original_claim_ids':[c['claim_id'] for c in record['claims']],
                'latency_seconds':time.perf_counter()-started,'projection_limitation':'Exact full original source-span presence is conservative for multi-sentence anchors; sentence support does not prove every atomic proposition.'}
            store.put(record['id'],condition,branch)
            print(condition,record['id'],len(present),'/',len(record['claims']),flush=True)
    atomic_json(root/'gpu_telemetry.json',life.events)
atomic_json(root/'branches.json',{r['id']:{name:store.get(r['id'],name) for name in ['E2','E3']} for r in records})
atomic_json(root/'events.json',store.errors()); store.close()
