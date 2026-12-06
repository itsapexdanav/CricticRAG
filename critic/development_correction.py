"""Controlled Phase 1.5 policies. Reference/evaluator labels are not inputs."""
from critic.correction import selective_correction
from evaluation.development_metrics import represented

def needs_secondary(primary,nli):
    return primary['verdict']!='SUPPORTED' or nli['verdict']!='SUPPORTED'

def render(claims,actions):
    pieces=[]; spans={}; ledger=[]; position=0
    for claim in claims:
        action,reason=actions[claim['claim_id']]
        ledger.append({'claim_id':claim['claim_id'],'action':action,'reason':reason})
        if action in {'retained','qualified'}:
            prefix='Evidence remains unresolved for this statement: ' if action=='qualified' else ''
            text=prefix+claim['text']
            spans[claim['claim_id']]=[position+len(prefix),position+len(text)]
            if claim.get('citations'): text+=' '+ ' '.join(f'[{c}]' for c in claim['citations'])
            pieces.append(text); position+=len(text)+1
    answer='\n'.join(pieces) or 'I cannot provide a reliable factual answer from the supplied evidence.'
    present=represented(claims,answer,spans)
    if set(present)!={cid for cid,(action,_) in actions.items() if action in {'retained','qualified'}}:
        raise ValueError('Actual output does not match correction rendering')
    return {'answer':answer,'ledger':ledger,'render_spans':spans,'retained_claim_ids':present,
            'qualified_claim_ids':[r['claim_id'] for r in ledger if r['action']=='qualified'],
            'removed_claim_ids':[r['claim_id'] for r in ledger if r['action']=='removed'],
            'withheld_claim_ids':[r['claim_id'] for r in ledger if r['action']=='withheld'],
            'abstained':not bool(present),'unresolved':sum(a=='qualified' for a,_ in actions.values())}

def policy(claims,primary,nli,secondary,condition):
    judgments={q['claim_id']:q for q in primary}
    if set(judgments)!={c['claim_id'] for c in claims}: raise ValueError('Incomplete primary population')
    if condition in {'E4','E5-A'}:
        return selective_correction(claims,primary,nli if condition=='E5-A' else None)
    actions={}
    for claim in claims:
        cid=claim['claim_id']; first=judgments[cid]; assist=nli[cid]; second=secondary.get(cid)
        if not needs_secondary(first,assist):
            actions[cid]=('retained','Primary evidence support; auxiliary signal agrees')
            continue
        if second is None or second['verdict']=='INVALID':
            actions[cid]=('qualified' if condition=='E5-C' else 'withheld','Secondary verification unavailable/invalid; not a factual rejection')
        elif second['verdict']=='SUPPORTED' and second.get('supporting'):
            actions[cid]=('retained','Bounded secondary review establishes traceable support')
        elif second['verdict']=='CONTRADICTED' and second.get('conflicting'):
            # Secondary identifies explicit conflicting source; this is evidence review, not majority vote.
            actions[cid]=('removed','Secondary review identifies explicit conflicting evidence')
        elif second['verdict']=='UNSUPPORTED' and first['verdict']=='UNSUPPORTED':
            actions[cid]=('removed','Both evidence reviews identify missing support; no contradictory claim asserted')
        else:
            actions[cid]=('qualified' if condition=='E5-C' else 'withheld','Evidence reviewers remain unresolved; no unsupported truth label inferred')
    return render(claims,actions)
