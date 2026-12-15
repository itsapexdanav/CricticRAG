"""Evaluation-only span utilities. Never imported by inference/correction."""
from evaluation.paired_metrics import classification,ratio,span_metrics
from metrics.phase15 import summarize as summarize_complete

def summarize(records):
    # Historical E5 exists only on Original5. Never silently call its 5-record result a20-record result.
    conditions=sorted({n for r in records for n in r['conditions']});out={'metric_version':'phase16-v1/phase15-v2','datasets':{'ragtruth':{'records':len(records),'conditions':{}}}}
    for name in conditions:
        selected=[{**r,'conditions':{k:v for k,v in r['conditions'].items() if k in {'E1',name}}} for r in records if name in r['conditions']]
        summary=summarize_complete(selected)['datasets']['ragtruth']['conditions'][name]
        summary['branch_coverage']={'available':len(selected),'planned':len(records)}
        out['datasets']['ragtruth']['conditions'][name]=summary
    return out

def overlap_counts(gold,predictions,threshold=.1):
    truth=[(s['start'],s['end']) for s in gold];pred=list(dict.fromkeys(tuple(s) for s in predictions))
    edges={i:[j for j,(c,d) in enumerate(truth) if max(0,min(b,d)-max(a,c))/max(1,max(b,d)-min(a,c))>=threshold] for i,(a,b) in enumerate(pred)}
    matched={}
    def assign(i,visited):
        for j in edges[i]:
            if j in visited:continue
            visited.add(j)
            if j not in matched or assign(matched[j],visited):matched[j]=i;return True
        return False
    for i in edges:assign(i,set())
    tp=len(matched);return {'tp':tp,'fp':len(pred)-tp,'fn':len(truth)-tp,'precision':ratio(tp,len(pred)),'recall':ratio(tp,len(truth)),'f1':ratio(2*tp,len(pred)+len(truth)),'iou_threshold':threshold,'matching':'maximum one-to-one bipartite'}

def aggregate_detection(records):
    names=sorted({name for r in records for name in r['detection']});result={}
    for name in names:
        values=[r['detection'][name] for r in records if name in r['detection']]
        result[name]={'records':len(values),'response':classification([v['response_detection']['truth'] for v in values],[v['response_detection']['predicted'] for v in values])}
        for key in ['character_precision','character_recall','character_f1','exact_span_precision','exact_span_recall']:
            vs=[v[key] for v in values];defined=[v['value'] for v in vs if v['value'] is not None]
            result[name][key]={'micro':ratio(sum(v['numerator'] for v in vs),sum(v['denominator'] for v in vs)),
               'macro':sum(defined)/len(defined) if defined else None,'eligible':len(defined),'planned':len(vs)}
        for label in ['overlap_0.1','overlap_0.5']:
            cm={k:sum(v[label][k] for v in values) for k in ['tp','fp','fn']}
            result[name][label]={**cm,'precision':ratio(cm['tp'],cm['tp']+cm['fp']),'recall':ratio(cm['tp'],cm['tp']+cm['fn']),'f1':ratio(2*cm['tp'],2*cm['tp']+cm['fp']+cm['fn'])}
        result[name]['clean_responses']=sum(not v['response_detection']['truth'] for v in values)
        result[name]['clean_false_positive_responses']=sum(not v['response_detection']['truth'] and v['response_detection']['predicted'] for v in values)
    return result
