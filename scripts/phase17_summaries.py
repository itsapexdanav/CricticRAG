"""Summarize actual new qualification and computational evidence."""
from pathlib import Path
from collections import Counter
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import *
semantic=read(BASE/'fixtures-v1/semantic.json');answer_cases=read(BASE/'fixtures-v1/answers.json');qualification={}
for stage in ['qwen-qualification','gemma-qualification','E16']:
    result=read(BASE/('inference-'+stage+'-v1/results.json'));splits={}
    for split in ['development','qualification']:
        fs=[f for f in semantic if f['split']==split];details=[]
        for f in fs:
            value=result[f['id']];predicted=('SUPPORTED' if value['supported'] else 'NON_SUPPORT') if stage=='E16' else value['verdict']
            expected=('SUPPORTED' if f['expected']=='SUPPORTED' else 'NON_SUPPORT') if stage=='E16' else f['expected']
            details.append({'id':f['id'],'category':f['category'],'expected':expected,'predicted':predicted,'correct':predicted==expected,'critical':f['critical'],
              'error_kind':'none' if predicted==expected else 'deferral' if predicted=='UNCERTAIN' else 'false_assertion_or_state_error'})
        correct=sum(d['correct'] for d in details);critical=sum(d['critical'] and not d['correct'] for d in details);invalid=sum(d['predicted']=='INVALID' for d in details)
        splits[split]={'correct':correct,'total':len(fs),'accuracy':correct/len(fs),'critical_errors':critical,'invalid':invalid,'gate_numerically_passed':correct/len(fs)>=.95 and critical==invalid==0,
          'per_category':{c:{'correct':sum(d['correct'] for d in details if d['category']==c),'total':sum(d['category']==c for d in details)} for c in sorted({f['category'] for f in fs})},'details':details}
    qualification[stage]={'contract':'binary_support_non_support' if stage=='E16' else 'four_state','splits':splits,'independent_fixture_review':False,'scientifically_qualified':False}
result=read(BASE/'inference-evaluator-v1/results.json');judged=[]
for f in answer_cases:
    v=result[f['id']];checks={k:(v.get(k.rsplit('_',1)[0]) is not None and (v[k.rsplit('_',1)[0]]<=bound if k.endswith('_max') else v[k.rsplit('_',1)[0]]>=bound)) for k,bound in f['checks'].items()}
    judged.append({'id':f['id'],'split':f['split'],'kind':f['kind'],'checks':checks,'passed':all(checks.values()),'ratings':{k:v.get(k) for k in ['relevance','completeness','evidence_faithfulness','coherence','usefulness']}})
qualification['answer_evaluator']={'authority':'provisional authored criterion bounds; not human validation','by_split':{s:{'passes':sum(j['passed'] for j in judged if j['split']==s),'total':sum(j['split']==s for j in judged)} for s in ['development','qualification']},'details':judged,
 'presentations':{k:v for k,v in result.items() if k.startswith('presentation-')},'counterbalanced_order':read(BASE/'inference-order-v1/results.json'),
 'limitations':'First four presentation prompts are identical deterministic repeats; six additional counterbalanced calls vary opaque position and execution order jointly. Single-answer judging has no conversational carryover. No comprehensive bias estimate.'}
save(BASE/'qualification-summary.json',qualification)
cost={};allcalls=[]
for stage in ['qwen-qualification','gemma-qualification','evaluator','E13','order']:
    root=BASE/('inference-'+stage+'-v1');events=read(root/'events.json');calls=[e['raw_model_response'] for e in events if 'raw_model_response' in e]
    full=sum(c['placement_before']['size_vram']>=c['placement_before']['size'] and c['placement_after']['size_vram']>=c['placement_after']['size'] for c in calls)
    gpu=read(root/'gpu_telemetry.json')
    cost[stage]={'calls':len(calls),'full_gpu_calls':full,'call_seconds':sum(c['latency_seconds'] for c in calls),'input_tokens':sum(c['usage']['prompt_tokens'] for c in calls),
      'output_tokens':sum(c['usage']['completion_tokens'] for c in calls),'load_seconds':sum(c['load_seconds'] for c in calls),
      'mean_tokens_per_second':sum(c['tokens_per_second'] or 0 for c in calls)/len(calls) if calls else None,
      'stage_seconds':sum(g['seconds'] for g in gpu),'sampled_peak_device_bytes':max([g['peak_device_used_bytes'] for g in gpu] or [0]),'telemetry_path':str(root/'gpu_telemetry.json')}
    allcalls.extend(calls)
t5=read(BASE/'inference-E16-v1/results.json');gpu=read(BASE/'inference-E16-v1/gpu_telemetry.json')
cost['E16']={'pairs':len(t5),'windows':sum(len(v['windows']) for v in t5.values()),'tensor_forward_seconds':sum(v['seconds'] for v in t5.values()),'input_tokens':sum(w['input_tokens'] for v in t5.values() for w in v['windows']),
 'parameters':next(iter(t5.values()))['parameters'],'all_parameters_cuda':all(v['parameter_devices']==['cuda:0'] and all(s.startswith('cuda:0') for s in v['buffer_devices']) for v in t5.values()),
 'stage_seconds':sum(g['seconds'] for g in gpu),'sampled_peak_device_bytes':max(g['peak_device_used_bytes'] for g in gpu),'dtype':'bfloat16','context':2048,'batch':1,'probabilities_calibrated':False}
save(BASE/'cost.json',{'stages':cost,'new_llm_calls':len(allcalls),'new_full_gpu_llm_calls':sum(v.get('full_gpu_calls',0) for v in cost.values()),'old_llm_calls_reused':1212,
 'peak_sampled_device_bytes':max(v['sampled_peak_device_bytes'] for v in cost.values()),'interpretation':'Device-wide sampled memory includes other allocations and can miss peaks; stage timing includes load/unload, calls do not; no cross-hardware speed claim'})
print('Saved fresh qualification, evaluator failure audit and actual CUDA/token/cost summaries')
