"""Versioned additional estimands; preserve original comparison analysis."""
from pathlib import Path
from copy import deepcopy
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import *
from phase16.evaluation import aggregate_detection
rs=read(BASE/'comparison-v1/result.json');analysis=deepcopy(read(BASE/'comparison-v1/analysis.json'))
original={r['id'] for r in rows()[:5]};fallback={r['id'] for r in rs if any(c.get('extraction_model')=='deterministic-source-only' for c in r['claims'])}
groups={'All':rs,'Original5':[r for r in rs if r['id'] in original],'New15':[r for r in rs if r['id'] not in original],
 **{t:[r for r in rs if r['task_type']==t] for t in ['QA','Data2txt','Summary']},'Clean':[r for r in rs if not r['dataset_record']['annotations']],
 'HumanAnnotatedBad':[r for r in rs if r['dataset_record']['annotations']],'ExtractionFallback':[r for r in rs if r['id'] in fallback],'NoExtractionFallback':[r for r in rs if r['id'] not in fallback]}
for group,selected in groups.items():
    value=analysis[group];value['hallucination_category_recall']={};value['annotation_attribute_recall']={}
    for name in value['detection']:
        for field,target in [('label_type','hallucination_category_recall'),('implicit_true','annotation_attribute_recall')]:
            cats={g[field] for r in selected for g in r['dataset_record']['annotations']}
            value[target][name]={}
            for category in sorted(cats,key=str):
                hit=total=0
                for r in selected:
                    pred=union(r['predicted_spans'].get(name,[]));gold=union([(g['start'],g['end']) for g in r['dataset_record']['annotations'] if g[field]==category])
                    hit+=len(pred&gold);total+=len(gold)
                value[target][name][str(category)]=ratio(hit,total)
    value['correction_deletion_coverage_detection']=aggregate_detection([{**r,'detection':r['deletion_span_detection']} for r in selected])
    value['human_normalized_claim_reference']={'reviewed':0,'adjudicated':0,'correction_metrics':None,'reason':'pending genuine independent review; original human spans are not normalized-claim truth'}
    for name,review in value['review'].items():
        eligible=[r for r in selected if name in r['conditions']]
        blocked=sum(d.get('blocked_by_source_protection',False) for r in eligible for d in r['conditions'][name].get('ledger',[]))
        review['source_blocked_planned_removals_requiring_review']=blocked
        review['total_review_required']=review['review_required']+blocked
        review['review_required_rate']=ratio(review['total_review_required'],review['claims'])
        review['action_coverage']=ratio(review['claims']-review['total_review_required'],review['claims'])
        # Residuals include review-deferred bad claims; never filter them out.
        b=value['correction']['datasets']['ragtruth']['conditions'][name]
        review['residual_risk_all_represented']=b['metrics']['final_unsupported_rate']['micro']
    value['absolute_relative_differences']={}
    conditions=value['correction']['datasets']['ragtruth']['conditions']
    for name in ['E12','E12-source','E13','E16']:
        value['absolute_relative_differences'][name]={}
        for control in ['E1','E4','E8','E9','E5']:
            if control not in conditions or conditions[control]['branch_coverage']['available']!=conditions[name]['branch_coverage']['available']:continue
            value['absolute_relative_differences'][name][control]={}
            for key in ['supported_retention','removal_precision_evaluable','removal_recall_evaluable','removal_f1_evaluable','fixed_denominator_residual_rate']:
                a=conditions[name]['metrics'][key]['micro']['value'];b=conditions[control]['metrics'][key]['micro']['value']
                value['absolute_relative_differences'][name][control][key]={'absolute':a-b if a is not None and b is not None else None,'relative':(a-b)/b if a is not None and b else None}
save(BASE/'comparison-v1/analysis-v2.json',analysis)
save(BASE/'comparison-v1/analysis-v2-provenance.json',{'parent_sha256':sha(BASE/'comparison-v1/analysis.json'),'additions':'category/implicit_true recall; deletion coverage separated; human pending; absolute-relative comparisons; review coverage includes source-blocked authorized removals',
 'discrepancy':'v1 review counts only planned REVIEW_REQUIRED; v2 also counts planned REMOVE blocked by source protection as requiring review. Raw decisions, results and factual references remain unchanged.'})
print('Saved analysis-v2 with explicit review coverage, annotation sensitivity and independent deletion estimands')
