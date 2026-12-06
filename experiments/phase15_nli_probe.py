"""Verify legacy NLI tensor construction against the tokenizer's paired API."""
import json
from pathlib import Path
import torch
from critic.nli import NLIVerifier
from experiments.phase15_fixtures import CASES
from experiments.storage import atomic_json
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle

def main():
    root=Path('results/development/phase15/nli-probe-v1')
    root.mkdir(parents=True,exist_ok=False)
    hw=discover()
    lifecycle=ModelLifecycle('cuda:0',hw['gpus'][0]['uuid'])
    output={'hardware':hw,'cases':[],'real_claim_checks':[]}
    with lifecycle.stage('nli_input_audit'):
        nli=NLIVerifier()
        try:
            output['artifact']=nli.artifact
            output['label_mapping']=nli.model.config.id2label
            def inspect(premise,hypothesis):
                legacy=nli.predict(hypothesis,[{'chunk_id':'e1','text':premise}])
                pair=nli.tokenizer(premise,hypothesis,return_tensors='pt',truncation=False)
                if pair['input_ids'].shape[1]>512:
                    return {'legacy':legacy,'paired_api':'not run: exceeds 512; no truncation'}
                a=nli.tokenizer.encode(premise,add_special_tokens=False)
                b=nli.tokenizer.encode(hypothesis,add_special_tokens=False)
                old=nli.tokenizer.prepare_for_model(a,pair_ids=b,add_special_tokens=True,truncation=False,return_attention_mask=True)
                equality={key:pair[key].tolist()[0]==old.get(key) for key in pair}
                with torch.inference_mode():
                    probs=nli.model(**pair.to(nli.device)).logits.softmax(-1)[0].cpu().tolist()
                return {'legacy':legacy,'paired_api_probabilities':dict(zip(['contradiction','entailment','neutral'],probs)),
                        'input_equality':equality,'legacy_decoded':nli.tokenizer.decode(old['input_ids']),
                        'standard_decoded':nli.tokenizer.decode(pair['input_ids'][0])}
            for name,premise,hypothesis,expected in CASES:
                value=inspect(premise,hypothesis)
                output['cases'].append({'name':name,'premise':premise,'hypothesis':hypothesis,'expected':expected,**value})
            source=json.loads(Path('results/smoke/paired/smoke-20261206-v2r2/result.json').read_text(encoding='utf-8'))
            for row in source:
                claims=[c for c in row['claims'] if c['critic']['verdict']=='SUPPORTED' and c['nli']['verdict']!='SUPPORTED']
                if claims:
                    c=claims[0]
                    premise='\n\n'.join(s['quote'] for s in c['critic']['supporting'])
                    output['real_claim_checks'].append({'id':row['id'],'claim_id':c['claim_id'],'premise':premise,'hypothesis':c['text'],**inspect(premise,c['text'])})
                atomic_json(root/'probe.json',output)
        finally:
            nli.close()
    output['gpu']=lifecycle.events
    atomic_json(root/'probe.json',output)
    print(json.dumps({'cases':[(c['name'],c['legacy']['verdict'],c.get('paired_api_probabilities'),c.get('input_equality')) for c in output['cases']],
                      'real':[(c['id'],c['legacy']['verdict'],c.get('paired_api_probabilities')) for c in output['real_claim_checks']]},indent=2))

if __name__=='__main__': main()
