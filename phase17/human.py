"""Strict real-annotation import with blinded templates and versioned provenance."""
from pathlib import Path
from collections import Counter
from evaluation.human_annotations import agreement
from phase17.io import read,sha
LABELS={'SUPPORTED','UNSUPPORTED','CONTRADICTED','UNCERTAIN'}
FIDELITY={'FAITHFUL','DISTORTED','MIXED','UNCERTAIN'}
EDITABLE={'annotator','verdict','evidence_quotes','justification','extraction_fidelity','fidelity_reason'}
def jsonl(p):return [__import__('json').loads(line) for line in Path(p).read_text(encoding='utf-8').splitlines() if line.strip()]
def validate(values,templates):
    out={};identities=set()
    for value in values:
        key=value.get('item_id')
        if key not in templates or key in out:raise ValueError('Unknown or duplicate review item')
        original=templates[key]
        if {k:v for k,v in value.items() if k not in EDITABLE}!={k:v for k,v in original.items() if k not in EDITABLE}:raise ValueError('Blinded template/source content modified')
        if not str(value.get('annotator','')).strip():raise ValueError('Real annotator identity required')
        identities.add(value['annotator'])
        if value.get('verdict') not in LABELS:raise ValueError('Real factual verdict required')
        if value.get('extraction_fidelity') not in FIDELITY:raise ValueError('Separate extraction fidelity judgment required')
        if not value.get('justification','').strip():raise ValueError('Source-based justification required, including uncertainty/absence')
        if value['extraction_fidelity']!='FAITHFUL' and not value.get('fidelity_reason','').strip():raise ValueError('Distortion/uncertainty requires a fidelity reason')
        evidence={e['chunk_id']:e['text'] for e in original['complete_evidence']}
        quotes=value.get('evidence_quotes',[])
        for q in quotes:
            if q.get('evidence_id') not in evidence or not q.get('quote') or q['quote'] not in evidence[q['evidence_id']]:raise ValueError('Invalid exact evidence quote')
        if value['verdict'] in {'SUPPORTED','CONTRADICTED'} and not quotes:raise ValueError('Support/contradiction requires quoted source evidence')
        out[key]=value
    if len(identities)!=1:raise ValueError('One genuine reviewer identity per submission')
    return out
def agreement_report(a,b,templates):
    if {v['annotator'] for v in a.values()}&{v['annotator'] for v in b.values()}:raise ValueError('Independent reviewers required')
    shared=set(a)&set(b)
    factual=agreement({k:v['verdict'] for k,v in a.items()},{k:v['verdict'] for k,v in b.items()})
    fidelity=agreement({k:v['extraction_fidelity'] for k,v in a.items()},{k:v['extraction_fidelity'] for k,v in b.items()})
    by_category={}
    for category in sorted({v['task_type'] for v in templates.values()}):
        keys={k for k in shared if templates[k]['task_type']==category}
        by_category[category]=agreement({k:a[k]['verdict'] for k in keys},{k:b[k]['verdict'] for k in keys})
    per_label={label:{'reviewer_a_count':sum(a[k]['verdict']==label for k in shared),'reviewer_b_count':sum(b[k]['verdict']==label for k in shared),'agreed_count':sum(a[k]['verdict']==b[k]['verdict']==label for k in shared)} for label in sorted(LABELS)}
    return {'factual':factual,'fidelity':fidelity,'per_task':by_category,'per_label':per_label,'paired_coverage':{'completed':len(shared),'planned':len(templates)}}
def adjudicate(values,templates):
    out={}
    for v in values:
        key=v.get('item_id')
        if key not in templates or key in out:raise ValueError('Unknown/duplicate adjudication')
        # Adjudicator must provide identity, reasons and independent evidence.
        candidate={**templates[key],**{k:v.get(k,'') for k in EDITABLE}}
        candidate['annotator']=v.get('adjudicator','')
        out.update(validate([candidate],templates))
    return out
