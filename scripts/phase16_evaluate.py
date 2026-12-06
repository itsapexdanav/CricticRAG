"""Attach evaluation-only labels after all inference/decisions are checkpointed."""
from pathlib import Path
from copy import deepcopy
from collections import Counter
import json,sys,random,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase16.evaluation import overlap_counts,aggregate_detection,summarize
from evaluation.paired_metrics import span_metrics,bootstrap_paired,ratio
from metrics.phase15 import score
from experiments.storage import atomic_json
from pipeline.schemas import content_hash

base=Path('results/development/phase16');read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
root=base/'comparison-v1'
if root.exists():raise FileExistsError('Comparison immutable; select new version')
rows=read(base/'controlled-v2/result-inference-only.json');gold={r['id']:r for r in read(base/'dataset-v1/evaluation-only.json')}
old={r['id']:r for r in read('results/development/phase15/comparison-v2/result.json') if r['dataset']=='ragtruth'}
mini=read(base/'minicheck-v1/predictions.json') if (base/'minicheck-v1/predictions.json').exists() else {}
for r in rows:
    if mini:
        r['conditions']['MiniCheck-adapted']=read(base/'minicheck-v1/branches.json')[r['id']]
        rating=read(base/'minicheck-v1/answer-evaluation.json')[r['id']]
        if 'completeness' in rating:r['answer_evaluation']['MiniCheck-adapted']=rating
    r['dataset_record']={**{k:v for k,v in r.items() if k in ['original_prompt','source_id','task_type','generating_model']},'annotations':gold[r['id']]['annotations']}
    cs=r['claims'];reference=[c['independent'] for c in cs];r['development_reference']=reference;r['historical_reference']=old[r['id']]['historical_reference'] if r['id'] in old else None
    for name,b in r['conditions'].items():
        b['metrics']=score(cs,reference,b['actual_present_ids'],b.get('qualified_claim_ids',[]))
        if r['id'] in old:b['historical_reference_metrics']=score(cs,r['historical_reference'],b['actual_present_ids'],b.get('qualified_claim_ids',[]))
        word_count=len(b['answer'].split());interval=re.search(r'(\d+)\s*[-–]\s*(\d+)\s+words',r['original_prompt'],re.I)
        maximum=re.search(r'(?:within|under|at most)\s+(\d+)\s+words',r['original_prompt'],re.I)
        limits=[int(interval[1]),int(interval[2])] if interval else [0,int(maximum[1])] if maximum else None
        b['task_compliance']={'word_count':word_count,'requested_word_range':limits,'word_limit_satisfied':limits[0]<=word_count<=limits[1] if limits else None,'format_and_content_compliance':'human pending'}
    predicted={name:[(c['start'],c['end']) for c in cs if next(j for j in r['policy_judgments'][name]['judgments'] if j['claim_id']==c['claim_id'])['verdict'] in {'UNSUPPORTED','CONTRADICTED'}] for name in ['E4','E8','E9']}
    predicted['E10']=[(s['start'],s['end']) for s in r['localization']['spans']]
    predicted['E11']=[tuple(span) for span in r['conditions']['E11']['removed_original_spans']]
    if r['id'] in mini:predicted['MiniCheck-adapted']=[(c['start'],c['end']) for c in cs if mini[r['id']][c['claim_id']]['supported'] is False]
    r['predicted_spans']=predicted;r['detection']={}
    for name,spans in predicted.items():
        m=span_metrics(r['original_response'],gold[r['id']]['annotations'],spans)
        m['exact_span_f1']=ratio(2*m['exact_span_precision']['numerator'],m['exact_span_precision']['denominator']+m['exact_span_recall']['denominator'])
        m.update({f'overlap_{threshold}':overlap_counts(gold[r['id']]['annotations'],spans,threshold) for threshold in [.1,.5]});r['detection'][name]=m
    r['human_validation']='pending; original-response annotation spans are human, normalized claim labels are automated'
    r['claim_detection_source_overlap_proxy']={}
    for name in ['E4','E8','E9']:
        from evaluation.paired_metrics import classification
        truth=[any(max(c['start'],g['start'])<min(c['end'],g['end']) for g in gold[r['id']]['annotations']) for c in cs]
        predicted=[j['verdict'] in {'UNSUPPORTED','CONTRADICTED'} for j in r['policy_judgments'][name]['judgments']]
        r['claim_detection_source_overlap_proxy'][name]=classification(truth,predicted)
root.mkdir(parents=True)
manifest=read(base/'controlled-v2/manifest.json');manifest.update(run_id='phase16-comparison-v1',phase='phase16-development',derived_from=str(base/'controlled-v2'),evaluation_reference='Gemma3 automated; original human spans only for original response detection',input_result_hash=content_hash(rows))
atomic_json(root/'manifest.json',manifest);atomic_json(root/'result.json',rows)
fallback_ids={v['id'] for v in read(base/'extraction-v1/common-population-v2-provenance.json')['fallbacks']}
groups={'All':rows,**{task:[r for r in rows if r['task_type']==task] for task in sorted({r['task_type'] for r in rows})},'Original5':[r for r in rows if r['id'] in old],'New15':[r for r in rows if r['id'] not in old],
 'ExtractionFallback':[r for r in rows if r['id'] in fallback_ids],'NoExtractionFallback':[r for r in rows if r['id'] not in fallback_ids]}
result={}
for group,selected in groups.items():
    value={'records':len(selected),'claims':sum(len(r['claims']) for r in selected),'correction':summarize(selected),'detection':aggregate_detection(selected),'paired':{},'original_groups':len({r['source_id'] for r in selected})}
    value['verifier_states']={name:dict(Counter(j['verdict'] for r in selected for j in r['policy_judgments'][name]['judgments'])) for name in ['E4','E8','E9','independent']}
    value['localization_execution']={'completed':sum(r['localization']['status']=='completed' for r in selected),'invalid':sum(r['localization']['status']=='INVALID' for r in selected),'planned':len(selected)}
    value['detection_uncertainty']={}
    for name,detector in value['detection'].items():
        rates=[r['detection'][name]['exact_span_f1'] for r in selected if name in r['detection']]
        defined=[v['value'] for v in rates if v['value'] is not None]
        detector['exact_span_f1']={'micro':ratio(sum(v['numerator'] for v in rates),sum(v['denominator'] for v in rates)),'macro':sum(defined)/len(defined) if defined else None,'eligible':len(defined),'planned':len(rates)}
        value['detection_uncertainty'][name]={}
        for metric in ['character_f1','response_f1']:
            pairs=[]
            for r in selected:
                if name not in r['detection']:continue
                v=r['detection'][name]
                if metric=='character_f1':pairs.append((v['character_f1']['numerator'],v['character_f1']['denominator']))
                else:
                    truth=v['response_detection']['truth'];pred=v['response_detection']['predicted'];pairs.append((2*int(truth and pred),2*int(truth and pred)+int(truth!=pred)))
            rng=random.Random(16017);values=[]
            for _ in range(2000):
                sample=rng.choices(pairs,k=len(pairs));den=sum(v[1] for v in sample)
                if den:values.append(sum(v[0] for v in sample)/den)
            values.sort();value['detection_uncertainty'][name][metric]={'ci95':[values[int(.025*(len(values)-1))],values[int(.975*(len(values)-1))]] if values else None,'valid_replicates':len(values),'repetitions':2000,'source_groups':len(pairs),'seed':16017,'interpretation':'descriptive source-group interval'}
    if mini:
        observed=[j for r in selected for j in mini.get(r['id'],{}).values()]
        value['minicheck_coverage']={'planned_claims':sum(len(r['claims']) for r in selected),'scored_claims':sum(j['supported'] is not None for j in observed),'invalid_claims':sum(j['supported'] is None for j in observed)}
    for name in ['E8','E9','E11']:
        value['paired'][name]={}
        for key in ['supported_retention','fixed_denominator_residual_rate']:
            differences={r['source_id']:[r['conditions'][name]['metrics'][key]['value']-r['conditions']['E4']['metrics'][key]['value']] for r in selected if all(r['conditions'][c]['metrics'][key]['value'] is not None for c in [name,'E4'])}
            value['paired'][name][key]=bootstrap_paired(differences,seed=16017,repetitions=2000)
    value['micro_ratio_uncertainty']={};value['differences']={}
    conditions=value['correction']['datasets']['ragtruth']['conditions']
    frontier=[]
    eligible_conditions={n:b for n,b in conditions.items() if b['branch_coverage']['available']==len(selected)}
    for name,b in eligible_conditions.items():
        retention=b['metrics']['supported_retention']['micro']['value'];residual=b['metrics']['fixed_denominator_residual_rate']['micro']['value']
        if retention is None or residual is None:continue
        dominated=False
        for other,z in eligible_conditions.items():
            zr=z['metrics']['supported_retention']['micro']['value'];zb=z['metrics']['fixed_denominator_residual_rate']['micro']['value']
            if other!=name and zr is not None and zb is not None and zr>=retention and zb<=residual and (zr>retention or zb<residual):dominated=True
        if not dominated:frontier.append(name)
    value['descriptive_retention_residual_pareto']=frontier
    value['pareto_interpretation']='Two descriptive dimensions only; precision, utility, qualification, cost and uncertainty still constrain selection; no automatic winner'
    for name,summary in conditions.items():
        eligible=[r for r in selected if name in r['conditions']];value['micro_ratio_uncertainty'][name]={};value['differences'][name]={}
        for key in ['supported_retention','removal_precision_evaluable','removal_recall_evaluable','removal_f1_evaluable','fixed_denominator_residual_rate']:
            rng=random.Random(16017);values=[]
            pairs=[(r['conditions'][name]['metrics'][key]['numerator'],r['conditions'][name]['metrics'][key]['denominator']) for r in eligible]
            for _ in range(2000):
                sample=rng.choices(pairs,k=len(pairs));den=sum(v[1] for v in sample)
                if den:values.append(sum(v[0] for v in sample)/den)
            values.sort();value['micro_ratio_uncertainty'][name][key]={'ci95':[values[int(.025*(len(values)-1))],values[int(.975*(len(values)-1))]] if values else None,'valid_replicates':len(values),'repetitions':2000,'groups':len(pairs),'seed':16017,'interpretation':'descriptive development interval'}
            value['differences'][name][key]={}
            for comparator in ['E1','E4','E5']:
                if comparator not in conditions:continue
                if conditions[comparator]['branch_coverage']['available']!=len(eligible):continue
                x=summary['metrics'][key]['micro']['value'];y=conditions[comparator]['metrics'][key]['micro']['value']
                value['differences'][name][key][comparator]={'absolute':x-y if x is not None and y is not None else None,'relative':(x-y)/y if x is not None and y else None}
    value['hallucination_category_recall']={}
    for name in value['detection']:
        cats={g['label_type'] for r in selected for g in gold[r['id']]['annotations']}
        output={}
        for category in sorted(cats):
            hit=total=0
            for r in selected:
                predicted={i for a,b in r['predicted_spans'].get(name,[]) for i in range(a,b)}
                truth={i for g in gold[r['id']]['annotations'] if g['label_type']==category for i in range(g['start'],g['end'])}
                hit+=len(predicted&truth);total+=len(truth)
            output[category]={'overlapped_gold_characters':hit,'gold_characters':total,'recall':hit/total if total else None}
        value['hallucination_category_recall'][name]=output
    result[group]=value
atomic_json(root/'analysis.json',result)
agreement={}
for version,field in [('Phase1-frozen','historical_independent'),('Phase15-revised','independent')]:
    pairs=Counter()
    for r in groups['Original5']:
        prior={c['claim_id']:c[field]['verdict'] for c in old[r['id']]['claims']}
        for c in r['claims']:pairs[(prior[c['claim_id']],c['independent']['verdict'])]+=1
    agreement[version]={'same':sum(n for (a,b),n in pairs.items() if a==b),'total':sum(pairs.values()),'pairs':[{'old':a,'new':b,'count':n} for (a,b),n in pairs.items()],
      'interpretation':'Automated reference drift, not adjudicated error rate'}
atomic_json(root/'reference-drift.json',agreement)
overlap=deepcopy(groups['Original5'])
for r in overlap:
    for b in r['conditions'].values():b['metrics']=b['historical_reference_metrics']
atomic_json(root/'original5-frozen-reference.json',summarize(overlap))
events=read(base/'controlled-v2/events.json')+(read(base/'minicheck-v1/events.json') if mini else []);atomic_json(root/'events.json',events);atomic_json(root/'gpu_telemetry.json',read(base/'controlled-v2/gpu_telemetry.json')+(read(base/'minicheck-v1/gpu_telemetry.json') if mini else []))
calls=[e['raw_model_response'] for e in events if 'raw_model_response' in e]
cost={}
for stage in sorted({e['stage'] for e in events}):
    stage_events=[e for e in events if e['stage']==stage and 'raw_model_response' in e];observations=[e['raw_model_response'] for e in stage_events];duration=sum(q['latency_seconds'] for q in observations)
    cost[stage]={'calls':len(observations),'responses':len({e['record_id'] for e in stage_events}), 'call_seconds':duration,
       'responses_per_second_excluding_stage_overhead':len({e['record_id'] for e in stage_events})/duration if duration else None,
       'backend_load_seconds':sum(q['load_seconds'] for q in observations),'completion_tokens':sum(q['usage']['completion_tokens'] for q in observations),
       'mean_tokens_per_second':sum(q['tokens_per_second'] for q in observations if q['tokens_per_second'] is not None)/sum(q['tokens_per_second'] is not None for q in observations) if any(q['tokens_per_second'] is not None for q in observations) else None,
       'parse_or_output_retry_count':max(0,len(observations)-sum(len(r['claims']) for r in rows if not(stage=='E4' and r['id'] in old))) if stage in {'E4','E8','E9','independent'} else None}
gpu=read(root/'gpu_telemetry.json')
baseline_cost={}
if mini:
    values=[v for byclaim in mini.values() for v in byclaim.values()];elapsed=sum(v.get('seconds',0) for v in values)
    baseline_cost={'claims':len(values),'forward_windows':sum(len(v['windows']) for v in values),'claim_scoring_seconds':elapsed,'claims_per_second':len(values)/elapsed if elapsed else None,'dtype':'float16','device':'cuda:0','window_tokens':2048,
      'stage_telemetry':read(base/'minicheck-v1/gpu_telemetry.json')}
atomic_json(root/'cost.json',{'stages':cost,'minicheck_tensor_cost':baseline_cost,'full_gpu_calls':sum(c['placement_before']['size_vram']>=c['placement_before']['size'] and c['placement_after']['size_vram']>=c['placement_after']['size'] for c in calls),'calls':len(calls),
 'sampled_peak_device_bytes':max([c['gpu_telemetry']['peak_device_used_bytes'] for c in calls]+[g['peak_device_used_bytes'] for g in gpu]),'original_generation':'reused original corpus responses, no new generation or retrieval','hardware':manifest['hardware']})
print('Evaluated',len(rows),'records; task-specific and original5/new15 results saved')
