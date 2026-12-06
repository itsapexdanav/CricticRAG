"""Audited extraction quality run on saved development drafts, never a reference-population replacement."""
from pathlib import Path
import json
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.storage import RunStore,atomic_json
from generation.audited_extraction import audited_atomic_claims
from generation.generator import StrictOllamaGenerator
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
from pipeline.schemas import Draft,content_hash

root=Path('results/development/phase15/extraction-v1')
source=json.loads(Path('results/smoke/paired/smoke-20261206-v2r2/result.json').read_text(encoding='utf-8'))
artifact=json.loads(Path('configs/model_artifacts/extractor.json').read_text(encoding='utf-8'))
manifest={'schema_version':'phase15-extraction','run_id':root.name,'source_hash':content_hash(source),'artifact':artifact,
          'protocol':content_hash(Path('generation/audited_extraction.py').read_text(encoding='utf-8')),
          'original_population_unchanged':True}
store=RunStore(root,manifest,resume=(root/'manifest.json').exists())
hw=discover(); life=ModelLifecycle('cuda:0',hw['gpus'][0]['uuid'])
with life.stage('audited_extraction_development'):
    client=StrictOllamaGenerator(artifact,life,6656,1536)
    for record in source:
        if store.get(record['id'],'extraction') is not None: continue
        client.audit=lambda response,rid=record['id']:store.event(rid,'extraction',{'raw_model_response':response})
        start=time.perf_counter()
        try:
            draft=Draft.model_validate(record['draft'])
            claims,meta=audited_atomic_claims(draft,client)
            result={'id':record['id'],'dataset':record['dataset'],'draft_hash':draft.text_hash,'claims':claims,'metadata':meta,
                'status':'completed','old_claim_count':len(record['claims']),'new_claim_count':len(claims),
                'source_offsets_valid':all(draft.text[c['start']:c['end']]==c['original_text'] for c in claims),
                'human_fidelity':'pending','latency_seconds':time.perf_counter()-start}
        except Exception as exc:
            result={'id':record['id'],'dataset':record['dataset'],'status':'error','error':str(exc),'latency_seconds':time.perf_counter()-start}
        store.put(record['id'],'extraction',result)
        print(record['id'],result['status'],flush=True)
atomic_json(root/'gpu_telemetry.json',life.events)
store.export('extraction'); store.close()
