"""Full-evidence revised-prompt control: isolates prompt changes from evidence selection."""
from pathlib import Path
import json
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from critic.audited_verification import verify_one
from critic.correction import selective_correction
from evaluation.development_metrics import represented
from experiments.storage import RunStore,atomic_json
from generation.generator import StrictOllamaGenerator
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
from pipeline.schemas import Draft,content_hash

source=Path('results/smoke/paired/smoke-20261206-v2r2')
records=json.loads((source/'result.json').read_text(encoding='utf-8'))
root=Path('results/development/phase15/prompt-control-v1')
artifact=json.loads(Path('configs/model_artifacts/critic.json').read_text(encoding='utf-8'))
manifest={'schema_version':'phase15-prompt-control','run_id':root.name,'source_hash':content_hash(records),'artifact':artifact,
          'prompt_hash':content_hash(Path('critic/audited_verification.py').read_text(encoding='utf-8')),
          'qualification':'diagnostic only; expanded capability failures disclosed'}
store=RunStore(root,manifest,resume=(root/'manifest.json').exists())
hw=discover(); life=ModelLifecycle('cuda:0',hw['gpus'][0]['uuid'])
pending=[r for r in records if store.get(r['id'],'E4-P') is None]
if pending:
    with life.stage('E4-P_full_evidence_revised_prompt'):
        client=StrictOllamaGenerator(artifact,life,8192,768)
        for record in pending:
            started=time.perf_counter(); draft=Draft.model_validate(record['draft'])
            client.audit=lambda response,rid=record['id']:store.event(rid,'E4-P',{'raw_model_response':response})
            judgments=[verify_one(client,record['question'],draft.evidence,c) for c in record['claims']]
            branch=selective_correction(record['claims'],judgments)
            branch.update(qualified_claim_ids=[],actual_present_ids=represented(record['claims'],branch['answer']),
                primary_judgments=judgments,draft_hash=draft.text_hash,initial_evidence_hash=draft.evidence_hash,
                original_claim_ids=[c['claim_id'] for c in record['claims']],latency_seconds=time.perf_counter()-started)
            store.put(record['id'],'E4-P',branch)
            print('E4-P',record['id'],len(branch['actual_present_ids']),flush=True)
    atomic_json(root/'gpu_telemetry.json',life.events)
atomic_json(root/'branches.json',{r['id']:{'E4-P':store.get(r['id'],'E4-P')} for r in records})
atomic_json(root/'events.json',store.errors());store.close()
