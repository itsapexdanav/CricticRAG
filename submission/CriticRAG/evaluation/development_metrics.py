"""Explicit evaluable and complete-population metrics on actual answer representation."""
from __future__ import annotations
from collections import Counter
from statistics import mean
from evaluation.paired_metrics import ratio,bootstrap_paired

VALID={'SUPPORTED','UNSUPPORTED','CONTRADICTED'}
BAD={'UNSUPPORTED','CONTRADICTED'}

def represented(claims,answer,render_spans=None,baseline=False):
    output=[]
    for claim in claims:
        cid=claim['claim_id']
        if baseline:
            present=answer[claim['start']:claim['end']]==claim['original_text']
        elif render_spans is not None:
            span=render_spans.get(cid)
            present=bool(span) and answer[span[0]:span[1]]==claim['text']
        else:
            present=claim['text'] in answer
        if present: output.append(cid)
    return output

def score(claims,labels,present,qualified=()):
    ids={c['claim_id'] for c in claims}
    mapping={j['claim_id']:j['verdict'] for j in labels}
    kept=set(present); qualified=set(qualified)
    if len(ids)!=len(claims) or len(mapping)!=len(labels) or set(mapping)!=ids or not kept<=ids or not qualified<=kept:
        raise ValueError('Metric population/representation mismatch')
    valid={i for i in ids if mapping[i] in VALID}; supported={i for i in ids if mapping[i]=='SUPPORTED'}
    bad={i for i in ids if mapping[i] in BAD}; removed=ids-kept
    tp=len(removed&bad); fp=len(removed&supported); fn=len(kept&bad); tn=len(kept&supported)
    unknown_removed=len(removed-valid)
    result={'original_claim_count':len(ids),'retained_claim_count':len(kept),'qualified_count':len(qualified),
        'unknown_removed':unknown_removed,'reference_states':dict(Counter(mapping.values())),
        'confusion_evaluable':{'tp':tp,'fp':fp,'fn':fn,'tn':tn},
        'supported_retention':ratio(tn,len(supported)),'supported_loss':ratio(fp,len(supported)),
        'unqualified_supported_retention':ratio(len((kept-qualified)&supported),len(supported)),
        'baseline_unsupported_rate':ratio(len(bad),len(valid)),
        'final_unsupported_rate':ratio(fn,len(kept&valid)),
        'fixed_denominator_residual_rate':ratio(fn,len(valid)),
        'evaluation_coverage':ratio(len(valid),len(ids)),
        'removal_precision_evaluable':ratio(tp,tp+fp),'removal_recall_evaluable':ratio(tp,tp+fn),
        'removal_f1_evaluable':ratio(2*tp,2*tp+fp+fn),
        'removal_precision_complete':ratio(tp,tp+fp) if not unknown_removed else {'numerator':tp,'denominator':tp+fp+unknown_removed,'value':None,'reason':'Unknown removed reference labels'},
        'removal_f1_complete':ratio(2*tp,2*tp+fp+fn) if not unknown_removed else {'numerator':2*tp,'denominator':2*tp+fp+fn+unknown_removed,'value':None,'reason':'Unknown removed reference labels'},
        'removal_precision_bounds':[tp/(tp+fp+unknown_removed),(tp+unknown_removed)/(tp+fp+unknown_removed)] if tp+fp+unknown_removed else None}
    for state in ['UNSUPPORTED','CONTRADICTED','UNCERTAIN','INVALID']:
        population={i for i in ids if mapping[i]==state}
        result[state.lower()]={'original':len(population),'retained':len(population&kept),'removed':len(population&removed),'qualified':len(population&qualified)}
    return result

def summarize(rows):
    output={'metric_version':'phase15-v1','datasets':{},'reference':'automated development labels; human validation pending'}
    for dataset in sorted({r['dataset'] for r in rows}):
        selected=[r for r in rows if r['dataset']==dataset]
        out={'records':len(selected),'conditions':{}}
        for condition in sorted({k for r in selected for k in r['conditions']}):
            branches=[r['conditions'][condition] for r in selected if condition in r['conditions']]
            metrics={}
            keys=[k for k,v in branches[0]['metrics'].items() if isinstance(v,dict) and 'value' in v]
            for key in keys:
                values=[b['metrics'][key] for b in branches]
                known=[v for v in values if v['value'] is not None]
                # Keep raw numerators/denominators from ALL rows, including incomplete-reference rows.
                micro=ratio(sum(v['numerator'] for v in values),sum(v['denominator'] for v in values))
                if key.endswith('_complete') and any(b['metrics']['unknown_removed'] for b in branches): micro['value']=None
                metrics[key]={'micro':micro,'macro':mean(v['value'] for v in known) if known else None,
                              'eligible_records':len(known),'planned_records':len(selected)}
            out['conditions'][condition]={'metrics':metrics,'confusion_evaluable':dict(sum((Counter(b['metrics']['confusion_evaluable']) for b in branches),Counter())),
                'unknown_removed':sum(b['metrics']['unknown_removed'] for b in branches),
                'abstention':ratio(sum(b['abstained'] for b in branches),len(branches)),
                'empty_answers':sum(not b['answer'].strip() for b in branches),
                'qualified':sum(b['metrics']['qualified_count'] for b in branches),
                'retained':sum(b['metrics']['retained_claim_count'] for b in branches),
                'completeness':mean(r['answer_evaluation'][condition]['completeness'] for r in selected if condition in (r.get('answer_evaluation') or {})) if any(condition in (r.get('answer_evaluation') or {}) for r in selected) else None}
            differences={r.get('source_id') or r['id']:[r['conditions'][condition]['metrics']['fixed_denominator_residual_rate']['value']-r['conditions']['E1']['metrics']['fixed_denominator_residual_rate']['value']] for r in selected if r['conditions'][condition]['metrics']['fixed_denominator_residual_rate']['value'] is not None and r['conditions']['E1']['metrics']['fixed_denominator_residual_rate']['value'] is not None}
            out['conditions'][condition]['paired_residual_difference']=bootstrap_paired(differences)
        output['datasets'][dataset]=out
    return output
