"""Prepare blinded answer/fidelity review only after observed outputs exist."""
from pathlib import Path
import json,random,hashlib,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.storage import atomic_json
from pipeline.schemas import content_hash
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'));base=Path('results/development/phase16');root=base/'human-answers-v1';root.mkdir(exist_ok=False)
rows=read(base/'comparison-v1/result.json');variants=read(base/'extraction-v1/variants.json');answers=[];keys=[];fidelity=[]
for r in rows:
    unique={}
    for name,b in r['conditions'].items():unique.setdefault(content_hash(b['answer']),{'answer':b['answer'],'conditions':[]})['conditions'].append(name)
    for digest,value in unique.items():
        opaque='A-'+content_hash([16021,r['id'],digest])[:16]
        answers.append({'item_id':opaque,'record_id':r['id'],'original_task':r['original_prompt'],'original_response':r['original_response'],'complete_evidence':r['evidence'],'answer':value['answer'],
          'annotator':'','correctness':'','completeness_0_4':None,'information_preserved':'','task_compliance':'','introduced_errors':[],'coherence_0_4':None,'notes':''})
        keys.append({'item_id':opaque,'conditions':value['conditions'],'answer_hash':digest,'record_id':r['id']})
    for name,v in variants[r['id']].items():
        opaque='F-'+content_hash([16022,r['id'],name])[:16]
        fidelity.append({'item_id':opaque,'record_id':r['id'],'original_task':r['original_prompt'],'original_response':r['original_response'],'complete_evidence':r['evidence'],
          'claims':[{k:c[k] for k in ['claim_id','text','original_text','start','end']} for c in v['claims']],
          'annotator':'','coverage':'','semantic_fidelity':'','atomicity':'','redundancy':'','qualifiers_lost':[],'introduced_information':[],'notes':''})
        keys.append({'item_id':opaque,'extraction_variant':name,'record_id':r['id']})
random.Random(16021).shuffle(answers);random.Random(16022).shuffle(fidelity)
for reviewer in ['A','B']:
    for label,items in [('answers',answers),('fidelity',fidelity)]:
        (root/f'reviewer-{reviewer}-{label}.jsonl').write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in items),encoding='utf-8')
atomic_json(root/'ADMIN-condition-key.json',keys)
atomic_json(root/'status.json',{'answer_items':len(answers),'fidelity_items':len(fidelity),'reviewers':2,'actual_annotations':0,'status':'pending real independent annotation; perceptual blinding incomplete because formatting/length may reveal policy'})
print('Prepared',len(answers),'answer items and',len(fidelity),'fidelity items for two reviewers; no labels generated')
