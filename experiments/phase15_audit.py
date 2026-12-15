"""Independent reconstruction of historical smoke evidence; never reads held-out data."""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from statistics import mean


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def fraction(n, d):
    return {'numerator': n, 'denominator': d, 'value': n/d if d else None}


def reconstruct(rows):
    output={}
    traces=[]
    for dataset in ('fiqa','ragtruth'):
        selected=[r for r in rows if r['dataset']==dataset]
        counts=Counter()
        causes=Counter()
        states=Counter()
        intersections=predicted=gold=exact=gold_spans=pred_spans=0
        response=Counter()
        for row in selected:
            branch=row.get('conditions',{}).get('E5',{})
            ledger={c['claim_id']:c for c in branch.get('ledger',[])}
            for claim in row.get('claims',[]):
                cid=claim['claim_id']
                verdict=(claim.get('independent') or {}).get('verdict','MISSING')
                action=ledger.get(cid,{}).get('action','MISSING')
                # Recompute from text, independently of the stored metrics/retained list.
                present=claim['text'] in branch.get('answer','') if branch else False
                valid=verdict in {'SUPPORTED','UNSUPPORTED','CONTRADICTED'}
                bad=verdict in {'UNSUPPORTED','CONTRADICTED'}
                counts['claims']+=1
                counts['evaluable']+=valid
                counts['supported']+=verdict=='SUPPORTED'
                counts['unsupported']+=verdict=='UNSUPPORTED'
                counts['contradicted']+=verdict=='CONTRADICTED'
                counts['bad']+=bad
                counts['retained_supported']+=present and verdict=='SUPPORTED'
                counts['residual_bad']+=present and bad
                counts['retained_evaluable']+=present and valid
                counts['tp_removed']+=not present and bad
                counts['fp_removed']+=not present and verdict=='SUPPORTED'
                counts['fn_retained_bad']+=present and bad
                counts['unjudged_removed']+=not present and not valid
                counts['ledger_render_mismatch']+=(action=='retained')!=present if branch else False
                nli=claim.get('nli') or {}
                critic=(claim.get('critic') or {}).get('verdict','MISSING')
                state=f"{critic}/{nli.get('verdict','MISSING')}"
                states[state]+=1
                cause='not_reference_supported_loss'
                if verdict=='SUPPORTED' and not present:
                    if critic=='SUPPORTED':
                        cause='mandatory_nli_veto'
                        if nli.get('max_entailment',0)>=.8 and nli.get('max_contradiction',0)>=.2:
                            cause='mandatory_nli_veto_cross_window_conflict'
                    elif critic in {'UNSUPPORTED','CONTRADICTED'}:
                        cause='primary_reference_disagreement'
                    else:
                        cause='primary_uncertain_or_invalid_withholding'
                    causes[cause]+=1
                windows=nli.get('windows',[])
                traces.append({'record_id':row['id'],'dataset':dataset,'original_answer':row.get('draft',{}).get('text'),
                    'question':row.get('question'),'evidence':row.get('draft',{}).get('evidence',[]),'claim':claim,
                    'decision':ledger.get(cid),'final_answer':branch.get('answer'),'literal_claim_present_in_final':present,
                    'confirmed_mechanism':cause,'semantic_error_attribution':'unverified without adjudication; automated references may be wrong',
                    'nli_input':{'premise':'\n\n'.join(e['text'] for e in row.get('draft',{}).get('evidence',[])),
                                 'hypothesis':claim['text']},
                    'highest_entailment_window':max(windows,key=lambda w:w['entailment']) if windows else None,
                    'highest_contradiction_window':max(windows,key=lambda w:w['contradiction']) if windows else None})
            if dataset=='ragtruth':
                gs={(a['start'],a['end']) for a in row['dataset_record']['annotations']}
                ps={(c['start'],c['end']) for c in row.get('claims',[]) if (c.get('critic') or {}).get('verdict') in {'UNSUPPORTED','CONTRADICTED'}}
                gp={i for a,b in gs for i in range(a,b)}
                pp={i for a,b in ps for i in range(a,b)}
                intersections+=len(gp&pp); predicted+=len(pp); gold+=len(gp)
                exact+=len(gs&ps); gold_spans+=len(gs); pred_spans+=len(ps)
                response[('tp' if gp else 'fp') if pp else ('fn' if gp else 'tn')]+=1
        n=counts
        output[dataset]={'counts':dict(n),'supported_loss_mechanisms':dict(causes),'critic_nli_states':dict(states),
            'baseline_bad_rate':fraction(n['bad'],n['evaluable']),
            'supported_retention':fraction(n['retained_supported'],n['supported']),
            'residual_original_rate':fraction(n['residual_bad'],n['evaluable']),
            'final_bad_rate':fraction(n['residual_bad'],n['retained_evaluable']),
            'removal_precision_evaluable':fraction(n['tp_removed'],n['tp_removed']+n['fp_removed']),
            'removal_recall_evaluable':fraction(n['tp_removed'],n['bad']),
            'removal_f1_evaluable':fraction(2*n['tp_removed'],2*n['tp_removed']+n['fp_removed']+n['fn_retained_bad']),
            'complete_population_precision':None if n['unjudged_removed'] else fraction(n['tp_removed'],n['tp_removed']+n['fp_removed']),
            'abstention':fraction(sum(r.get('conditions',{}).get('E5',{}).get('abstained',False) for r in selected),len(selected)),
            'completeness':{c:mean(r['answer_evaluation'][c]['completeness'] for r in selected if r.get('answer_evaluation') and c in r['answer_evaluation']) if any(r.get('answer_evaluation') and c in r['answer_evaluation'] for r in selected) else None for c in ('E1','E5')}}
        if dataset=='ragtruth':
            output[dataset]['detection']={'response_counts':dict(response),'response_f1':fraction(2*response['tp'],2*response['tp']+response['fp']+response['fn']),
                'character_precision':fraction(intersections,predicted),'character_recall':fraction(intersections,gold),
                'character_f1':fraction(2*intersections,predicted+gold),'exact_span_precision':fraction(exact,pred_spans),'exact_span_recall':fraction(exact,gold_spans)}
    return output,traces


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=Path('results/development/phase15/audit-v1'))
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    hashes={}
    attempts={}
    for name in ['smoke-20261206-v2','smoke-20261206-v2r1','smoke-20261206-v2r2']:
        root=Path('results/smoke/paired')/name
        for path in root.rglob('*'):
            if path.is_file():
                hashes[path.as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
        rows=read(root/'result.json')
        metrics,traces=reconstruct(rows)
        attempts[name]={'status':dict(Counter(r['status'] for r in rows)),'reconstructed':metrics}
        if name.endswith('r2'):
            with (args.output/'claim-forensics.jsonl').open('x',encoding='utf-8') as sink:
                for row in traces:
                    sink.write(json.dumps(row,ensure_ascii=False)+'\n')
    (args.output/'historical-sha256.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
    (args.output/'reconstruction.json').write_text(json.dumps(attempts,indent=2),encoding='utf-8')
    print(json.dumps(attempts['smoke-20261206-v2r2'],indent=2))

if __name__=='__main__': main()
