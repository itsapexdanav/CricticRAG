"""Phase 1.5 v2: complete F1 is unknown for any unknown original reference."""
from evaluation.development_metrics import represented,score as score_v1,summarize as summarize_v1

def score(claims,labels,present,qualified=()):
    if any(j['verdict'] not in {'SUPPORTED','UNSUPPORTED','CONTRADICTED','UNCERTAIN','INVALID'} for j in labels):
        raise ValueError('Unknown reference state')
    result=score_v1(claims,labels,present,qualified)
    unknown=sum(j['verdict'] in {'UNCERTAIN','INVALID'} for j in labels)
    result['unknown_original']=unknown
    # Retained unknowns can be false negatives. They affect F1 even when no unknown was removed.
    if unknown:
        cm=result['confusion_evaluable']
        result['removal_f1_complete']={'numerator':2*cm['tp'],
            'denominator':2*cm['tp']+cm['fp']+cm['fn']+unknown,'value':None,
            'reason':'Unknown original references may affect false negatives or removals; displayed denominator includes all unknowns'}
    return result

def summarize(rows):
    result=summarize_v1(rows)
    result['metric_version']='phase15-v2'
    for dataset,group in result['datasets'].items():
        for name,branch in group['conditions'].items():
            unknown=sum(r['conditions'][name]['metrics'].get('unknown_original',0) for r in rows if r['dataset']==dataset and name in r['conditions'])
            branch['unknown_original']=unknown
            if unknown: branch['metrics']['removal_f1_complete']['micro']['value']=None
    return result
