"""Read-only analysis of persisted observations; writes derived analysis, never inference labels."""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
from statistics import mean,median

from evaluation.paired_metrics import ratio
from evaluation.statistical_tests import paired_binary
from experiments.storage import atomic_json


def percentile(values,p):
    if not values:
        return None
    values=sorted(values)
    index=(len(values)-1)*p
    low=int(index)
    high=min(low+1,len(values)-1)
    return values[low]+(values[high]-values[low])*(index-low)


def analyze(root: Path):
    records=json.loads((root/'result.json').read_text(encoding='utf-8'))
    events=json.loads((root/'events.json').read_text(encoding='utf-8'))
    telemetry=json.loads((root/'gpu_telemetry.json').read_text(encoding='utf-8')) if (root/'gpu_telemetry.json').exists() else []
    result={'datasets':{},'planned_records':len(records),'research_effectiveness':'not established by smoke'}
    for dataset in sorted({r['dataset'] for r in records}):
        rows=[r for r in records if r['dataset']==dataset]
        ids={r['id'] for r in rows}
        claims=[c for r in rows for c in r.get('claims',[])]
        labels=Counter((c.get('independent') or {}).get('verdict','MISSING') for c in claims)
        primary=Counter((c.get('critic') or {}).get('verdict','MISSING') for c in claims)
        pairable=[r for r in rows if {'E1','E5'}<=set(r.get('conditions',{})) and r['conditions']['E1']['metrics']['draft_unsupported_rate']['value'] is not None]
        calls=[e['raw_model_response'] for e in events if e['record_id'] in ids and 'raw_model_response' in e]
        latencies=[r['latency_seconds'] for r in calls]
        span_rows=[r['span_metrics'] for r in rows if r.get('span_metrics')]
        chars={}
        for metric in ['character_precision','character_recall','character_f1','exact_span_precision','exact_span_recall']:
            eligible=[r[metric] for r in span_rows]
            chars[metric]=ratio(sum(m['numerator'] for m in eligible),sum(m['denominator'] for m in eligible))
        result['datasets'][dataset]={'records':len(rows),'status':dict(Counter(r['status'] for r in rows)),
            'original_extracted_claims':len(claims),'independent_labels':dict(labels),'critic_labels':dict(primary),
            'contradicted_rate':ratio(labels['CONTRADICTED'],sum(labels[k] for k in ['SUPPORTED','UNSUPPORTED','CONTRADICTED'])),
            'span_micro':chars if span_rows else None,
            'response_mcnemar':paired_binary([r['conditions']['E1']['metrics']['residual_unsupported']>0 for r in pairable],
                                           [r['conditions']['E5']['metrics']['residual_unsupported']>0 for r in pairable]),
            'paired_records':len(pairable),'llm_calls':len(calls),
            'llm_latency':{'mean':mean(latencies) if latencies else None,'median':median(latencies) if latencies else None,'p95':percentile(latencies,.95)},
            'tokens_per_second':{'mean':mean(r['tokens_per_second'] for r in calls if r['tokens_per_second'] is not None) if any(r['tokens_per_second'] is not None for r in calls) else None},
            'per_call_peak_vram_bytes':max((r['gpu_telemetry']['peak_device_used_bytes'] for r in calls),default=None),
            'placement_checked_calls':len(calls),'full_gpu_calls':sum(r['placement_after']['size_vram']>=r['placement_after']['size'] for r in calls),
            'failures':[{'id':r['id'],'errors':r.get('errors',[])} for r in rows if r['status']!='completed'],
            'raw_independent_disagreements':[{'record_id':r['id'],'claim_id':c['claim_id'],'critic':(c.get('critic') or {}).get('verdict'),'independent':(c.get('independent') or {}).get('verdict')}
                 for r in rows for c in r.get('claims',[]) if (c.get('critic') or {}).get('verdict')!=(c.get('independent') or {}).get('verdict')]}
    result['gpu_stages']=[{k:v for k,v in stage.items() if k!='samples'} for stage in telemetry]
    result['model_warmups']=[e for e in events if 'model_warmup' in e]
    result['runtime_limitations']=['Sampled NVML peak can miss brief maxima','Only observed placement-checked calls count toward GPU execution evidence',
                                    'Automated reference labels are not human ground truth','Small-sample tests are descriptive; no confirmatory significance claim']
    atomic_json(root/'analysis.json',result)
    print(json.dumps(result,indent=2))
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir',type=Path,required=True)
    args=parser.parse_args()
    analyze(args.run_dir)
