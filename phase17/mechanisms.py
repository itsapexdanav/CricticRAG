"""Public-input-only mechanisms; no evaluation labels or human spans."""
import re,json
from pipeline.schemas import Evidence
from pipeline.spans import source_spans
from phase16.localization import patch_original
VERSION='phase17-mechanisms-v1'
BAD={'UNSUPPORTED','CONTRADICTED'}
def tokens(text):return [(m.group().casefold(),m.start(),m.end()) for m in re.finditer(r'\w+',text)]
def align_claim(text,claim):
    """Only narrow when every proposition token occurs contiguously and uniquely."""
    anchor=text[claim['start']:claim['end']]
    a=tokens(anchor);q=[x[0] for x in tokens(claim['text'])]
    matches=[i for i in range(len(a)-len(q)+1) if q and [v[0] for v in a[i:i+len(q)]]==q]
    if len(matches)!=1:return {'start':claim['start'],'end':claim['end'],'method':'unchanged_anchor','exact_token_match':False}
    i=matches[0];start=claim['start']+a[i][1];end=claim['start']+a[i+len(q)-1][2]
    return {'start':start,'end':end,'method':'unique_full_proposition_tokens','exact_token_match':True}
def evidence_order(evidence,claim):
    query={x[0] for x in tokens(claim['text'])};units=[]
    for e in evidence:
        spans=source_spans(e.text)
        # Sentence units include all original characters, even whitespace gaps.
        ends=[s['end'] for s in spans]
        if not ends or ends[-1]!=len(e.text):ends.append(len(e.text))
        start=0
        for index,end in enumerate(ends):
            value=e.text[start:end]
            if value:units.append({'evidence_id':e.chunk_id,'start':start,'end':end,'text':value,'unit_id':f'{e.chunk_id}_u{index:04d}'})
            start=end
    for u in units:u['overlap_score']=len(query&{x[0] for x in tokens(u['text'])})
    ranked=sorted(enumerate(units),key=lambda pair:(-pair[1]['overlap_score'],pair[0]))
    return tuple(Evidence(chunk_id=u['unit_id'],text=u['text']) for _,u in ranked),[u for _,u in ranked]
def explicit_conflict(j,evidence):
    lookup={e['chunk_id']:e['text'] for e in evidence}
    return j['verdict']=='CONTRADICTED' and bool(j.get('conflicting')) and all(s.get('quote') and s.get('evidence_id') in lookup and s['quote'] in lookup[s['evidence_id']] for s in j['conflicting'])
def selective(claims,judgments,evidence):
    lookup={j['claim_id']:j for j in judgments};out=[]
    for c in claims:
        j=lookup[c['claim_id']]
        action='REMOVE' if explicit_conflict(j,evidence) else ('RETAIN' if j['verdict']=='SUPPORTED' else 'REVIEW_REQUIRED')
        out.append({'claim_id':c['claim_id'],'action':action,'factual_verdict':j['verdict'],'evidence_sufficiency':'traceable_conflict_not_semantic_proof' if action=='REMOVE' else 'unresolved' if action=='REVIEW_REQUIRED' else 'model_supported_unvalidated',
          'reason':'Exact source-conflict provenance is necessary, not sufficient scientific authority; unresolved assertions remain and count toward residuals.'})
    return out
def render_normalized(claims,decisions):
    keep={d['claim_id'] for d in decisions if d['action']!='REMOVE'};pieces=[];spans=[];offset=0
    for c in claims:
        if c['claim_id'] not in keep:continue
        if pieces:offset+=1
        pieces.append(c['text']);spans.append({'claim_id':c['claim_id'],'start':offset,'end':offset+len(c['text'])});offset+=len(c['text'])
    return '\n'.join(pieces),spans
def protected_source(text,claims,decisions):
    allowed={d['claim_id'] for d in decisions if d['action']=='REMOVE'};accepted=[]
    for c in claims:
        overlap=[o for o in claims if max(c['start'],o['start'])<min(c['end'],o['end'])]
        if c['claim_id'] in allowed and all(o['claim_id'] in allowed and c['start']<=o['start'] and o['end']<=c['end'] for o in overlap):accepted.append(c)
    return patch_original(text,accepted)
def structured_field_check(claim,evidence):
    """Narrow diagnostic grammar only; no null-to-negative conversion or free paraphrase."""
    if len(evidence)!=1:return {'status':'NOT_APPLICABLE'}
    try:data=json.loads(evidence[0]['text'])
    except (ValueError,TypeError):return {'status':'NOT_APPLICABLE'}
    if not isinstance(data,dict) or not data.get('name'):return {'status':'NOT_APPLICABLE'}
    name=re.escape(data['name']);text=claim['text'].strip().rstrip('.')
    patterns=[(rf'{name} (does not take|takes|accepts|does not accept) reservations','RestaurantsReservations',{'does not take':False,'does not accept':False,'takes':True,'accepts':True}),
      (rf'{name} (does not provide|provides|offers|does not offer) outdoor seating','OutdoorSeating',{'does not provide':False,'does not offer':False,'provides':True,'offers':True})]
    for pattern,field,meanings in patterns:
        match=re.fullmatch(pattern,text,re.I)
        if match:
            value=data.get('attributes',{}).get(field);asserted=meanings[match[1].lower()]
            if value is None:return {'status':'UNKNOWN','field':field,'source_value':None,'verdict':'UNSUPPORTED','reason':'null/missing unknown; neither assertion nor negation established'}
            if not isinstance(value,bool):return {'status':'NOT_APPLICABLE'}
            return {'status':'DETERMINISTIC_BOOLEAN','field':field,'source_value':value,'asserted_value':asserted,'verdict':'SUPPORTED' if value==asserted else 'CONTRADICTED'}
    return {'status':'NOT_APPLICABLE'}
