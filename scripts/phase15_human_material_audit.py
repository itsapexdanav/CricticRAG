"""Validate existing blinded materials; never creates completed human judgments."""
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
root=Path('results/smoke/paired/smoke-20261206-v2r2/human-review')
read=lambda name:[json.loads(line) for line in (root/name).read_text(encoding='utf-8').splitlines()]
claims=read('claim-review-template.jsonl'); answers=read('answer-review-template.jsonl'); key=read('ADMIN-answer-key.jsonl')
forbidden={'critic','nli','independent','verdict_target','condition','decision','retained_claim_ids'}
checks={'84_claims':len(claims)==84,'20_answers':len(answers)==20,
    'unique_claim_items':len({r['item_id'] for r in claims})==84,'unique_answer_items':len({r['item_id'] for r in answers})==20,
    'claim_evidence_available':all(r['evidence'] for r in claims),
    'answer_evidence_available':all(r['evidence'] for r in answers),
    'source_offsets':all(r['original_draft'][r['start']:r['end']]==r['original_text'] for r in claims),
    'no_explicit_model_condition_labels':all(not (set(r)&forbidden) for r in claims+answers),
    'blank_human_verdicts':all(r['verdict'] is None and r['annotator']=='' for r in claims),
    'separate_coordinator_key':{r['item_id'] for r in key}=={r['item_id'] for r in answers}}
report={'checks':checks,'passed':all(checks.values()),'actual_human_labels':0,
    'limitations':['Answer length/content can reveal intervention despite opaque IDs; cannot guarantee perceptual blinding.',
    'Original response visible for preservation review; annotators must assess support against source evidence, not assume original response truth.',
    'No held-out source texts or annotations opened by this audit. Future preselected 50+50 IDs remain reserved.']}
Path('results/development/phase15/human-material-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
