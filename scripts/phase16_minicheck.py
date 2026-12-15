"""Pinned MiniCheck binary baseline adapted to explicit 2048-token GPU windows."""
from pathlib import Path
import json,sys,time,math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import torch
from transformers import AutoModelForSequenceClassification,AutoTokenizer
from phase16.data import records,draft
from pipeline.schemas import content_hash
from experiments.storage import RunStore,atomic_json
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
from gpu.policy import verify_model
from critic.correction import selective_correction
from generation.generator import StrictOllamaGenerator
from evaluation.answer_metrics import score_answers

read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'));a=read('configs/model_candidates/phase16-minicheck.json')
rows=records();claims=read('results/development/phase16/extraction-v1/common-claims-v2.json');fixtures=read('results/development/phase16/capability-fixtures-v2/qualification.json')
judge=read('configs/model_candidates/phase16-gemma3.json')
root=Path('results/development/phase16/minicheck-v1');manifest={'artifact':a,'answer_evaluator':judge,'public_hash':content_hash(rows),'claims_hash':content_hash(claims),'fixture_hash':content_hash(fixtures),'dtype':'float16','device':'cuda:0','batch_size':1,'code_hash':content_hash(Path(__file__).read_text(encoding='utf-8')),
 'implementation':'adapted binary MiniCheck; sentence/doc chunking replaced by covering token windows2048,stride64; official doc+eos+claim input; max positive-class probability>.5; not four-state verification; no correction gate'}
store=RunStore(root,manifest,resume=(root/'manifest.json').exists());hw=discover();life=ModelLifecycle('cuda:0',hw['gpus'][0]['uuid'])
with life.stage('MiniCheck_binary_baseline'):
    tok=AutoTokenizer.from_pretrained(a['local_path'],local_files_only=True)
    model=AutoModelForSequenceClassification.from_pretrained(a['local_path'],local_files_only=True,torch_dtype=torch.float16).to('cuda:0').eval();verify_model(model)
    def assess(premise,hypothesis):
        started=time.perf_counter();p=tok.encode(premise,add_special_tokens=False);h=tok.encode(hypothesis,add_special_tokens=False)
        budget=2048-len(h)-tok.num_special_tokens_to_add(pair=True)-8
        if budget<64:return {'status':'INVALID','error':'Hypothesis too long; no truncation','supported':None,'windows':[]}
        windows=[]
        for start in range(0,max(1,len(p)),max(1,budget-64)):
            part=p[start:start+budget]
            # Match official model's doc + EOS + claim convention, with explicit bounded windows.
            pair=tok(tok.decode(part,skip_special_tokens=True)+tok.eos_token+hypothesis,add_special_tokens=True,truncation=False)
            if len(pair['input_ids'])>2048:raise ValueError('MiniCheck window budget exceeded; no hidden truncation')
            batch={k:torch.tensor([v],device='cuda:0') for k,v in pair.items()}
            with torch.inference_mode():probs=model(**batch).logits.float().softmax(-1)[0].tolist()
            if not all(math.isfinite(p) for p in probs):raise ValueError('Nonfinite GPU baseline probabilities; no factual label assigned')
            windows.append({'token_start':start,'token_end':start+len(part),'support_probability':probs[1],'probabilities':probs})
            if start+budget>=len(p):break
        probability=max(w['support_probability'] for w in windows)
        return {'status':'completed','supported':probability>.5,'support_probability':probability,'windows':windows,'seconds':time.perf_counter()-started,'probabilities_calibrated':False}
    for f in fixtures:
        if store.get(f['id'],'qualification') is None:
            store.put(f['id'],'qualification',{**assess(f['premise'],f['claim']),'expected_supported':f['expected']=='SUPPORTED','category':f['category'],'expected_four_state':f['expected']})
    for r in rows:
        if store.get(r['id'],'claims') is not None:continue
        premise='\n\n'.join(e['text'] for e in r['evidence'])
        result={c['claim_id']:assess(premise,c['text']) for c in claims[r['id']]}
        store.put(r['id'],'claims',result);print('MiniCheck',r['id'],len(result),flush=True)
    del model;torch.cuda.empty_cache()
atomic_json(root/'gpu_telemetry.json',life.events);atomic_json(root/'predictions.json',{r['id']:store.get(r['id'],'claims') for r in rows})
atomic_json(root/'qualification.json',{f['id']:store.get(f['id'],'qualification') for f in fixtures})
branches={}
for r in rows:
    judgments=[{'claim_id':c['claim_id'],'verdict':'SUPPORTED' if store.get(r['id'],'claims')[c['claim_id']]['supported'] is True else 'UNSUPPORTED' if store.get(r['id'],'claims')[c['claim_id']]['supported'] is False else 'INVALID'} for c in claims[r['id']]]
    b=selective_correction(claims[r['id']],judgments);b.update(actual_present_ids=[c['claim_id'] for c in claims[r['id']] if c['text'] in b['answer']],qualified_claim_ids=[],baseline='Adapted standalone binary support classifier; not four-state evidence-grounded judgment or an NLI agreement gate')
    for item in b['ledger']:item['reason']='Standalone published binary baseline support>0.5; probability not calibrated; no explicit contradiction label inferred'
    branches[r['id']]=b
atomic_json(root/'branches.json',branches)
original={r['id']:r for r in read('results/development/phase16/controlled-v2/result-inference-only.json')}
pending=[]
for r in rows:
    if store.get(r['id'],'answer_evaluation') is not None:continue
    parent=original[r['id']];identical=next((name for name,b in parent['conditions'].items() if b['answer']==branches[r['id']]['answer'] and name in parent.get('answer_evaluation',{})),None)
    if identical:store.put(r['id'],'answer_evaluation',parent['answer_evaluation'][identical])
    else:pending.append(r)
if pending:
    with life.stage('MiniCheck_baseline_answer_rubric'):
        client=StrictOllamaGenerator(judge,life,8192,768)
        for r in pending:
            client.audit=lambda response,rid=r['id']:store.event(rid,'baseline_answer_evaluation',{'raw_model_response':response})
            try:
                result=score_answers(client,draft(r).model_copy(update={'evidence':()}),{'opaque':branches[r['id']]['answer']},seed=16017)['opaque']
            except Exception as e:result={'status':'INVALID','error':str(e)}
            store.put(r['id'],'answer_evaluation',result)
    atomic_json(root/'gpu_telemetry.json',life.events)
atomic_json(root/'answer-evaluation.json',{r['id']:store.get(r['id'],'answer_evaluation') for r in rows});atomic_json(root/'events.json',store.errors());store.close()
