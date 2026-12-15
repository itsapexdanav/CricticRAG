"""Blinded actual-answer and fixture-review materials; genuine import only."""
from pathlib import Path
import sys,random,hashlib,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import *
from evaluation.human_annotations import agreement
from experiments.storage import atomic_json
p=argparse.ArgumentParser();p.add_argument('--reviewer-a',type=Path);p.add_argument('--reviewer-b',type=Path);p.add_argument('--adjudication',type=Path);p.add_argument('--output',type=Path);args=p.parse_args()
root=BASE/'answer-human-v1';items=[];admin=[]
for r in read(BASE/'comparison-v1/result.json'):
    unique={}
    for policy,b in r['conditions'].items():
        key='A-'+hashlib.sha256(('phase17:'+r['id']+':'+b['answer']).encode()).hexdigest()[:20]
        if key not in unique:
            unique[key]={'item_id':key,'original_task':r['question'],'original_response':r['original_response'],'answer_to_review':b['answer'],'complete_evidence':r['evidence'],
              'instructions':'Judge factual consistency and completeness separately; abstention is not full completeness. Inspect preservation, coherence, usefulness, requested format and introduced errors. Quote evidence for disputed judgments.',
              'annotator':'','factual_consistency':'','completeness':None,'information_preservation':'','coherence':None,'usefulness':None,'task_compliance':'','introduced_errors':[],'evidence_quotes':[],'justification':''}
        admin.append({'item_id':key,'record_id':r['id'],'policy':policy})
    items.extend(unique.values())
random.Random(17023).shuffle(items)
for reviewer in ['A','B']:save(root/f'reviewer-{reviewer}.json',items)
save(root/'ADMIN-key.json',admin)
save(root/'status.json',{'actual_answer_items':len(items),'reviewers':2,'genuine_annotations':0,'agreement':None,'adjudicated':0,'blinding':'Explicit policies/model/reference hidden; length and formatting may reveal treatment','fidelity':'186 independent claim-fidelity items in human-v1; previous40paired extractor forms remain available'})
fixture_root=BASE/'fixture-review-v1';fixture_items=[];fixture_admin=[]
for f in read(BASE/'fixtures-v1/semantic.json'):
    key='F-'+hashlib.sha256(f['id'].encode()).hexdigest()[:20]
    fixture_items.append({'item_id':key,'premise':f['premise'],'claim':f['claim'],'reviewer':'','verdict':'','reason':'','evidence_quotes':[],'ambiguous':''})
    fixture_admin.append({'item_id':key,'fixture_id':f['id'],'provisional_expected':f['expected'],'critical':f['critical']})
for reviewer in ['A','B']:save(fixture_root/f'reviewer-{reviewer}.json',fixture_items)
save(fixture_root/'ADMIN-key.json',fixture_admin)
answer_fixture_items=[{'item_id':'J-'+hashlib.sha256(f['id'].encode()).hexdigest()[:20],'question':f['question'],'context':f['context'],'answer':f['answer'],
 'reviewer':'','factual_consistency':'','completeness':None,'coherence':None,'usefulness':None,'reason':'','ambiguous':''} for f in read(BASE/'fixtures-v1/answers.json')]
for reviewer in ['A','B']:save(fixture_root/f'reviewer-{reviewer}-answers.json',answer_fixture_items)
save(fixture_root/'status-v2.json',{'semantic_items':48,'answer_items':30,'independent_reviews':0,'labels_authoritative':False,'previous_status_preserved':'status.json'})
templates={i['item_id']:i for i in items};fields={'annotator','factual_consistency','completeness','information_preservation','coherence','usefulness','task_compliance','introduced_errors','evidence_quotes','justification'}
def validate(values,adjudication=False):
    out={};people=set()
    for v in values:
        key=v.get('item_id')
        if key not in templates or key in out:raise ValueError('Unknown/duplicate answer')
        if adjudication:
            if not v.get('adjudicator','').strip():raise ValueError('Real adjudicator required')
            v={**templates[key],**{k:v[k] for k in fields if k in v},'annotator':v['adjudicator']}
        if {k:t for k,t in v.items() if k not in fields}!={k:t for k,t in templates[key].items() if k not in fields}:raise ValueError('Answer source/template changed')
        if not v.get('annotator','').strip() or not v.get('justification','').strip():raise ValueError('Actual identity and justification required')
        people.add(v['annotator'])
        if v.get('factual_consistency') not in {'CONSISTENT','MIXED','INCONSISTENT','UNCERTAIN'}:raise ValueError('Actual factual assessment required')
        if v.get('information_preservation') not in {'YES','PARTIAL','NO','UNCERTAIN'} or v.get('task_compliance') not in {'YES','PARTIAL','NO','UNCERTAIN'}:raise ValueError('Preservation/compliance assessment required')
        for key_score in ['completeness','coherence','usefulness']:
            if type(v.get(key_score)) is not int or not 0<=v[key_score]<=4:raise ValueError('Separate0-4rubric ratings required')
        evidence={e['chunk_id']:e['text'] for e in v['complete_evidence']}
        for q in v.get('evidence_quotes',[]):
            if q.get('evidence_id') not in evidence or not q.get('quote') or q['quote'] not in evidence[q['evidence_id']]:raise ValueError('Untraceable evidence')
        if v['factual_consistency'] in {'MIXED','INCONSISTENT','UNCERTAIN'} and not(v['evidence_quotes'] or v['introduced_errors']):raise ValueError('Disputed answer needs traceable quote or identified addition')
        out[key]=v
    if len(people)!=1:raise ValueError('One real reviewer per submission')
    return out
if args.reviewer_a or args.reviewer_b or args.adjudication:
    if not args.output or args.output.exists():raise ValueError('New output directory required')
    if args.adjudication:
        resolved=validate(read(args.adjudication),True);save(args.output/'adjudicated-answers.json',{'authority':'actual supplied human adjudication','answers':resolved,'source_sha256':sha(args.adjudication),'template_sha256':sha(root/'reviewer-A.json')})
        status={'genuine_adjudicated_items':len(resolved),'reference_path':str(args.output/'adjudicated-answers.json')}
    else:
        if not(args.reviewer_a and args.reviewer_b):raise ValueError('Both independent submissions required')
        a=validate(read(args.reviewer_a));b=validate(read(args.reviewer_b))
        if {v['annotator'] for v in a.values()}&{v['annotator'] for v in b.values()}:raise ValueError('Independent reviewers required')
        shared=set(a)&set(b)
        report={key:agreement({k:v[key] for k,v in a.items()},{k:v[key] for k,v in b.items()}) for key in ['factual_consistency','information_preservation','task_compliance']}
        report['rubric_mean_absolute_difference']={key:sum(abs(a[k][key]-b[k][key]) for k in shared)/len(shared) if shared else None for key in ['completeness','coherence','usefulness']}
        save(args.output/'agreement.json',report)
        save(args.output/'adjudication-pending.json',[{'item_id':k,'reviewer_a':a[k],'reviewer_b':b[k],'adjudicator':'','factual_consistency':'','completeness':None,'information_preservation':'','coherence':None,'usefulness':None,'task_compliance':'','introduced_errors':[],'evidence_quotes':[],'justification':''} for k in sorted(shared)])
        save(args.output/'provenance.json',{'reviewer_a':sha(args.reviewer_a),'reviewer_b':sha(args.reviewer_b),'template':sha(root/'reviewer-A.json')})
        status={'genuine_reviewer_annotations':len(a)+len(b),'paired_items':len(shared),'agreement':report,'analysis_path':str(args.output),'adjudication':'pending real decision'}
    latest=read(BASE/'human-import-status.json') if (BASE/'human-import-status.json').exists() else {}
    latest['answers']=status;atomic_json(BASE/'human-import-status.json',latest)
print('Prepared actual outputs and fresh fixture reviews; genuine annotations remain0')
