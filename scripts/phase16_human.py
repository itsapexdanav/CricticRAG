"""Blinded source-grounded annotation materials; never invent human judgments."""
from pathlib import Path
import json,random,hashlib,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.storage import atomic_json
root=Path('results/development/phase16/human-review-v1');root.mkdir(parents=True,exist_ok=True)
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
rows=[r for r in read('results/development/phase15/comparison-v2/result.json') if r['dataset']=='ragtruth']
items=[];admin=[]
for r in rows:
    for c in r['claims']:
        opaque='H-'+hashlib.sha256(('phase16-claim:'+c['claim_id']).encode()).hexdigest()[:16]
        items.append({'item_id':opaque,'record_id':r['id'],'claim_id':c['claim_id'],'original_task':r['dataset_record']['original_prompt'],'original_response':r['draft']['text'],
          'atomic_claim':c['text'],'source_start':c['start'],'source_end':c['end'],'original_source_quote':c['original_text'],'complete_evidence':r['draft']['evidence'],
          'annotator':'','verdict':'','evidence_ids':[],'evidence_quotes':[],'fidelity':'','atomicity':'','missing_qualifiers':'','notes':''})
        b=r['conditions']['E4'];kept=c['claim_id'] in b['actual_present_ids']
        admin.append({'item_id':opaque,'reference_changed':c['historical_independent']['verdict']!=c['independent']['verdict'],
          'primary_evaluator_disagreement':c['critic']['verdict']!=c['independent']['verdict'],'supported_removed':c['independent']['verdict']=='SUPPORTED' and not kept,
          'bad_retained':c['independent']['verdict'] in {'UNSUPPORTED','CONTRADICTED'} and kept,'old_reference':c['historical_independent'],'new_reference':c['independent']})
random.Random(16020).shuffle(items)
def jsonl(path,values):
    if path.exists():
        assert [json.loads(l) for l in path.read_text(encoding='utf-8').splitlines()]==values;return
    path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in values),encoding='utf-8')
for annotator in ['reviewer-A','reviewer-B']:jsonl(root/(annotator+'-claims.jsonl'),items)
jsonl(root/'ADMIN-priorities-and-reference-key.jsonl',admin)
assert len(items)==42 and len({i['item_id'] for i in items})==42
assert all(i['original_response'][i['source_start']:i['source_end']]==i['original_source_quote'] for i in items)
atomic_json(root/'status.json',{'claims':42,'reviewers':2,'actual_human_annotations':0,'annotation_status':'pending','changed_reference_items':sum(a['reference_changed'] for a in admin),
 'blinding':'No policy/model/verdict/annotation-span fields in reviewer forms; source/claim wording may reveal some treatment effects','answer_tasks':'Prepared by phase16_human_answers.py after controlled run',
 'human_action':'Two reviewers independently fill forms, then run phase16_annotation_workflow.py; coordinator adjudicates disagreements using evidence, never majority voting.'})
print('Prepared42 original RAGTruth claims, two independent blank reviewer copies, separate admin priorities')
