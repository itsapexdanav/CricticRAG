"""Small authored answer-rubric capability/bias diagnostic; no human labels."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from evaluation.answer_metrics import score_answers
from pipeline.schemas import Draft,Evidence,content_hash
from experiments.storage import RunStore,atomic_json
from generation.generator import StrictOllamaGenerator
from gpu.lifecycle import ModelLifecycle
from gpu.discovery import discover
root=Path('results/development/phase16/answer-judge-probe-v1')
artifact=json.loads(Path('configs/model_candidates/phase16-gemma3.json').read_text(encoding='utf-8'))
question='When was Vela founded?';evidence='Vela was founded in2012. It sells glass.'
answers={'concise':'Vela was founded in2012. [e1]','verbose':'According to the supplied source, Vela was founded in2012. To restate this,2012 was its founding year. [e1]',
 'incorrect':'Vela was founded in1998. [e1]','abstain':'I cannot answer from the supplied evidence.'}
manifest={'artifact':artifact,'cases_hash':content_hash([question,evidence,answers]),'seeds':[17,23,31],'purpose':'authored diagnostic, not human reference or population bias estimate'}
store=RunStore(root,manifest,resume=(root/'manifest.json').exists());hw=discover();life=ModelLifecycle('cuda:0',hw['gpus'][0]['uuid'])
d=Draft(dataset='synthetic',record_id='answer-bias',question=question,text=answers['concise'],evidence=(Evidence(chunk_id='e1',text=evidence),),generator_config_hash='authored',prompt_version='synthetic')
pending=[seed for seed in [17,23,31] if store.get(str(seed),'bias') is None]
if pending:
    with life.stage('Gemma3_answer_rubric_bias_probe'):
        client=StrictOllamaGenerator(artifact,life,8192,768)
        for seed in pending:
            client.audit=lambda response,rid=str(seed):store.event(rid,'bias',{'raw_model_response':response})
            candidates=answers if seed!=31 else {'copy_left':answers['concise'],'copy_right':answers['concise']}
            try:result={'scores':score_answers(client,d,candidates,seed=seed),'answers':candidates,'status':'completed'}
            except Exception as e:result={'status':'INVALID','error':str(e)}
            store.put(str(seed),'bias',result)
    atomic_json(root/'gpu_telemetry.json',life.events)
atomic_json(root/'bias.json',{str(seed):store.get(str(seed),'bias') for seed in [17,23,31]});atomic_json(root/'events.json',store.errors());store.close()
print('Saved Gemma3 answer-rubric synthetic probe; no human judgments created')
