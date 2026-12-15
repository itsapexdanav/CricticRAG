"""Expand genuine human forms; never populate scientific human verdicts."""
from pathlib import Path
import sys,json,random,hashlib,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import *
from phase17.human import jsonl,validate,agreement_report,adjudicate
from phase17.evaluation import human_policy_metrics
from experiments.storage import atomic_json
p=argparse.ArgumentParser();p.add_argument('--reviewer-a',type=Path);p.add_argument('--reviewer-b',type=Path);p.add_argument('--adjudication',type=Path);p.add_argument('--output',type=Path);args=p.parse_args()
root=BASE/'human-v1';root.mkdir(exist_ok=True);ledger=read(BASE/'audit-v2/failure-ledger.json');lookup={(x['record_id'],x['claim_id']):x for x in ledger};items=[];admin=[]
for r in rows():
    for c in r['claims']:
        key='R-'+hashlib.sha256(('phase17:'+c['claim_id']).encode()).hexdigest()[:20];entry=lookup[r['id'],c['claim_id']]
        items.append({'item_id':key,'task_type':r['task_type'],'original_task':r['question'],'original_response':r['original_response'],
          'source_anchor':{'start':c['start'],'end':c['end'],'text':c['original_text']},'normalized_proposition':c['text'],'complete_evidence':r['evidence'],
          'instructions':'Judge source faithfulness, not external plausibility. Label extraction fidelity independently. Null means unknown; missing is not false. Cite exact evidence and explain uncertainty. An altered proposition must not be confused with an unsupported original assertion.',
          'annotator':'','verdict':'','evidence_quotes':[],'justification':'','extraction_fidelity':'','fidelity_reason':''})
        priority=any('reference_' in reason or reason=='original_human_span_overlap_proxy' for reason in entry['priority_reasons'])
        admin.append({'item_id':key,'record_id':r['id'],'claim_id':c['claim_id'],'priority':priority,'reasons':entry['priority_reasons'],'automated_reference':entry['automated_reference'],'judgments':entry['judgments']})
random.Random(17021).shuffle(items)
for reviewer in ['A','B']:save(root/f'reviewer-{reviewer}.json',items)
save(root/'ADMIN-key.json',admin)
priority={a['item_id'] for a in admin if a['priority']}
save(root/'ADMIN-priority-ids.json',sorted(priority))
save(root/'status.json',{'claims':len(items),'reviewers':2,'priority_items':len(priority),'genuine_annotations':0,'agreement':None,'adjudicated':0,
 'prior_answer_items':80,'prior_fidelity_items':40,'prior_forms':'../phase16/human-answers-v1','status':'pending genuine independent judgments','priority_sampling':'Disputes/human-overlap enrichment, never a full-population estimator'})
templates={v['item_id']:v for v in items}
if args.reviewer_a or args.reviewer_b or args.adjudication:
    if not args.output or args.output.exists():raise ValueError('A new versioned output directory is required')
    load=lambda p:read(p) if p.suffix=='.json' else jsonl(p)
    if args.adjudication:
        labels=adjudicate(load(args.adjudication),templates)
        save(args.output/'adjudicated-reference.json',{'authority':'genuine supplied human adjudication','labels':labels,'source_sha256':sha(args.adjudication),'template_sha256':sha(root/'reviewer-A.json')})
        mapped={a['item_id']:a for a in admin}
        population=read(BASE/'comparison-v1/result.json') if (BASE/'comparison-v1/result.json').exists() else rows()
        metrics=human_policy_metrics(population,{mapped[k]['claim_id']:v for k,v in labels.items()})
        save(args.output/'human-reference-policy-metrics.json',metrics)
        transitions={}
        for key,value in labels.items():
            previous=mapped[key]['automated_reference']['verdict'];pair=previous+' -> '+value['verdict'];transitions[pair]=transitions.get(pair,0)+1
        save(args.output/'automated-human-transitions.json',transitions)
        status={'genuine_adjudicated_items':len(labels),'reference_path':str(args.output/'adjudicated-reference.json'),'metrics_path':str(args.output/'human-reference-policy-metrics.json'),'transitions':transitions}
    else:
        if not(args.reviewer_a and args.reviewer_b):raise ValueError('Both independent submissions required')
        a=validate(load(args.reviewer_a),templates);b=validate(load(args.reviewer_b),templates)
        stats=agreement_report(a,b,templates)
        save(args.output/'agreement.json',stats)
        save(args.output/'provenance.json',{'reviewer_a_sha256':sha(args.reviewer_a),'reviewer_b_sha256':sha(args.reviewer_b),'template_sha256':sha(root/'reviewer-A.json')})
        save(args.output/'adjudication-pending.json',[{'item_id':key,'reviewer_a':a[key],'reviewer_b':b[key],'source':templates[key],
          'adjudicator':'','verdict':'','extraction_fidelity':'','evidence_quotes':[],'justification':'','fidelity_reason':''} for key in sorted(set(a)&set(b))])
        status={'genuine_reviewer_annotations':len(a)+len(b),'paired_items':len(set(a)&set(b)),'agreement':stats,'analysis_path':str(args.output),'adjudication':'pending real decision'}
    latest=read(BASE/'human-import-status.json') if (BASE/'human-import-status.json').exists() else {}
    latest['claims']=status;atomic_json(BASE/'human-import-status.json',latest)
print('186 blank independent claim/fidelity items and coordinator-only priorities; imported only explicit supplied submissions')
