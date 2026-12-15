"""No-inference policy/alignment ablations from frozen public decisions."""
from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import *
from phase17.mechanisms import selective,render_normalized,protected_source,align_claim,structured_field_check
from phase16.data import records
from experiments.storage import RunStore
from pipeline.schemas import content_hash
public=records();claims=read(OLD/'extraction-v1/common-claims-v2.json')
primary=read(OLD/'controlled-v2/result-inference-only.json')
root=BASE/'replay-v1';manifest={'registration':sha(BASE/'registration-v1.json'),'claims_hash':content_hash(claims),'public_hash':content_hash(public),
 'parent_inference_hash':sha(OLD/'controlled-v2/result-inference-only.json'),'code':{p:sha(p) for p in ['phase17/mechanisms.py',__file__]},'inference_calls':0}
store=RunStore(root,manifest,resume=(root/'manifest.json').exists());out={}
for r in primary:
    cs=claims[r['id']]
    if store.get(r['id'],'replay') is None:
        start=time.perf_counter();js=r['policy_judgments']['E8']['judgments'];decisions=selective(cs,js,r['evidence'])
        answer,spans=render_normalized(cs,decisions)
        e12={'answer':answer,'render_spans':spans,'ledger':decisions,'actual_present_ids':[s['claim_id'] for s in spans],
          'qualified_claim_ids':[],'abstained':not bool(answer.strip()),'renderer':'normalized common propositions; no factual rewriting'}
        answer,removed,cert=protected_source(r['original_response'],cs,decisions)
        present=[c['claim_id'] for c in cs if not any(max(c['start'],a)<min(c['end'],b) for a,b in removed)]
        source={'answer':answer,'removed_original_spans':removed,'survival_certificates':cert,'source_patch_projection':True,
          'ledger':[{**d,'actual_action':'REMOVE' if d['claim_id'] not in present else 'RETAIN','blocked_by_source_protection':d['action']=='REMOVE' and d['claim_id'] in present} for d in decisions],
          'actual_present_ids':present,'qualified_claim_ids':[],'abstained':not bool(answer.strip())}
        aligned=[{**align_claim(r['original_response'],c),'claim_id':c['claim_id']} for c in cs]
        bad={j['claim_id'] for j in js if j['verdict'] in {'UNSUPPORTED','CONTRADICTED'}}
        result={'conditions':{'E12':e12,'E12-source':source},'E14_alignment':aligned,'E14_predicted_spans':[{k:s[k] for k in ['start','end']} for s in aligned if s['claim_id'] in bad],
          'deterministic_structured_checks':{c['claim_id']:structured_field_check(c,r['evidence']) for c in cs} if r['task_type']=='Data2txt' else {},
          'seconds':time.perf_counter()-start}
        store.put(r['id'],'replay',result)
    out[r['id']]=store.get(r['id'],'replay')
save(root/'results.json',out);store.close();print('Replayed20records;0modelcalls; selective and source-output variants plus independent localization')
