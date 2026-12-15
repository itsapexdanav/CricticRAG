"""Evaluate frozen decisions only after inference; old artifacts remain immutable."""
from pathlib import Path
from copy import deepcopy
from collections import Counter
import sys,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import *
from phase17.evaluation import detection,group_summary,complete_reference
from phase17.mechanisms import explicit_conflict
from critic.correction import selective_correction
from metrics.phase15 import score
from experiments.storage import atomic_json
root=BASE/'comparison-v1';rs=deepcopy(rows());replay=read(BASE/'replay-v1/results.json');e13=read(BASE/'inference-E13-v1/results.json');e16=read(BASE/'inference-E16-v1/results.json')
for r in rs:
    cs=r['claims'];r['conditions'].update(replay[r['id']]['conditions'])
    js13=[e13[r['id']+':'+c['claim_id']] for c in cs] if r['task_type']=='Summary' else deepcopy(r['policy_judgments']['E8']['judgments'])
    for j,c in zip(js13,cs):j['claim_id']=c['claim_id']
    js16=[{'claim_id':c['claim_id'],'verdict':'SUPPORTED' if e16[r['id']+':'+c['claim_id']]['supported'] else 'UNSUPPORTED'} for c in cs]
    for name,js in [('E13',js13),('E16',js16)]:
        branch=selective_correction(cs,js);branch.update(actual_present_ids=[c['claim_id'] for c in cs if c['text'] in branch['answer']],qualified_claim_ids=[])
        branch['reuse']='same E8 thirteen nonSummary records' if name=='E13' and r['task_type']!='Summary' else 'new registered inference'
        if name=='E16':branch['baseline']='Standalone binary specialized classifier, not a correction agreement gate; no contradiction/uncertainty distinctions'
        r['conditions'][name]=branch
        r['policy_judgments'][name]={'judgments':js}
        r['predicted_spans'][name]=[[c['start'],c['end']] for c,j in zip(cs,js) if j['verdict'] in {'UNSUPPORTED','CONTRADICTED'}]
    r['predicted_spans']['E14']=[[s['start'],s['end']] for s in replay[r['id']]['E14_predicted_spans']]
    r['predicted_spans']['E12']=[[c['start'],c['end']] for c in cs if next(d for d in r['conditions']['E12']['ledger'] if d['claim_id']==c['claim_id'])['action']=='REMOVE']
    r['predicted_spans']['E12-source']=r['conditions']['E12-source']['removed_original_spans']
    # Correction deletion/withholding is not the same detector as bad-label projection.
    r['deletion_coverage_spans']={name:[[c['start'],c['end']] for c in cs if c['claim_id'] not in b['actual_present_ids']] for name,b in r['conditions'].items()}
    for name,b in r['conditions'].items():
        b['metrics']=score(cs,r['development_reference'],b['actual_present_ids'],b.get('qualified_claim_ids',[]))
        interval=re.search(r'(\d+)\s*[-–]\s*(\d+)\s+words',r['original_prompt'],re.I);maximum=re.search(r'(?:within|under|at most)\s+(\d+)\s+words',r['original_prompt'],re.I)
        limit=[int(interval[1]),int(interval[2])] if interval else [0,int(maximum[1])] if maximum else None
        wc=len(b['answer'].split());b['task_compliance']={'word_count':wc,'requested_word_range':limit,'word_limit_satisfied':limit[0]<=wc<=limit[1] if limit else None,'semantic_compliance':'human pending'}
    r['detection']={n:detection(r['original_response'],r['dataset_record']['annotations'],spans) for n,spans in r['predicted_spans'].items()}
    r['deletion_span_detection']={n:detection(r['original_response'],r['dataset_record']['annotations'],spans) for n,spans in r['deletion_coverage_spans'].items()}
save(root/'result.json',rs)
original={r['id'] for r in read('results/development/phase15/comparison-v2/result.json') if r['dataset']=='ragtruth'}
fallback={r['id'] for r in rs if any(c.get('extraction_model')=='deterministic-source-only' for c in r['claims'])}
groups={'All':rs,'Original5':[r for r in rs if r['id'] in original],'New15':[r for r in rs if r['id'] not in original],
 **{t:[r for r in rs if r['task_type']==t] for t in ['QA','Data2txt','Summary']},'Clean':[r for r in rs if not r['dataset_record']['annotations']],
 'HumanAnnotatedBad':[r for r in rs if r['dataset_record']['annotations']],'ExtractionFallback':[r for r in rs if r['id'] in fallback],'NoExtractionFallback':[r for r in rs if r['id'] not in fallback]}
analysis={name:group_summary(selected) for name,selected in groups.items()}
save(root/'analysis.json',analysis)
references={};old={r['id']:r for r in read('results/development/phase15/comparison-v2/result.json') if r['dataset']=='ragtruth'}
for name,field in [('Phase1-frozen','historical_independent'),('Phase15-revised','independent'),('Phase16-Gemma3','independent')]:
    subset=deepcopy(groups['Original5']);transitions=Counter()
    for r in subset:
        source=old[r['id']]['claims'] if name!='Phase16-Gemma3' else r['claims']
        reference=[c[field] for c in source];current={j['claim_id']:j['verdict'] for j in r['development_reference']}
        for j in reference:transitions[(j['verdict'],current[j['claim_id']])]+=1
        for b in r['conditions'].values():b['metrics']=score(r['claims'],reference,b['actual_present_ids'])
    references[name]={'scope':'sameOriginal5/42claims','summary':group_summary(subset)['correction'],'transitions_to_Phase16':[{ 'from':a,'to':b,'count':n} for (a,b),n in transitions.items()]}
# Exhaustive one-binary-label perturbation: influence diagnostic, never a new truth set.
perturb=[]
for r0 in rs:
    for c0 in r0['claims']:
        totals={n:Counter() for n in ['E8','E9']}
        for r in rs:
            ref=deepcopy(r['development_reference'])
            if r['id']==r0['id']:
                for j in ref:
                    if j['claim_id']==c0['claim_id']:j['verdict']='UNSUPPORTED' if j['verdict']=='SUPPORTED' else 'SUPPORTED'
            for n in totals:totals[n].update(counts(r['claims'],ref,r['conditions'][n]['actual_present_ids']))
        f1={n:2*t['tp']/(2*t['tp']+t['fp']+t['fn']) if 2*t['tp']+t['fp']+t['fn'] else None for n,t in totals.items()}
        perturb.append({'record_id':r0['id'],'claim_id':c0['claim_id'],'removal_f1':f1})
save(root/'reference-sensitivity.json',{'actual_references':references,'single_label_flip_influence':perturb,'human_reference':{'available':False,'reviewed':0,'adjudicated':0,'metrics':None},'revised_natural_reference':'none promoted; old labels preserved; no agent diagnosis substituted'})
save(root/'manifest.json',{'schema_version':'2.0','phase':'phase17-development','run_id':'phase17-comparison-v1','records':[{'id':r['id'],'dataset':'ragtruth','source_id':r['source_id']} for r in rs],
 'registration_sha256':sha(BASE/'registration-v1.json'),'parent_result_sha256':sha(OLD/'comparison-v1/result.json'),'diagnostic_only':True,'models':read(OLD/'controlled-v2/manifest.json')['models'],'hardware':read(OLD/'controlled-v2/manifest.json')['hardware'],'human_validation':'pending'})
print('Compared',sum(len(r['conditions']) for r in rs),'actual branches across10groups; references and186single-label influence checks')
