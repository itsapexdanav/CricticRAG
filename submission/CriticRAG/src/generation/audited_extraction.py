"""Qualifier-preserving semantic extraction, with explicit rejection rather than invented repair."""
import re
from generation.claim_extractor import atomic_claims

GUIDANCE=(' Treat conditional clauses as part of the proposition: "If profits rise, X may pay a dividend" must remain one conditional claim; '
          'never assert "profits rise" independently. Repeat a shared year, entity, unit and qualifier in each derived claim where they apply. '
          'Resolve grammatical ellipsis using only the source: "some funds charge fees, but not all do" becomes "Some funds charge fees" '
          'and "Not all funds charge fees", never a fragment such as "Not all funds do". Do not turn may into does, or some into all.')

def semantic_guards(claims):
    for claim in claims:
        source=claim['original_text'].casefold(); text=claim['text'].casefold()
        if re.match(r'^\s*if\b',source) and not re.search(r'\bif\b',text):
            raise ValueError('Conditional source became unconditional proposition')
        if re.search(r'\b(?:may|might|could)\b',source) and not re.search(r'\b(?:may|might|could|possible|possibly|can)\b',text):
            # Only enforce on a single-clause source to avoid treating unrelated conjunctions as shared modality.
            if not re.search(r'\b(?:and|but)\b|;',source):
                raise ValueError('Single-clause modal qualifier lost')
        if re.search(r'\b(?:do|does|did)\.?$',text):
            raise ValueError('Elliptical proposition lacks its predicate')

def audited_atomic_claims(draft,client):
    class Guided:
        model=client.model
        def complete(self,messages,**kwargs):
            amended=[dict(m) for m in messages]
            amended[0]['content']+=GUIDANCE
            return client.complete(amended,**kwargs)
    errors=[]
    for attempt in range(2):
        try:
            claims,meta=atomic_claims(draft,Guided())
            semantic_guards(claims)
            for c in claims: c['extraction_prompt_version']='phase15-qualifier-preserving-v1'
            return claims,{**meta,'semantic_guard_attempts':attempt+1,'semantic_guard_errors':errors}
        except ValueError as exc:
            errors.append(str(exc))
    raise ValueError(f'Extraction semantic guard failed without inventing a repair: {errors}')
