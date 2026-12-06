"""Import only actual answer reviews and prepare disagreements for human adjudication."""
from pathlib import Path
import argparse,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from evaluation.human_annotations import agreement
from experiments.storage import atomic_json
p=argparse.ArgumentParser();p.add_argument('--reviewer-a',type=Path,required=True);p.add_argument('--reviewer-b',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
read=lambda p:[json.loads(line) for line in p.read_text(encoding='utf-8').splitlines() if line.strip()]
templates={v['item_id']:v for v in read(Path('results/development/phase16/human-answers-v1/reviewer-A-answers.jsonl'))}
def validate(path):
    out={}
    for v in read(path):
        if v['item_id'] not in templates or v['item_id'] in out:raise ValueError('Unknown/duplicate item')
        if not v['annotator'].strip():raise ValueError('Real annotator identity required')
        if v['correctness'] not in {'CORRECT','PARTIALLY_CORRECT','INCORRECT','UNCERTAIN'}:raise ValueError('Missing correctness judgment')
        for k in ['completeness_0_4','coherence_0_4']:
            if type(v.get(k)) is not int or not 0<=v[k]<=4:raise ValueError('Missing bounded rubric rating')
        if v.get('information_preserved') not in {'YES','PARTIAL','NO','UNCERTAIN'}:raise ValueError('Missing preservation rating')
        for err in v.get('introduced_errors',[]):
            if not err.get('quote') or err['quote'] not in templates[v['item_id']]['answer'] or not err.get('reason'):raise ValueError('Introduced error must quote reviewed answer and give reason')
        out[v['item_id']]=v
    return out
a,b=validate(args.reviewer_a),validate(args.reviewer_b)
if {v['annotator'] for v in a.values()}&{v['annotator'] for v in b.values()}:raise ValueError('Two independent annotators required')
shared=set(a)&set(b);keys=['correctness','completeness_0_4','coherence_0_4','information_preserved','task_compliance']
pending=[{'item_id':k,'reviewer_a':a[k],'reviewer_b':b[k],'adjudicator':'','adjudicated_ratings':{},'reason':''} for k in sorted(shared) if any(a[k].get(f)!=b[k].get(f) for f in keys)]
if args.output.exists():raise FileExistsError('Preserve earlier annotation analysis')
args.output.mkdir(parents=True)
atomic_json(args.output/'agreement.json',{'planned':len(templates),'paired':len(shared),'correctness':agreement({k:v['correctness'] for k,v in a.items()},{k:v['correctness'] for k,v in b.items()}),
 'rubrics':{f:{'exact_agreement':sum(a[k][f]==b[k][f] for k in shared)/len(shared) if shared else None,'mean_absolute_difference':sum(abs(a[k][f]-b[k][f]) for k in shared)/len(shared) if shared else None} for f in ['completeness_0_4','coherence_0_4']}})
atomic_json(args.output/'adjudication-pending.json',pending)
print('Real answer reviews validated; adjudication remains pending where reviewers differ')
