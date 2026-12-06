"""Derived Phase 1.5 statistics, sensitivity, errors and plots from persisted observations."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import random
from statistics import mean
import sys
import os
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from critic.correction import selective_correction
from metrics.phase15 import score,represented,summarize
from evaluation.paired_metrics import ratio,classification
from experiments.storage import atomic_json

root=Path('results/development/phase15/comparison-v2')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
rows=read(root/'result.json'); summaries={key:read(root/name) for key,name in [('frozen','summary-frozen-reference.json'),('revised','summary-v3.json')]}
analysis={'datasets':{},'nli_sensitivity':{},'aggregation_comparison':{},'judgment_agreement':{},'cost':{},'cases':[]}

def ci_count_pairs(pairs,seed=17,repetitions=2000):
    rng=random.Random(seed); values=[]
    for _ in range(repetitions):
        sample=rng.choices(pairs,k=len(pairs)); d=sum(t[1] for t in sample)
        if d: values.append(sum(t[0] for t in sample)/d)
    values.sort()
    return {'ci95':[values[int(.025*(len(values)-1))],values[int(.975*(len(values)-1))]] if values else None,
            'valid_replicates':len(values),'repetitions':repetitions,'clusters':len(pairs),'seed':seed}

for dataset in ['fiqa','ragtruth']:
    selected=[r for r in rows if r['dataset']==dataset]
    analysis['datasets'][dataset]={}
    for reference in ['frozen','revised']:
        field='historical_reference_metrics' if reference=='frozen' else 'metrics'
        group=summaries[reference]['datasets'][dataset]['conditions']
        metrics={}
        for condition,summary in group.items():
            metrics[condition]={'metrics':summary['metrics'],'confusion':summary['confusion_evaluable'],'abstention':summary['abstention'],
                'completeness':summary['completeness'],'qualified':summary['qualified'],'unknown_removed':summary['unknown_removed'],'uncertainty':{},'differences':{}}
            for key in ['supported_retention','fixed_denominator_residual_rate','removal_precision_evaluable','removal_f1_evaluable']:
                pairs=[(r['conditions'][condition][field][key]['numerator'],r['conditions'][condition][field][key]['denominator']) for r in selected]
                metrics[condition]['uncertainty'][key]=ci_count_pairs(pairs)
                value=summary['metrics'][key]['micro']['value']
                for base in ['E1','E5','E4','E4-P']:
                    baseline=group[base]['metrics'][key]['micro']['value']
                    metrics[condition]['differences'].setdefault(base,{})[key]={'absolute':value-baseline if value is not None and baseline is not None else None,
                        'relative':(value-baseline)/baseline if value is not None and baseline else None}
        # Pareto trade-off is descriptive across both residual and supported loss; precision/cost still required.
        nondominated=[]
        for c,a in metrics.items():
            x=a['metrics']['fixed_denominator_residual_rate']['micro']['value']; y=a['metrics']['supported_retention']['micro']['value']
            if x is None or y is None: continue
            dominated=False
            for other,b in metrics.items():
                bx=b['metrics']['fixed_denominator_residual_rate']['micro']['value']; by=b['metrics']['supported_retention']['micro']['value']
                if other!=c and bx is not None and by is not None and bx<=x and by>=y and (bx<x or by>y): dominated=True
            if not dominated: nondominated.append(c)
        analysis['datasets'][dataset][reference]={'conditions':metrics,'retention_residual_pareto':nondominated}
    for method in ['relevant_any','weighted','citation_guided','joint']:
        cm=Counter(); states=Counter()
        for r in selected:
            nli={c['claim_id']:c['audited_nli']['aggregates'][method] for c in r['claims']}
            branch=selective_correction(r['claims'],[c['critic'] for c in r['claims']],nli)
            result=score(r['claims'],r['historical_reference'],represented(r['claims'],branch['answer']))
            cm.update(result['confusion_evaluable']); states.update(v['verdict'] for v in nli.values())
        analysis['aggregation_comparison'].setdefault(dataset,{})[method]={'confusion_frozen_reference':dict(cm),'nli_states':dict(states),
            'supported_retention':ratio(cm['tn'],cm['tn']+cm['fp']),'residual_original_rate':ratio(cm['fn'],sum(cm.values())),
            'removal_precision_evaluable':ratio(cm['tp'],cm['tp']+cm['fp'])}
    for threshold in ['0.5','0.6','0.7','0.8','0.9','0.95']:
        cm=Counter()
        for r in selected:
            nli={c['claim_id']:c['audited_nli']['sensitivity'][threshold] for c in r['claims']}
            branch=selective_correction(r['claims'],[c['critic'] for c in r['claims']],nli)
            cm.update(score(r['claims'],r['historical_reference'],represented(r['claims'],branch['answer']))['confusion_evaluable'])
        analysis['nli_sensitivity'].setdefault(dataset,{})[threshold]={'confusion':dict(cm),'supported_retention':ratio(cm['tn'],cm['tn']+cm['fp']),
             'residual_original_rate':ratio(cm['fn'],sum(cm.values())),'removal_precision_evaluable':ratio(cm['tp'],cm['tp']+cm['fp'])}
    label_pairs=Counter((c['historical_independent']['verdict'],c['independent']['verdict']) for r in selected for c in r['claims'])
    analysis['judgment_agreement'][dataset]={'old_new_reference_pairs':[{'old':a,'new':b,'count':n} for (a,b),n in label_pairs.items()],
        'exact_agreement':ratio(sum(n for (a,b),n in label_pairs.items() if a==b),sum(label_pairs.values())),
        'primary_reference_disagreements':sum(c['critic']['verdict']!=c['independent']['verdict'] for r in selected for c in r['claims'])}
    if dataset=='ragtruth':
        detection={}
        for variant in selected[0]['detection_variants']:
            values=[r['detection_variants'][variant]['metrics'] for r in selected]
            detection[variant]={k:ratio(sum(v[k]['numerator'] for v in values),sum(v[k]['denominator'] for v in values)) for k in ['character_precision','character_recall','character_f1','exact_span_precision','exact_span_recall']}
            detection[variant]['response']=classification([v['response_detection']['truth'] for v in values],[v['response_detection']['predicted'] for v in values])
        analysis['datasets'][dataset]['detection']=detection
        projected=[]
        for r in selected:
            gold={i for a in r['dataset_record']['annotations'] for i in range(a['start'],a['end'])}
            for c in r['claims']:
                projected.append((bool(gold.intersection(range(c['start'],c['end']))),c['critic']['verdict'] in {'UNSUPPORTED','CONTRADICTED'}))
        analysis['datasets'][dataset]['claim_detection_source_overlap_proxy']=classification([a for a,b in projected],[b for a,b in projected])
for row in rows:
    for c in row['claims']:
        cid=c['claim_id']; actions={name:next((d['action'] for d in b['ledger'] if d['claim_id']==cid),None) for name,b in row['conditions'].items()}
        analysis['cases'].append({'record':row['id'],'dataset':row['dataset'],'claim_id':cid,'claim':c['text'],'source':c['original_text'],
            'old_reference':c['historical_independent'],'new_reference':c['independent'],'primary':c['critic'],
            'selected_critic':c['selected_critic'],'secondary':c['secondary'],'old_nli':c['nli']['verdict'],
            'audited_nli':c['audited_nli']['aggregates']['relevant_any'],'actions':actions,'localization':c['localization']})
events=read(root/'events.json'); calls=[e for e in events if 'raw_model_response' in e]
for stage in sorted({e['stage'] for e in calls}):
    responses=[e['raw_model_response'] for e in calls if e['stage']==stage]
    analysis['cost'][stage]={'calls':len(responses),'sum_call_seconds':sum(q['latency_seconds'] for q in responses),
        'mean_tokens_per_second':mean(q['tokens_per_second'] for q in responses if q['tokens_per_second'] is not None),
        'peak_sampled_vram_bytes':max(q['gpu_telemetry']['peak_device_used_bytes'] for q in responses),
        'full_resident_calls':sum(q['placement_before']['size_vram']>=q['placement_before']['size'] and q['placement_after']['size_vram']>=q['placement_after']['size'] for q in responses)}
analysis['gpu_stages']=[{k:v for k,v in event.items() if k!='samples'} for event in read(root/'gpu_telemetry.json')]
analysis['interpretation']='Development comparisons only; reference labels, thresholds and automated judges are uncalibrated; no significance or generalization claim.'
atomic_json(root/'analysis.json',analysis)
os.environ.setdefault('MPLCONFIGDIR',str(Path('.cache/matplotlib').resolve()))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
for dataset in ['fiqa','ragtruth']:
    data=analysis['datasets'][dataset]['frozen']['conditions']
    table=[]
    fig,ax=plt.subplots(figsize=(8,5),layout='constrained')
    for condition,value in data.items():
        x=value['metrics']['fixed_denominator_residual_rate']['micro']['value']; y=value['metrics']['supported_retention']['micro']['value']
        if x is not None and y is not None:
            ax.scatter([x],[y]); ax.annotate(condition,(x,y),xytext=(4,4),textcoords='offset points',fontsize=8)
        table.append({'condition':condition,'residual_original_rate':x,'supported_retention':y,
            'removal_precision_evaluable':value['metrics']['removal_precision_evaluable']['micro']['value'],
            'abstention':value['abstention']['value'],'completeness':value['completeness'],'qualified':value['qualified'],**value['confusion']})
    ax.set(xlabel='Residual bad claims / original evaluable claims',ylabel='Supported retention',ylim=(-.03,1.06),xlim=(-.01,.4),
           title=dataset.upper()+' development: frozen automated reference')
    fig.savefig(root/dataset/'tradeoff.png',dpi=200);fig.savefig(root/dataset/'tradeoff.svg');plt.close(fig)
    frame=pd.DataFrame(table);frame.to_csv(root/dataset/'policy-metrics.csv',index=False)
    (root/dataset/'policy-metrics.tex').write_text(frame.to_latex(index=False,na_rep='N/A'),encoding='utf-8')
print(json.dumps({d:{ref:analysis['datasets'][d][ref]['retention_residual_pareto'] for ref in ['frozen','revised']} for d in ['fiqa','ragtruth']},indent=2))
