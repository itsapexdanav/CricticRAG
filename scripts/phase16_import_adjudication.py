"""Accept evidence-grounded human adjudication; never auto-resolve model or reviewer votes."""
from pathlib import Path
import argparse,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.storage import atomic_json
from evaluation.human_annotations import compare_to_human
p=argparse.ArgumentParser();p.add_argument('--adjudication',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
root=Path('results/development/phase16/human-review-v1')
read=lambda p:[json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]
template={v['item_id']:v for v in read(root/'reviewer-A-claims.jsonl')};labels={};original=[]
for v in read(args.adjudication):
    key=v['item_id']
    if key not in template or key in labels:raise ValueError('Unknown/duplicate item')
    if not v.get('adjudicator','').strip() or not v.get('reason','').strip():raise ValueError('Human adjudicator identity and evidence-based reason required')
    if v.get('adjudicated_verdict') not in {'SUPPORTED','UNSUPPORTED','CONTRADICTED','UNCERTAIN'}:raise ValueError('Missing adjudicated verdict')
    evidence={e['chunk_id']:e['text'] for e in template[key]['complete_evidence']}
    quotes=v.get('evidence_quotes',[])
    if v['adjudicated_verdict'] in {'SUPPORTED','CONTRADICTED'} and not quotes:raise ValueError('Traceable human evidence quote required')
    if any(q['evidence_id'] not in evidence or q['quote'] not in evidence[q['evidence_id']] for q in quotes):raise ValueError('Evidence outside supplied source')
    labels[key]=v['adjudicated_verdict'];original.append(v)
admin=read(root/'ADMIN-priorities-and-reference-key.jsonl')
comparison={ref:compare_to_human(labels,{v['item_id']:v[ref]['verdict'] for v in admin}) for ref in ['old_reference','new_reference']}
if args.output.exists():raise FileExistsError('Existing adjudication must remain immutable')
args.output.mkdir(parents=True);atomic_json(args.output/'actual-adjudication.json',original);atomic_json(args.output/'automated-comparison.json',{'coverage':len(labels),'planned':42,'comparison':comparison})
print('Imported actual human adjudication; source model/reference labels unchanged')
