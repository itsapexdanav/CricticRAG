"""Dataset-appropriate aggregation from saved predictions; no model inference."""
from pathlib import Path
from collections import Counter,defaultdict
from copy import deepcopy
import random,math,re
from .data import ROOT,read,save,sha
from experiments.storage import atomic_json
from metrics.phase15 import score
from phase16.evaluation import summarize,aggregate_detection,overlap_counts
from evaluation.paired_metrics import span_metrics,ratio
SEED=20261207
def binary_metrics(values):
    """Positive class: official non-supported; unresolved predictions stay separate."""
    cm=Counter({k:0 for k in ['tp','fp','fn','tn']});states=Counter();unclassified=Counter();correct=answered=0
    for v in values:
        truth=v['official_support_label']==0;state=v['verdict'];states[state]+=1
        if state not in {'SUPPORTED','UNSUPPORTED','CONTRADICTED'}:
            unclassified['positive' if truth else 'negative']+=1;continue
        predicted=state!='SUPPORTED';answered+=1;correct+=predicted==truth
        cm['tp' if truth and predicted else 'fn' if truth else 'fp' if predicted else 'tn']+=1
    n=len(values);positive=sum(v['official_support_label']==0 for v in values);negative=n-positive
    p=ratio(cm['tp'],cm['tp']+cm['fp']);recall=ratio(cm['tp'],cm['tp']+cm['fn']);specificity=ratio(cm['tn'],cm['tn']+cm['fp'])
    sensitivity_full=ratio(cm['tp'],positive);specificity_full=ratio(cm['tn'],negative)
    return {'positive_class':'non-supported (official label0)','records':n,'reference_positive':positive,'reference_negative':negative,'confusion_answered':dict(cm),'unclassified_by_reference':dict(unclassified),
      'raw_states':dict(states),'accuracy_full':ratio(correct,n),'balanced_accuracy_full':(sensitivity_full['value']+specificity_full['value'])/2 if positive and negative else None,
      'answered_accuracy':ratio(correct,answered),'answered_balanced_accuracy':(recall['value']+specificity['value'])/2 if recall['value'] is not None and specificity['value'] is not None else None,
      'answered_precision':p,'answered_recall':recall,'answered_f1':ratio(2*cm['tp'],2*cm['tp']+cm['fp']+cm['fn']),'answered_specificity':specificity,
      'sensitivity_full':sensitivity_full,'specificity_full':specificity_full,'classification_coverage':ratio(answered,n),
      'abstention_rate':ratio(states['UNCERTAIN'],n),'invalid_rate':ratio(states['INVALID'],n),'not_executed_rate':ratio(states['NOT_EXECUTED'],n),
      'interpretation':'Full accuracy/balanced accuracy count abstention/invalid as unsuccessful. Other classification P/R/F1 are answered-case metrics with explicit coverage; no forced binary mapping.'}
def grouped_ci(records,statistic,repetitions=2000):
    groups=defaultdict(list)
    for r in records:groups[r['source_id']].append(r)
    keys=sorted(groups);rng=random.Random(SEED);values=[]
    for _ in range(repetitions):
        sample=[r for k in rng.choices(keys,k=len(keys)) for r in groups[k]]
        value=statistic(sample)
        if value is not None and math.isfinite(value):values.append(value)
    values.sort()
    return {'ci95':[values[int(.025*(len(values)-1))],values[int(.975*(len(values)-1))]] if values else None,'valid_replicates':len(values),'repetitions':repetitions,'source_groups':len(keys),'seed':SEED,'interpretation':'descriptive source/document-group bootstrap; no superiority claim'}
def span_result(text,gold,pred):
    pred=list(dict.fromkeys(tuple(s) for s in pred));v=span_metrics(text,gold,pred)
    v['exact_span_f1']=ratio(2*v['exact_span_precision']['numerator'],v['exact_span_precision']['denominator']+v['exact_span_recall']['denominator'])
    v.update({f'overlap_{t}':overlap_counts(gold,pred,t) for t in [.1,.5]});return v
def ragtruth_result(rows,gold):
    rows=deepcopy(rows)
    for r in rows:
        cs=r['claims'];reference=r['predictions'].get('reference',[{'claim_id':c['claim_id'],'verdict':'UNCERTAIN','rationale':'No independent automated reference available'} for c in cs]);r['development_reference']=reference
        r['dataset_record']={'annotations':gold[r['id']]['annotations']};r['predicted_spans']={};r['detection']={}
        for name,branch in r['conditions'].items():
            if name=='E1':present=[c['claim_id'] for c in cs if r['original_response'][c['start']:c['end']]==c['original_text']]
            else:present=[c['claim_id'] for c in cs if c['text'] in branch['answer']]
            assert set(present)==set(branch['actual_present_ids'])
            branch['metrics']=score(cs,reference,present,branch.get('qualified_claim_ids',[]))
            wc=len(branch['answer'].split());interval=re.search(r'(\d+)\s*[-–]\s*(\d+)\s+words',r['original_prompt'],re.I);maximum=re.search(r'(?:within|under|at most)\s+(\d+)\s+words',r['original_prompt'],re.I)
            limits=[int(interval[1]),int(interval[2])] if interval else [0,int(maximum[1])] if maximum else None
            branch['task_compliance']={'word_count':wc,'word_limit':limits,'word_limit_satisfied':limits[0]<=wc<=limits[1] if limits else None,'semantic_compliance':'genuine human review pending'}
            if name=='E1':continue
            predictions=r['predictions'][name]
            bad=[v.get('supported') is False for v in predictions] if name=='MiniCheck' else [v['verdict'] in {'UNSUPPORTED','CONTRADICTED'} for v in predictions]
            spans=[(c['start'],c['end']) for c,b in zip(cs,bad) if b];r['predicted_spans'][name]=spans;r['detection'][name]=span_result(r['original_response'],gold[r['id']]['annotations'],spans)
        r['reference_authority']='Gemma3 automated diagnostic only; original human spans label original-response words, not normalized claims or corrected answers'
        covered={i for c in cs for i in range(c['start'],c['end']) if not r['original_response'][i].isspace()}
        r['extraction_proxies']={'source_character_coverage':ratio(len(covered),sum(not ch.isspace() for ch in r['original_response'])),
          'exact_anchor_count':sum(r['original_response'][c['start']:c['end']]==c['original_text'] for c in cs),'claims':len(cs),
          'duplicate_normalized_claims':len(cs)-len({c['text'].casefold() for c in cs}),'semantic_fidelity':'human pending; coverage/offsets do not establish meaning preservation'}
    groups={'All':rows,**{t:[r for r in rows if r['task_type']==t] for t in ['QA','Data2txt','Summary']},'Clean':[r for r in rows if not gold[r['id']]['annotations']],
      'HumanAnnotatedBad':[r for r in rows if gold[r['id']]['annotations']],'ExtractionFallback':[r for r in rows if r['extraction']['status']=='fallback'],'NoExtractionFallback':[r for r in rows if r['extraction']['status']!='fallback']}
    summary={}
    for name,selected in groups.items():
        if not selected:summary[name]={'records':0,'correction':None,'detection':{}};continue
        correction=summarize(selected);detect=aggregate_detection(selected)
        value={'records':len(selected),'claims':sum(len(r['claims']) for r in selected),'source_groups':len({r['source_id'] for r in selected}),'correction':correction,'detection':detect,
          'extraction_fallback_rate':ratio(sum(r['extraction']['status']=='fallback' for r in selected),len(selected)),'qualification':'failed semantic gate; exploratory evaluation','genuine_human_annotations':0,'intervals':{},'paired':{}}
        proxy=[r['extraction_proxies'] for r in selected]
        value['extraction_proxies']={'micro_source_character_coverage':ratio(sum(p['source_character_coverage']['numerator'] for p in proxy),sum(p['source_character_coverage']['denominator'] for p in proxy)),
          'exact_anchors':sum(p['exact_anchor_count'] for p in proxy),'claims':sum(p['claims'] for p in proxy),'duplicate_normalized_claims':sum(p['duplicate_normalized_claims'] for p in proxy),'semantic_fidelity':'not human validated'}
        for method,b in correction['datasets']['ragtruth']['conditions'].items():
            value['intervals'][method]={}
            for metric in ['supported_retention','removal_precision_evaluable','removal_recall_evaluable','removal_f1_evaluable','fixed_denominator_residual_rate']:
                value['intervals'][method][metric]=grouped_ci(selected,lambda sample,m=method,k=metric:ratio(sum(r['conditions'][m]['metrics'][k]['numerator'] for r in sample),sum(r['conditions'][m]['metrics'][k]['denominator'] for r in sample))['value'])
            value['paired'][method]={}
            for control in ['E1','E8','E9','MiniCheck']:
                if control not in correction['datasets']['ragtruth']['conditions']:continue
                x=b['metrics']['supported_retention']['micro']['value'];y=correction['datasets']['ragtruth']['conditions'][control]['metrics']['supported_retention']['micro']['value']
                paired={'retention_absolute':x-y if x is not None and y is not None else None,'retention_relative':(x-y)/y if x is not None and y else None}
                for key in ['supported_retention','fixed_denominator_residual_rate','removal_f1_evaluable']:
                    def difference(sample,m=method,c=control,k=key):
                        vals=[r['conditions'][m]['metrics'][k]['value']-r['conditions'][c]['metrics'][k]['value'] for r in sample if r['conditions'][m]['metrics'][k]['value'] is not None and r['conditions'][c]['metrics'][k]['value'] is not None]
                        return sum(vals)/len(vals) if vals else None
                    paired[key]={'mean_record_rate_difference':difference(selected),'interval':grouped_ci(selected,difference),'estimand':'paired mean of defined record-rate differences, not micro difference'}
                value['paired'][method][control]=paired
            b['paired_residual_difference']=value['paired'][method].get('E1',{}).get('fixed_denominator_residual_rate')
            b['review_required_rate']=ratio(sum(j.get('verdict')=='UNCERTAIN' for r in selected for j in r['predictions'].get(method,[])),sum(len(r['claims']) for r in selected))
            b['review_policy']='E8/E9 frozen policy withholds unresolved content; uncertainty notices do not remove residual errors'
            b['invalid_predictions']=sum(j.get('verdict')=='INVALID' or j.get('status')=='INVALID' for r in selected for j in r['predictions'].get(method,[]))
            limits=[r['conditions'][method]['task_compliance']['word_limit_satisfied'] for r in selected if r['conditions'][method]['task_compliance']['word_limit_satisfied'] is not None];b['word_limit_compliance']=ratio(sum(limits),len(limits))
        for method,d in detect.items():
            vals=[r['detection'][method] for r in selected];d['exact_span_f1']={'micro':ratio(sum(v['exact_span_f1']['numerator'] for v in vals),sum(v['exact_span_f1']['denominator'] for v in vals))}
            d['clean_false_positive_rate']=ratio(d['clean_false_positive_responses'],d['clean_responses'])
            d['character_f1_interval']=grouped_ci(selected,lambda sample,m=method:ratio(sum(r['detection'][m]['character_f1']['numerator'] for r in sample),sum(r['detection'][m]['character_f1']['denominator'] for r in sample))['value'])
        summary[name]=value
    return rows,summary
def aggrefact_result(rows,gold):
    output=[]
    for r in rows:
        for method in ['E8','E9','MiniCheck']:
            p=r['predictions'].get(method)
            if p is None:state='NOT_EXECUTED';raw=None
            else:
                raw=p[0];state=('SUPPORTED' if raw['supported'] is True else 'UNSUPPORTED' if raw['supported'] is False else 'INVALID') if method=='MiniCheck' else raw['verdict']
            output.append({**{k:r[k] for k in ['id','source_id','task_type','population','claim','evidence','dataset_revision']},'method':method,'verdict':state,
              'benchmark_prediction':'supported' if state=='SUPPORTED' else 'non-supported' if state in {'UNSUPPORTED','CONTRADICTED'} else 'abstention' if state=='UNCERTAIN' else 'invalid' if state=='INVALID' else 'not-executed',
              'official_support_label':gold[r['id']]['official_support_label'],'contamination_identifier':gold[r['id']]['contamination_identifier'],'raw_prediction':raw})
    summary={}
    for method in ['E8','E9','MiniCheck']:
        selected=[r for r in output if r['method']==method];overall=binary_metrics(selected)
        per={d:binary_metrics([r for r in selected if r['task_type']==d]) for d in sorted({r['task_type'] for r in selected})}
        macro={}
        for metric in ['accuracy_full','balanced_accuracy_full','answered_accuracy','answered_balanced_accuracy','answered_precision','answered_recall','answered_f1','answered_specificity','classification_coverage','abstention_rate','invalid_rate']:
            values=[v[metric]['value'] if isinstance(v[metric],dict) else v[metric] for v in per.values()]
            values=[v for v in values if v is not None]
            macro[metric]={'value':sum(values)/len(values) if values else None,'eligible_constituents':len(values),'planned_constituents':len(per),'estimand':'unweighted mean over defined constituent metrics'}
        summary[method]={'micro':overall,'macro':macro,'per_constituent':per,'intervals':{k:grouped_ci(selected,lambda sample,key=k:binary_metrics(sample)[key]['value'] if isinstance(binary_metrics(sample)[key],dict) else binary_metrics(sample)[key]) for k in ['accuracy_full','balanced_accuracy_full','answered_f1']}}
    paired={}
    for method in ['E9','MiniCheck']:
        by={r['id']:r for r in output if r['method']==method};base={r['id']:r for r in output if r['method']=='E8'}
        matched=[{'id':k,'source_id':base[k]['source_id'],'difference':int(by[k]['verdict'] in {'SUPPORTED','UNSUPPORTED','CONTRADICTED'} and (by[k]['verdict']=='SUPPORTED')==bool(by[k]['official_support_label']))-int(base[k]['verdict'] in {'SUPPORTED','UNSUPPORTED','CONTRADICTED'} and (base[k]['verdict']=='SUPPORTED')==bool(base[k]['official_support_label']))} for k in sorted(set(by)&set(base))]
        paired[method+'-E8']={'records':len(matched),'mean_accuracy_difference':sum(r['difference'] for r in matched)/len(matched),'interval':grouped_ci(matched,lambda sample:sum(r['difference'] for r in sample)/len(sample))}
    return output,{'methods':summary,'paired_accuracy':paired,'reference':'official benchmark support labels only','scope':'balanced sampled evaluation excluding RAGTruth; not complete official leaderboard'}
def cost(root):
    events=read(root/'events.json');calls=[e for e in events if 'raw_model_response' in e];stages={}
    for stage in sorted({e['stage'] for e in calls}):
        values=[e['raw_model_response'] for e in calls if e['stage']==stage]
        stages[stage]={'calls':len(values),'call_seconds':sum(v['latency_seconds'] for v in values),'input_tokens':sum(v['usage']['prompt_tokens'] for v in values),'output_tokens':sum(v['usage']['completion_tokens'] for v in values),
          'full_gpu_calls':sum(v['placement_before']['size_vram']>=v['placement_before']['size'] and v['placement_after']['size_vram']>=v['placement_after']['size'] for v in values)}
        seconds=stages[stage]['call_seconds']
        stages[stage]['calls_per_forward_second']=len(values)/seconds if seconds else None
        stages[stage]['mean_call_seconds']=seconds/len(values) if values else None
    telemetry=read(root/'gpu_telemetry.json');rows=read(root/'result-inference-only.json');mini=[j for r in rows for j in r['predictions'].get('MiniCheck',[])]
    return {'llm_stages':stages,'model_calls':len(calls),'full_gpu_model_calls':sum(s['full_gpu_calls'] for s in stages.values()),
      'MiniCheck':{'pairs':len(mini),'completed_pairs':sum(v.get('status')=='completed' for v in mini),'invalid_pairs':sum(v.get('status')!='completed' for v in mini),'windows':sum(len(v.get('windows',[])) for v in mini),'seconds':sum(v.get('seconds',0) for v in mini),'all_cuda':all(v.get('parameters_cuda') and v.get('buffers_cuda') for v in mini if v.get('status')=='completed'),
        'pairs_per_forward_second':sum(v.get('status')=='completed' for v in mini)/sum(v.get('seconds',0) for v in mini) if sum(v.get('seconds',0) for v in mini) else None},
      'stages':[{k:v[k] for k in ['stage','seconds','baseline_bytes','released_bytes','peak_device_used_bytes','peak_gpu_utilization_percent']} for v in telemetry],
      'peak_sampled_device_bytes':max([v['peak_device_used_bytes'] for v in telemetry] or [0]),'scope':'device-wide sampled memory, not exclusive allocation; stage runtime includes loading/unloading'}
def aggregate(dataset='all'):
    paths=sorted((ROOT/'runs').glob('*/*/result-inference-only.json'));completed=[]
    for p in paths:
        ds=p.parent.parent.name
        if dataset!='all' and ds!=dataset:continue
        values=read(p);gold={r['id']:r for r in read(ROOT/'datasets'/ds/'evaluation-only.json')}
        if ds=='ragtruth':result,summary=ragtruth_result(values,gold)
        else:result,summary=aggrefact_result(values,gold)
        target=ROOT/'evaluations'/ds/p.parent.name
        atomic_json(target/'result.json',result);atomic_json(target/'analysis.json',summary);atomic_json(target/'cost.json',cost(p.parent))
        atomic_json(target/'manifest.json',{'dataset':ds,'population':p.parent.name,'exploratory':True,'parent_sha256':sha(p),'reference_sha256':sha(ROOT/'datasets'/ds/'evaluation-only.json'),'protocol_sha256':sha(ROOT/'protocol.json'),'aggregation_code_sha256':sha(__file__)})
        completed.append(str(target))
    atomic_json(ROOT/'evaluation-index.json',{'evaluations':completed,'development_history':'results/development/phase17/comparison-v1','scientific_readiness':False})
    print('Aggregated saved evaluations:',completed)
