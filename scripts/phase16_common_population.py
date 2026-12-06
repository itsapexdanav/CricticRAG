"""Versioned source-sentence fallback for failed extraction, preserving all20 responses."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase16.data import records,draft
from pipeline.spans import source_spans
from pipeline.schemas import content_hash
from experiments.storage import atomic_json
base=Path('results/development/phase16/extraction-v1');target=base/'common-claims-v2.json'
if target.exists():raise FileExistsError('Population already frozen')
read=lambda p:json.loads(p.read_text(encoding='utf-8'));common=read(base/'common-claims.json');variants=read(base/'variants.json');fallback=[]
for r in records():
    if common[r['id']]:continue
    d=draft(r);claims=[]
    for span in source_spans(d.text):
        claims.append({'claim_id':'C-'+content_hash([r['id'],span['start'],span['end'],'fallback-source-v1'])[:24],
          'answer_id':d.draft_id,'text':span['text'],'original_text':span['text'],'start':span['start'],'end':span['end'],
          'source_sentence':span['text'],'citations':[],'claim_type':'source_sentence_fallback_not_validated_atomic',
          'extraction_model':'deterministic-source-only','extraction_prompt_version':'phase16-failed-extraction-fallback-v1','citation_mapping':'none introduced'})
    common[r['id']]=claims;fallback.append({'id':r['id'],'reason':variants[r['id']]['phi'].get('error','No extracted propositions'),'fallback_count':len(claims),'semantic_atomicity':'not established; original sentence anchors retained'})
atomic_json(target,common);atomic_json(base/'common-population-v2-provenance.json',{'prior_population_hash':content_hash(read(base/'common-claims.json')),'common_v2_hash':content_hash(common),
 'fallbacks':fallback,'original42_unchanged':True,'rule':'Only failed/empty Phi extraction uses exact original source sentences; no model or human labels used; retain all20 records','interpretation':'Mixed atomic/source-sentence population; stratify fallback records and do not claim validated atomicity'})
print('Frozen common population:',sum(len(v) for v in common.values()),'propositions; fallback records:',len(fallback))
