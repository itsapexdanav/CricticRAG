"""Explicit eligibility, reference uncertainty and source-group descriptive intervals."""
from collections import Counter
import random
from phase17.io import ratio,counts
from metrics.phase15 import score
from phase16.evaluation import aggregate_detection,overlap_counts,summarize
from evaluation.paired_metrics import span_metrics
METRICS=['supported_retention','supported_loss','removal_precision_evaluable','removal_recall_evaluable','removal_f1_evaluable','baseline_unsupported_rate','final_unsupported_rate','fixed_denominator_residual_rate','evaluation_coverage']
def complete_reference(claims,labels):
    lookup={v['claim_id']:v for v in labels}
    return [lookup.get(c['claim_id'],{'claim_id':c['claim_id'],'verdict':'UNCERTAIN'}) for c in claims]

def human_policy_metrics(records,labels_by_claim):
    """Actual imported labels only; unreviewed claims stay unknown for every policy."""
    output={}
    for r in records:
        reference=complete_reference(r['claims'],[{'claim_id':c['claim_id'],'verdict':labels_by_claim[c['claim_id']]['verdict']} for c in r['claims'] if c['claim_id'] in labels_by_claim])
        faithful=[c for c in r['claims'] if labels_by_claim.get(c['claim_id'],{}).get('extraction_fidelity')=='FAITHFUL']
        output[r['id']]={'all_original_claims':{n:score(r['claims'],reference,b['actual_present_ids']) for n,b in r['conditions'].items()},
          'faithful_reviewed_subset':{n:score(faithful,complete_reference(faithful,reference),set(b['actual_present_ids'])&{c['claim_id'] for c in faithful}) for n,b in r['conditions'].items()},
          'authority':'actual imported human labels; priority/partial review is not a full-population estimate'}
    return output
def detection(text,gold,pred):
    pred=list(dict.fromkeys(tuple(s) for s in pred));v=span_metrics(text,gold,pred)
    v['exact_span_f1']=ratio(2*v['exact_span_precision']['numerator'],v['exact_span_precision']['denominator']+v['exact_span_recall']['denominator'])
    v.update({f'overlap_{t}':overlap_counts(gold,pred,t) for t in [.1,.5]});return v
def intervals(pairs,repetitions=2000,seed=17017):
    if not pairs:return {'ci95':None,'valid_replicates':0,'source_groups':0}
    # Each row is a distinct source group; never resample individual claims.
    rng=random.Random(seed);values=[]
    for _ in range(repetitions):
        sample=rng.choices(pairs,k=len(pairs));den=sum(x[1] for x in sample)
        if den:values.append(sum(x[0] for x in sample)/den)
    values.sort()
    return {'ci95':[values[int(.025*(len(values)-1))],values[int(.975*(len(values)-1))]] if values else None,'valid_replicates':len(values),'repetitions':repetitions,'seed':seed,'source_groups':len(pairs),'interpretation':'descriptive inspected-development interval'}
def group_summary(rows):
    result={'records':len(rows),'claims':sum(len(r['claims']) for r in rows),'correction':summarize(rows),'detection':aggregate_detection(rows),'intervals':{},'paired':{},'review':{},'task_compliance':{}}
    for name in result['correction']['datasets']['ragtruth']['conditions']:
        selected=[r for r in rows if name in r['conditions']]
        result['intervals'][name]={key:intervals([(r['conditions'][name]['metrics'][key]['numerator'],r['conditions'][name]['metrics'][key]['denominator']) for r in selected]) for key in ['supported_retention','removal_precision_evaluable','removal_recall_evaluable','removal_f1_evaluable','fixed_denominator_residual_rate']}
        result['review'][name]={'claims':sum(len(r['claims']) for r in selected),'review_required':sum(d.get('action')=='REVIEW_REQUIRED' for r in selected for d in r['conditions'][name].get('ledger',[])),
          'review_required_rate_definition':'all original common claims; REVIEW_REQUIRED remains represented unless protected-output metadata explicitly differs'}
        limits=[r['conditions'][name]['task_compliance']['word_limit_satisfied'] for r in selected if r['conditions'][name]['task_compliance']['word_limit_satisfied'] is not None]
        result['task_compliance'][name]={'word_limits_satisfied':sum(limits),'word_limits_applicable':len(limits),'semantic_compliance':'human pending','answer_factual_consistency':'human pending; automated rubric rejected as reference','completeness':'human pending; old automated scores retained as history'}
        result['paired'][name]={}
        for comparator in ['E1','E4','E8','E9','E5']:
            common=[r for r in selected if comparator in r['conditions']]
            if len(common)!=len(selected):continue
            values={}
            for key in ['supported_retention','fixed_denominator_residual_rate','removal_f1_evaluable']:
                differences=[r['conditions'][name]['metrics'][key]['value']-r['conditions'][comparator]['metrics'][key]['value'] for r in common if r['conditions'][name]['metrics'][key]['value'] is not None and r['conditions'][comparator]['metrics'][key]['value'] is not None]
                rng=random.Random(17017);samples=sorted(sum(rng.choices(differences,k=len(differences)))/len(differences) for _ in range(2000)) if differences else []
                values[key]={'mean_record_rate_difference':sum(differences)/len(differences) if differences else None,'ci95':[samples[49],samples[1949]] if samples else None,'eligible_groups':len(differences),'planned_common_groups':len(common),'seed':17017}
            result['paired'][name][comparator]=values
    for name,d in result['detection'].items():
        scores=[r['detection'][name] for r in rows if name in r['detection']]
        d['exact_span_f1']={'micro':ratio(sum(x['exact_span_f1']['numerator'] for x in scores),sum(x['exact_span_f1']['denominator'] for x in scores))}
        d['character_f1_interval']=intervals([(x['character_f1']['numerator'],x['character_f1']['denominator']) for x in scores])
    return result
