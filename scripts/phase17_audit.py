"""Independent raw-output reconstruction and complete source-linked failure ledger."""
from pathlib import Path
from collections import Counter
import json,sys,subprocess,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import BASE,OLD,read,save,rows,counts,union,ratio
rs=rows();mini=read(OLD/'minicheck-v1/predictions.json');ledger=[];traces=[];cms={};detect={};errors=[]
for r in rs:
    refs={j['claim_id']:j for j in r['development_reference']}
    judgments={name:{j['claim_id']:j for j in r['policy_judgments'][name]['judgments']} for name in ['E4','E8','E9']}
    gold=r['dataset_record']['annotations'];goldchars=union([(g['start'],g['end']) for g in gold])
    for name,b in r['conditions'].items():
        # Reconstruct representation independently of saved claim membership.
        if name=='E1':present={c['claim_id'] for c in r['claims'] if r['original_response'][c['start']:c['end']]==c['original_text']}
        elif b.get('source_patch_projection'):
            removed=b['removed_original_spans'];present={c['claim_id'] for c in r['claims'] if not any(max(c['start'],a)<min(c['end'],z) for a,z in removed)}
        else:
            normalize=lambda t:' '.join(t.split())
            present={c['claim_id'] for c in r['claims'] if normalize(c['text']) in normalize(b['answer'])}
        if present!=set(b['actual_present_ids']):errors.append([r['id'],name,'representation mismatch'])
        cm=counts(r['claims'],r['development_reference'],present)
        cms.setdefault(name,Counter()).update(cm)
        if name in r['predicted_spans']:
            pred=r['predicted_spans'][name];pc=union([(s['start'],s['end']) if isinstance(s,dict) else s for s in pred])
            d=detect.setdefault(name,Counter());d.update({'overlap':len(pc&goldchars),'predicted':len(pc),'gold':len(goldchars),'exact':len({tuple(s) if not isinstance(s,dict) else (s['start'],s['end']) for s in pred}&{(g['start'],g['end']) for g in gold}),'gold_spans':len(gold)})
    for c in r['claims']:
        cid=c['claim_id'];ref=refs[cid];j8=judgments['E8'][cid];j9=judgments['E9'][cid];issues=[]
        anchor=r['original_response'][c['start']:c['end']]
        overlap=[k for k,g in enumerate(gold) if max(c['start'],g['start'])<min(c['end'],g['end'])]
        decisions={n:{'present':cid in b['actual_present_ids'],'ledger':[l for l in b.get('ledger',[]) if l['claim_id']==cid]} for n,b in r['conditions'].items()}
        for name in ['E8','E9']:
            kept=decisions[name]['present'];v=ref['verdict']
            if v=='SUPPORTED' and not kept:issues.append(name+'_reference_supported_removal')
            if v in {'UNSUPPORTED','CONTRADICTED'} and kept:issues.append(name+'_reference_bad_retained')
        if j8['verdict']!=j9['verdict']:issues.append('E8_E9_state_disagreement')
        if mini[r['id']][cid]['supported']!=(j8['verdict']=='SUPPORTED'):issues.append('MiniCheck_E8_support_disagreement')
        if overlap:issues.append('original_human_span_overlap_proxy')
        if c.get('extraction_model')=='deterministic-source-only':issues.append('source_sentence_fallback')
        shared=[v['claim_id'] for v in r['claims'] if v['claim_id']!=cid and max(c['start'],v['start'])<min(c['end'],v['end'])]
        if shared:issues.append('shared_source_anchor')
        structural=[]
        if anchor!=c['original_text']:structural.append('invalid_source_offset')
        if j8['verdict'] in {'UNCERTAIN','INVALID'} and not decisions['E8']['present']:structural.append('uncertainty_withheld_by_policy')
        if j9['verdict'] in {'UNCERTAIN','INVALID'} and not decisions['E9']['present']:structural.append('structured_uncertainty_withheld_by_policy')
        tags=[]
        for pattern,tag in [(r'\b\d+(?:\.\d+)?\b','numeric_unit_percentage_review'),(r'\b(?:19|20)\d\d\b|\b(?:before|after|early|later|since|during)\b','temporal_review'),(r'\b(?:not|no|never|all|every|some|only|none)\b','negation_quantifier_review'),(r'\b(?:may|might|could|would|if|unless|should)\b','conditional_modality_review')]:
            if re.search(pattern,c['text'],re.I):tags.append(tag)
        ledger.append({'record_id':r['id'],'source_id':r['source_id'],'task_type':r['task_type'],'claim_id':cid,'proposition':c['text'],
          'source_anchor':{'start':c['start'],'end':c['end'],'quote':anchor},'evidence_record_reference':f'phase16/comparison-v1/result.json#{r["id"]}',
          'judgments':{n:judgments[n][cid] for n in judgments},'automated_reference':ref,'MiniCheck':mini[r['id']][cid],
          'decisions':decisions,'human_span_indices_evaluation_only':overlap,'shared_anchor_claims':shared,'priority_reasons':issues,
          'verified_structural_findings':structural,'semantic_review_features':tags,'semantic_diagnosis':'UNRESOLVED_PENDING_SOURCE_REVIEW','human_review_required':True})
    for index,g in enumerate(gold):
        overlapping=[c for c in r['claims'] if max(c['start'],g['start'])<min(c['end'],g['end'])]
        cover=union([(c['start'],c['end']) for c in overlapping]);gc=union([(g['start'],g['end'])])
        traces.append({'record_id':r['id'],'task_type':r['task_type'],'span_index':index,'human_annotation':g,'anchor_character_coverage':ratio(len(gc&cover),len(gc)),
          'overlapping_claim_ids':[c['claim_id'] for c in overlapping],'normalized_claims':[c['text'] for c in overlapping],
          'judgments':{n:[judgments[n][c['claim_id']] for c in overlapping] for n in ['E4','E8','E9']},'independent':[refs[c['claim_id']] for c in overlapping],
          'MiniCheck':[mini[r['id']][c['claim_id']] for c in overlapping],
          'retained':{n:[c['claim_id'] for c in overlapping if c['claim_id'] in r['conditions'][n]['actual_present_ids']] for n in ['E8','E9','E11']},
          'original_response':r['original_response'],'complete_evidence':r['evidence'],'original_task':r['question'],
          'interpretation':'Original annotations label response words, not every normalized proposition sharing their anchor.'})
assert not errors,errors
reconstruction={'confusion':cms,'detection':{n:{**d,'character_f1':ratio(2*d['overlap'],d['predicted']+d['gold'])} for n,d in detect.items()},
 'records':len(rs),'propositions':len(ledger),'gold_spans':len(traces),'gold_characters':sum(g['human_annotation']['end']-g['human_annotation']['start'] for g in traces),
 'git_checkpoint':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'representation_errors':errors,
 'independence':'Direct source/answer reconstruction and set arithmetic; does not call Phase1.6 metric implementations or trust stored membership.'}
save(BASE/'audit-v2/reconstructed.json',reconstruction);save(BASE/'audit-v2/failure-ledger.json',ledger);save(BASE/'audit-v2/human-span-traces.json',traces)
save(BASE/'audit-v2/record-contexts.json',[{k:r[k] for k in ['id','source_id','task_type','question','original_response','evidence']} for r in rs])
print(json.dumps({'records':len(rs),'claims':len(ledger),'spans':len(traces),'confusion':cms,'gold_characters':reconstruction['gold_characters']},indent=2))
