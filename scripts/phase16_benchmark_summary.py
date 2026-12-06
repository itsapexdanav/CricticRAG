"""Reference-versioned capability summary; no model calls or qualification tuning."""
from pathlib import Path
from collections import Counter
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.storage import atomic_json
base=Path('results/development/phase16');read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
expected={c['id']:c for split in ['prompt-development','qualification'] for c in read(base/f'capability-fixtures-v2/{split}.json')};report={}
for folder in sorted((base/'benchmark').glob('*')):
    path=folder/'qualification.json'
    if not path.exists():continue
    q=read(path);report[folder.name]={'artifact':q['artifact'],'results':{}}
    for mode,splits in q['results'].items():
        report[folder.name]['results'][mode]={}
        for split,result in splits.items():
            cases=result['cases'];correct=[v['judgment']['verdict']==expected[expected_id]['expected'] for v in cases for expected_id in [v['judgment']['claim_id']]]
            categories={cat:{'correct':sum(ok for v,ok in zip(cases,correct) if v['category']==cat),'total':sum(v['category']==cat for v in cases)} for cat in sorted({v['category'] for v in cases})}
            critical=sum(not ok and v['critical'] for v,ok in zip(cases,correct));invalid=sum(v['judgment']['verdict']=='INVALID' for v in cases)
            pairs={c['pair_id'] for cid,c in expected.items() if cid in {v['judgment']['claim_id'] for v in cases}}
            pair_success=sum(all(ok for v,ok in zip(cases,correct) if expected[v['judgment']['claim_id']]['pair_id']==pid) for pid in pairs)
            confusion=Counter((expected[v['judgment']['claim_id']]['expected'],v['judgment']['verdict']) for v in cases)
            events=q['events'];calls=[e['raw_model_response'] for e in events if 'raw_model_response' in e]
            report[folder.name]['results'][mode][split]={'correct':sum(correct),'total':len(cases),'critical_failures':critical,'invalid':invalid,'qualified':sum(correct)/len(cases)>=.95 and not critical and not invalid,
               'minimal_pairs_both_correct':pair_success,'minimal_pairs':len(pairs),'categories':categories,'confusion':[{'expected':a,'predicted':b,'count':n} for (a,b),n in confusion.items()],
               'cases':[{**v,'expected_v2':expected[v['judgment']['claim_id']]['expected'],'correct_v2':ok} for v,ok in zip(cases,correct)],
               'reference_version':'fixture-v2; old v1 raw outputs rescored, never reinferred','quote_attribution':'Exact anchor validation only; semantic attribution not independently established'}
    calls=[e['raw_model_response'] for e in q['events'] if 'raw_model_response' in e]
    report[folder.name]['cost']={'calls':len(calls),'call_seconds':sum(c['latency_seconds'] for c in calls),'peak_sampled_device_bytes':max(c['gpu_telemetry']['peak_device_used_bytes'] for c in calls),
       'full_gpu_calls':sum(c['placement_before']['size_vram']>=c['placement_before']['size'] and c['placement_after']['size_vram']>=c['placement_after']['size'] for c in calls),
       'parse_retries':sum(max(0,v['judgment'].get('attempts',1)-1) for splits in q['results'].values() for result in splits.values() for v in result['cases'])}
atomic_json(base/'capability-summary-v2.json',report)
print({name:{mode:{k:v for k,v in splits['qualification'].items() if k in ['correct','total','critical_failures','invalid','qualified']} for mode,splits in q['results'].items()} for name,q in report.items()})
