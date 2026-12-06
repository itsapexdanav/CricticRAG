"""Validate real supplied labels; measure agreement and prepare blank adjudication tasks."""
from pathlib import Path
import argparse,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from evaluation.human_annotations import agreement
from experiments.storage import atomic_json
p=argparse.ArgumentParser();p.add_argument('--reviewer-a',required=True,type=Path);p.add_argument('--reviewer-b',required=True,type=Path);p.add_argument('--output',required=True,type=Path);args=p.parse_args()
read=lambda p:[json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]
templates={v['item_id']:v for v in read(Path('results/development/phase16/human-review-v1/reviewer-A-claims.jsonl'))}
def validate(path):
    values=read(path);out={}
    for v in values:
        key=v['item_id']
        if key not in templates or key in out:raise ValueError('Unknown/duplicate item')
        if not v.get('annotator','').strip():raise ValueError('Real annotator identity required')
        if v.get('verdict') not in {'SUPPORTED','UNSUPPORTED','CONTRADICTED','UNCERTAIN'}:raise ValueError('Missing/invalid human verdict')
        source=templates[key];evidence={e['chunk_id']:e['text'] for e in source['complete_evidence']}
        for quote in v.get('evidence_quotes',[]):
            if quote['evidence_id'] not in evidence or quote['quote'] not in evidence[quote['evidence_id']]:raise ValueError('Untraceable human evidence quote')
        if v['verdict'] in {'SUPPORTED','CONTRADICTED'} and not v.get('evidence_quotes'):raise ValueError('Support/conflict requires human-selected evidence')
        out[key]=v
    return out
a,b=validate(args.reviewer_a),validate(args.reviewer_b)
if {v['annotator'] for v in a.values()}&{v['annotator'] for v in b.values()}:raise ValueError('Independent annotators required')
shared=set(a)&set(b);disagreements=[{'item_id':k,'reviewer_a':a[k],'reviewer_b':b[k],'source':templates[k],'adjudicator':'','adjudicated_verdict':'','reason':''} for k in sorted(shared) if a[k]['verdict']!=b[k]['verdict']]
if args.output.exists():raise FileExistsError('Use new annotation analysis directory')
args.output.mkdir(parents=True)
atomic_json(args.output/'agreement.json',{'statistics':agreement({k:v['verdict'] for k,v in a.items()},{k:v['verdict'] for k,v in b.items()}),'planned_items':len(templates),'shared':len(shared),'reviewer_a':len(a),'reviewer_b':len(b)})
atomic_json(args.output/'adjudication-pending.json',disagreements)
print('Actual annotations validated; disagreement adjudication remains a human task')
