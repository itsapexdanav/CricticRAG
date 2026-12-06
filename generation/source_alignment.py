"""Optional finer extractive localization; original claim identity/population stays frozen."""
from pydantic import BaseModel,ConfigDict,Field
import json
from generation.generator import structured_call,StructuredOutputError

class SourceQuote(BaseModel):
    model_config=ConfigDict(extra='forbid')
    quote: str=Field(min_length=1,max_length=800)

def localize(client,draft,claim):
    source=draft.text[claim['start']:claim['end']]
    messages=[{'role':'system','content':
        'Locate the smallest CONTIGUOUS original quote expressing the supplied proposition or its key predicate in this source. '
        'Copy characters exactly including spaces, punctuation, negation, number, unit and qualifiers. '
        'For compound source sentences select only the clause for this proposition, keeping its conditional or negation. '
        'Never paraphrase or infer a verdict. If no smaller faithful phrase exists return the full source. Return JSON quote only.'},
        {'role':'user','content':json.dumps({'source':source,'proposition':claim['text']},ensure_ascii=False)}]
    def validate(value):
        quote=SourceQuote.model_validate(value).quote
        start=source.find(quote)
        if start<0: raise ValueError('Quote does not exactly match original source')
        if source.find(quote,start+1)>=0: raise ValueError('Ambiguous repeated quote; include context')
        return {'start':claim['start']+start,'end':claim['start']+start+len(quote),'quote':quote,
                'status':'aligned','semantic_fidelity':'requires human validation','original_claim_id':claim['claim_id']}
    try:
        result,meta=structured_call(client,messages,validate,attempts=2,schema=SourceQuote.model_json_schema())
        return {**result,**meta}
    except StructuredOutputError as exc:
        return {'start':claim['start'],'end':claim['end'],'quote':source,'status':'fallback_original_span',
                'error':str(exc),'original_claim_id':claim['claim_id']}
