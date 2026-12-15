"""Single specialized candidate; all weights and tensor computation on CUDA."""
from pathlib import Path
import sys,time,math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import torch
from transformers import AutoModelForSeq2SeqLM,AutoTokenizer
from phase17.io import *
from phase16.data import records
from pipeline.schemas import content_hash
from experiments.storage import RunStore,atomic_json
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
from gpu.policy import verify_model
a=read('configs/model_candidates/phase17-minicheck-t5.json');assert all(sha(p)==h for p,h in a['files_sha256'].items())
public=records();claims=read(OLD/'extraction-v1/common-claims-v2.json');fixtures=read(BASE/'fixtures-v1/semantic.json')
root=BASE/'inference-E16-v1';manifest={'artifact':a,'public_hash':content_hash(public),'claims_hash':content_hash(claims),'fixtures_hash':content_hash(fixtures),
 'code_hash':sha(__file__),'registration_hash':sha(BASE/'registration-v1.json'),'device':'cuda:0','dtype':'bfloat16','batch':1,'window_tokens':2048,'overlap':64,
 'inference':'predict: doc EOS claim; decoder start0; logits[3,209] softmax CUDA; support>.5, max windows; no four-state labels'}
store=RunStore(root,manifest,resume=(root/'manifest.json').exists());hw=discover();life=ModelLifecycle('cuda:0',hw['gpus'][0]['uuid'])
jobs=[(f['id'],'fixture',f['premise'],f['claim']) for f in fixtures]+[(r['id']+':'+c['claim_id'],'claim','\n\n'.join(e['text'] for e in r['evidence']),c['text']) for r in public for c in claims[r['id']]]
pending=[j for j in jobs if store.get(j[0],j[1]) is None]
prior=read(root/'gpu_telemetry.json') if (root/'gpu_telemetry.json').exists() else []
if pending:
    try:
        with life.stage('phase17_MiniCheck_T5_binary'):
            tok=AutoTokenizer.from_pretrained(a['local_path'],local_files_only=True)
            model=AutoModelForSeq2SeqLM.from_pretrained(a['local_path'],local_files_only=True,torch_dtype=torch.bfloat16).to('cuda:0').eval();verify_model(model)
            parameter_count=sum(p.numel() for p in model.parameters());assert parameter_count>700000000
            def assess(document,claim):
                start=time.perf_counter();doc=tok.encode(document,add_special_tokens=False);hyp=tok.encode(claim,add_special_tokens=False)
                budget=2048-len(hyp)-32
                if budget<64:raise ValueError('Claim too long; no truncation')
                windows=[]
                for i in range(0,max(1,len(doc)),budget-64):
                    part=doc[i:i+budget];text='predict: '+tok.decode(part,skip_special_tokens=True)+tok.eos_token+claim
                    batch=tok(text,truncation=False,return_tensors='pt')
                    if batch['input_ids'].shape[1]>2048:raise ValueError('Explicit token budget exceeded; no crop')
                    batch={k:v.to('cuda:0') for k,v in batch.items()};verify_model(model)
                    with torch.inference_mode():
                        logits=model(**batch,decoder_input_ids=torch.zeros((1,1),dtype=torch.long,device='cuda:0')).logits[0,0]
                        probabilities=logits[torch.tensor([3,209],device='cuda:0')].float().softmax(-1)
                        assert probabilities.device.type=='cuda'
                        probability=probabilities[1].item()
                    verify_model(model)
                    if not math.isfinite(probability):raise ValueError('Nonfinite CUDA probability; no label assigned')
                    windows.append({'token_start':i,'token_end':i+len(part),'input_tokens':batch['input_ids'].shape[1],'support_score_uncalibrated':probability})
                    if i+budget>=len(doc):break
                value=max(w['support_score_uncalibrated'] for w in windows)
                return {'supported':value>.5,'score':value,'calibrated':False,'windows':windows,'document_tokens':len(doc),'seconds':time.perf_counter()-start,
                  'parameters':parameter_count,'parameter_devices':sorted({str(p.device) for p in model.parameters()}),'buffer_devices':sorted({str(p.device) for p in model.buffers()}),'dtype':'bfloat16'}
            for key,kind,document,claim in pending:
                store.put(key,kind,assess(document,claim));print('E16',key,flush=True)
            del model;torch.cuda.empty_cache()
    finally:atomic_json(root/'gpu_telemetry.json',prior+life.events)
save(root/'results.json',{key:store.get(key,kind) for key,kind,_,_ in jobs});store.close();print('E16 complete234pairs; new',len(pending))
