"""Compare extraction separately; preserve original42 claims for common controls."""
from pathlib import Path
import json,sys,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase16.data import records,draft
from generation.audited_extraction import audited_atomic_claims
from generation.generator import StrictOllamaGenerator
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
from experiments.storage import RunStore,atomic_json
from pipeline.schemas import content_hash
from pipeline.schemas import Draft

FIXTURES=[
 ('QA-negation','QA','Vela does not sell bonds.',['does not','bonds']),
 ('QA-condition','QA','If demand rises, Vela may open a plant.',['if','demand','may']),
 ('QA-quantifier','QA','Some, but not all, Vela funds charge fees.',['some','not all','fees']),
 ('QA-uncertainty','QA','According to Mira, the proposal might reduce costs.',['mira','might','proposal']),
 ('Data-null','Data2txt','Parking availability is unknown. Delivery is not offered.',['unknown','parking','not','delivery']),
 ('Data-units','Data2txt','Vela shipped 8 kilograms in 2022 and 9 kilograms in 2023.',['8','9','kilograms','2022','2023']),
 ('Data-percent','Data2txt','The fee increased from 10 percent to 15 percent.',['10','15','percent','increased']),
 ('Data-entity','Data2txt','Vela owns Leto. Mira owns Taro.',['vela','leto','mira','taro']),
 ('Summary-attribution','Summary','Police alleged that Vela broke a rule; no court has ruled on the allegation.',['police','alleged','no court','allegation']),
 ('Summary-time','Summary','In 2020 Vela had 20 staff; in 2021 it had 30.',['2020','20','2021','30']),
 ('Summary-modality','Summary','Officials said flooding could occur if the dam failed.',['officials','could','if','dam']),
 ('Summary-comparison','Summary','Vela produced fewer units than Mira, but neither reported a loss.',['fewer','mira','neither','loss'])]

rows=records();read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'));root=Path('results/development/phase16/extraction-v1')
artifacts={'phi':read('configs/model_artifacts/extractor.json'),'qwen3':read('configs/model_candidates/phase16-qwen3.json')}
manifest={'public_hash':content_hash(rows),'artifacts':artifacts,'code':content_hash(Path('generation/audited_extraction.py').read_text(encoding='utf-8')),'script_hash':content_hash(Path(__file__).read_text(encoding='utf-8')),'fixture_hash':content_hash(FIXTURES),'claims_reference':'old42 plus phi extraction for new15; variants separate'}
store=RunStore(root,manifest,resume=(root/'manifest.json').exists());hw=discover();life=ModelLifecycle('cuda:0',hw['gpus'][0]['uuid'])
for name,artifact in artifacts.items():
    pending=[r for r in rows if store.get(r['id'],name) is None]
    if not pending:continue
    with life.stage('extraction_'+name):
        client=StrictOllamaGenerator(artifact,life,8192 if name=='qwen3' else 6656,1536)
        for r in pending:
            client.audit=lambda response,rid=r['id']:store.event(rid,name,{'raw_model_response':response})
            try:
                claims,meta=audited_atomic_claims(draft(r),client)
                result={'claims':claims,'metadata':meta,'status':'completed'}
            except Exception as e:result={'claims':[],'status':'INVALID','error':str(e)}
            source=r['original_response'];claims=result['claims'];covered={i for c in claims for i in range(c['start'],c['end']) if not source[i].isspace()}
            result['proxies']={'source_nonspace_coverage':len(covered)/sum(not c.isspace() for c in source),'exact_offsets':all(source[c['start']:c['end']]==c['original_text'] for c in claims),
              'claim_count':len(claims),'exact_duplicate_claims':len(claims)-len({c['text'].casefold() for c in claims}),
              'source_numbers':re.findall(r'\b\d+(?:[.,]\d+)*\b',source),'extracted_numbers':re.findall(r'\b\d+(?:[.,]\d+)*\b',' '.join(c['text'] for c in claims)),
              'semantic_fidelity':'human pending; lexical coverage/offsets do not establish fidelity'}
            store.put(r['id'],name,result);print(name,r['id'],result['status'],len(claims),flush=True)
        for fid,task,text,markers in FIXTURES:
            if store.get(fid,name) is not None:continue
            client.audit=lambda response,rid=fid:store.event(rid,name,{'raw_model_response':response})
            try:
                fixture=Draft(dataset='synthetic',record_id=fid,question=task,text=text,evidence=(),generator_config_hash='authored',prompt_version='phase16-extraction-fixtures-v1')
                extracted,meta=audited_atomic_claims(fixture,client);joined=' '.join(c['text'] for c in extracted).casefold()
                value={'source':text,'task':task,'claims':extracted,'metadata':meta,'status':'completed','required_markers':markers,'markers_preserved':all(m in joined for m in markers),
                    'fidelity':'authored lexical qualifier proxy; complete semantic judgments pending'}
            except Exception as e:value={'source':text,'task':task,'status':'INVALID','error':str(e),'markers_preserved':False}
            store.put(fid,name,value);print(name,fid,value['status'],value['markers_preserved'],flush=True)
    atomic_json(root/'gpu_telemetry.json',life.events)
old=read('results/development/phase15/comparison-v2/result.json');fields={'claim_id','answer_id','original_text','text','start','end','source_sentence','citations','claim_type','extraction_model','extraction_prompt_version','citation_mapping'}
oldclaims={r['id']:[{k:v for k,v in c.items() if k in fields} for c in r['claims']] for r in old if r['dataset']=='ragtruth'}
common={r['id']:oldclaims.get(r['id'],store.get(r['id'],'phi')['claims']) for r in rows}
atomic_json(root/'common-claims.json',common);atomic_json(root/'variants.json',{r['id']:{name:store.get(r['id'],name) for name in artifacts} for r in rows})
atomic_json(root/'fixture-results.json',{fid:{name:store.get(fid,name) for name in artifacts} for fid,task,text,markers in FIXTURES});atomic_json(root/'events.json',store.errors());store.close()
