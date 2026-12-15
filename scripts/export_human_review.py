"""Export real smoke materials with blank judgments and sealed answer-condition mapping."""
import argparse
import json
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from evaluation.human_annotations import export_template
from pipeline.schemas import content_hash

p=argparse.ArgumentParser()
p.add_argument('--run-dir',required=True,type=Path)
p.add_argument('--output-dir',required=True,type=Path)
args=p.parse_args()
records=json.loads((args.run_dir/'result.json').read_text(encoding='utf-8'))
lookup={r['id']:r for r in records}
claims=export_template(records)
for item in claims:
    row=lookup[item['record_id']]
    item['original_draft']=row['draft']['text']
    item['original_task_prompt']=row['dataset_record'].get('original_prompt')
answers=[]
key=[]
for record in records:
    items=list(record['conditions'].items())
    random.Random(17+int(content_hash(record['id'])[:8],16)).shuffle(items)
    for index,(condition,branch) in enumerate(items):
        identity=content_hash({'draft':record['draft']['draft_id'],'answer_index':index})[:24]
        answers.append({'item_id':identity,'record_id':record['id'],'question':record['question'],
            'original_task_prompt':record['dataset_record'].get('original_prompt'),
            'reference_original_response':record['draft']['text'],'answer':branch['answer'],
            'evidence':record['draft']['evidence'],'annotator':'','completeness':None,
            'factual_correctness':None,'evidence_support':None,'citation_correctness':None,
            'supported_information_preserved':None,'introduced_claims':None,'comments':''})
        key.append({'item_id':identity,'record_id':record['id'],'condition':condition})
args.output_dir.mkdir(parents=True,exist_ok=True)
for name,items in [('claim-review-template.jsonl',claims),('answer-review-template.jsonl',answers),('ADMIN-answer-key.jsonl',key)]:
    with (args.output_dir/name).open('x',encoding='utf-8') as sink:
        for item in items:
            sink.write(json.dumps(item,ensure_ascii=False)+'\n')
print(json.dumps({'claims':len(claims),'answers':len(answers),'actual_human_judgments':0,'warning':'Keep ADMIN-answer-key.jsonl from independent annotators. Blank templates are not annotations.'},indent=2))
