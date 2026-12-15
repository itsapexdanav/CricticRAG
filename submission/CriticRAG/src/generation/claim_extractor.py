
from __future__ import annotations

import re

# Matches citations such as [65404] or [chunk_12].
CITATION_PATTERN = re.compile(r"\[([A-Za-z0-9_.:-]+)\]")

# Matches evidence labels and captures their citation markers.
EVIDENCE_LABEL_PATTERN = re.compile(
    r"\(?\s*Evidence\s*:\s*((?:\[[^\]]+\]\s*)+)\)?",
    flags=re.IGNORECASE,
)

# Removes numbered and bulleted list prefixes.
LIST_PREFIX_PATTERN = re.compile(r"^\s*(?:(?:\d+[.)])|[-*•])\s+")

# Matches a sentence followed by citations immediately after its punctuation.
SENTENCE_PATTERN = re.compile(
    r".+?(?:[.!?](?:\s*\[[A-Za-z0-9_.:-]+\])*(?=\s|$)|$)"
)


def extract_claims(answer: str) -> list[dict]:
    """Extract sentence-level claims and nearby citations.

    Heuristic extraction only; it does not establish whether a citation
    actually supports the extracted claim.
    """
    claims: list[dict] = []
    order = 0

    for line in answer.strip().splitlines():
        line = LIST_PREFIX_PATTERN.sub("", line.strip()).strip()
        if not line:
            continue

        # Convert "(Evidence: [65404])" into "[65404]".
        line = EVIDENCE_LABEL_PATTERN.sub(r"\1", line)

        for match in SENTENCE_PATTERN.finditer(line):
            fragment = match.group().strip()
            if not fragment:
                continue

            # Capture citations before removing them from the claim text.
            citations = list(
                dict.fromkeys(CITATION_PATTERN.findall(fragment))
            )

            cleaned = CITATION_PATTERN.sub("", fragment)

            # Remove introductory phrases left incomplete by inline citations.
            cleaned = re.sub(
                r"\b(?:according to|as stated by|as reported by)\s*,?\s*",
                "",
                cleaned,
                flags=re.IGNORECASE,
            )

            # Remove filler phrases that become awkward after citation removal.
            cleaned = re.sub(
                r"\b(?:additionally,\s*)?"
                r"(?:I would like to point out that|it is worth noting that)\s*",
                "",
                cleaned,
                flags=re.IGNORECASE,
            )

            # Repair the specific malformed phrase caused by citation removal.
            cleaned = re.sub(
                r"\bthat\s+states that\b",
                "states that",
                cleaned,
                flags=re.IGNORECASE,
            )

            # Normalize punctuation and whitespace.
            cleaned = re.sub(r"\s+([,.;:!?])", r"\1", cleaned)
            cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()

            if not cleaned or re.fullmatch(r"\d+[.)]?", cleaned):
                continue

            claims.append(
                {
                    "claim_id": f"claim_{order + 1:04d}",
                    "text": cleaned,
                    "order": order,
                    "citations": citations,
                    "extraction_status": "sentence_heuristic",
                }
            )
            order += 1

    return claims


def atomic_claims(draft, client):
    """Semantic decomposition with machine-constrained references to exact source spans."""
    import json
    from pydantic import BaseModel,ConfigDict,Field
    from generation.generator import structured_call
    from pipeline.schemas import Claim,content_hash
    from pipeline.spans import source_spans

    class Candidate(BaseModel):
        model_config=ConfigDict(extra='forbid')
        text: str=Field(min_length=1)
        source_ids: list[str]=Field(min_length=1)
        claim_type: str='factual'

    class Candidates(BaseModel):
        model_config=ConfigDict(extra='forbid')
        claims: list[Candidate]

    spans=source_spans(draft.text)
    if not spans:
        raise ValueError('EMPTY_DRAFT: cannot extract or credit an empty response')
    lookup={s['source_id']:s for s in spans}
    schema=Candidates.model_json_schema()
    schema['$defs']['Candidate']['properties']['source_ids']['items']['enum']=list(lookup)
    messages=[{'role':'system','content':
        'Extract every factual atomic proposition from the supplied answer spans only. Source IDs are quotation anchors, not claims. '
        'Split compound sentences into separately verifiable propositions. Example: a shop opened in 2015 and employs 20 people yields two claims. '
        'Preserve qualifiers, negations, dates, numerical values, units and uncertainty. Do not add facts. Exclude greetings, headings and formatting. '
        'Return JSON claims with text (one standalone atomic proposition), source_ids (the IDs of original spans containing that proposition), and claim_type. '
        'Never calculate character offsets, rewrite source quotations or generate citation IDs. Copy source IDs exactly. Multiple atomic propositions may share one source span. Do not put citation markers in normalized text. Original citation markers will be read directly from the source.'},
        {'role':'user','content':json.dumps({'answer_spans':[{'source_id':s['source_id'],'text':s['text']} for s in spans]},ensure_ascii=False)}]

    def validate(payload):
        candidates=Candidates.model_validate(payload).claims
        if not candidates and draft.text.strip() and not re.fullmatch(r"(?is)\s*(?:I (?:cannot|can't)|Unable to|Insufficient evidence|There is insufficient evidence).*",draft.text):
            raise ValueError('No claims from a non-abstention answer')
        aligned,seen=[],set()
        for item in candidates:
            if set(item.source_ids)-lookup.keys():
                raise ValueError('Invented source span ID')
            chosen=[lookup[sid] for sid in item.source_ids]
            start,end=min(s['start'] for s in chosen),max(s['end'] for s in chosen)
            original=draft.text[start:end]
            normalized=CITATION_PATTERN.sub('',item.text).strip()
            if not normalized or normalized.casefold() in seen:
                raise ValueError('Empty or duplicate normalized claim')
            seen.add(normalized.casefold())
            if set(re.findall(r'\d+(?:[.,]\d+)*',normalized))-set(re.findall(r'\d+(?:[.,]\d+)*',original)):
                raise ValueError('Normalized claim introduces numerical values absent from its source')
            actual=CITATION_PATTERN.findall(original)
            citations=tuple(dict.fromkeys(actual))
            aligned.append((start,end,normalized,original,citations,item.claim_type))
        output=[]
        for i,(start,end,text,original,citations,kind) in enumerate(sorted(aligned,key=lambda r:r[:3]),1):
            identity=content_hash({'answer_id':draft.draft_id,'text':text,'start':start,'end':end})[:24]
            claim=Claim(claim_id=f'C-{identity}',answer_id=draft.draft_id,
                        original_text=original,text=text,start=start,end=end,source_sentence=original,citations=citations,claim_type=kind,
                        extraction_model=client.model,extraction_prompt_version='atomic-v2.3-source-anchors')
            claim.validate_source(draft)
            output.append(claim.model_dump(mode='json'))
        return output
    return structured_call(client,messages,validate,schema=schema)


def historical_claims(draft):
    """Historical sentence candidates with explicit original source alignment."""
    from pipeline.schemas import Claim
    output, cursor = [], 0
    # Work on original sentences rather than cleaned text to preserve offsets.
    for match in re.finditer(r"[^\n]+", draft.text):
        for sentence in SENTENCE_PATTERN.finditer(match.group()):
            original = sentence.group()
            start, end = match.start() + sentence.start(), match.start() + sentence.end()
            candidates = extract_claims(original)
            for candidate in candidates:
                cursor += 1
                output.append(Claim(claim_id=f"{draft.draft_id[:12]}-S{cursor:04d}", answer_id=draft.draft_id,
                                    original_text=original, text=candidate["text"], start=start, end=end,
                                    source_sentence=original, citations=tuple(candidate["citations"]),
                                    extraction_model="sentence_heuristic", extraction_prompt_version="sentence-historical-v1").model_dump(mode="json"))
    return output
