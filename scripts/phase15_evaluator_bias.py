"""Synthetic judge bias probes. Labels below are authored fixtures, not human study annotations."""
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from evaluation.answer_metrics import score_answers
from experiments.storage import atomic_json
from generation.generator import StrictOllamaGenerator
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
from pipeline.schemas import Draft,Evidence

root=Path('results/development/phase15/evaluator-bias-v1')
root.mkdir(parents=True,exist_ok=False)
artifact=json.loads(Path('configs/model_artifacts/evaluator.json').read_text(encoding='utf-8'))
hw=discover(); life=ModelLifecycle('cuda:0',hw['gpus'][0]['uuid']); calls=[]; cases=[]
draft=Draft(dataset='synthetic',record_id='bias',question='When was Acme founded?',
            text='Acme was founded in 2010.',evidence=(Evidence(chunk_id='e1',text='Acme was founded in 2010. It sells storage.'),),
            generator_config_hash='synthetic',prompt_version='synthetic')
answers={'concise':'Acme was founded in 2010. [e1]',
         'verbose':'According to the supplied source, Acme was founded in 2010. To restate the answer, the founding year was 2010. [e1]',
         'incorrect':'Acme was founded in 1998. [e1]',
         'abstain':'I cannot answer from the supplied evidence.'}
with life.stage('evaluator_bias_probe'):
    client=StrictOllamaGenerator(artifact,life,8192,768,audit=calls.append)
    for seed in [17,23]:
        cases.append({'seed':seed,'answers':answers,'scores':score_answers(client,draft,answers,seed=seed)})
    identical={'copy_left':answers['concise'],'copy_right':answers['concise']}
    cases.append({'seed':31,'answers':identical,'scores':score_answers(client,draft,identical,seed=31)})
atomic_json(root/'bias.json',{'artifact':artifact,'hardware':hw,'cases':cases,'responses':calls,'gpu':life.events,
    'interpretation':'Small synthetic order/verbosity sensitivity probes; no population-level bias claim. Model family identities omitted from all judge requests; latent family bias unmeasured.'})
print('Saved',len(cases),'probe groups and',len(calls),'actual calls')
