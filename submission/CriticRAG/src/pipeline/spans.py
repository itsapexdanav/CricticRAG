"""Deterministic quotation anchors. These are source spans, not extracted factual claims."""
import re

SENTENCE_PATTERN = re.compile(r'.+?(?:[.!?](?:\s*\[[A-Za-z0-9_.:-]+\])*(?=\s|$)|$)')


def source_spans(text: str, prefix='S') -> list[dict]:
    output=[]
    for line in re.finditer(r'[^\n]+',text):
        for match in SENTENCE_PATTERN.finditer(line.group()):
            start,end=line.start()+match.start(),line.start()+match.end()
            if not text[start:end].strip():
                continue
            output.append({'source_id':f'{prefix}{len(output)+1:04d}','start':start,'end':end,'text':text[start:end]})
    return output
