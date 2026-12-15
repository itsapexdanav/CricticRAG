from __future__ import annotations

from enum import Enum
import hashlib
import json

from pydantic import BaseModel, ConfigDict, Field, model_validator


def content_hash(value) -> str:
    if isinstance(value, BaseModel):
        value = value.model_dump(mode="json")
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


class Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Verdict(str, Enum):
    SUPPORTED = "SUPPORTED"
    UNSUPPORTED = "UNSUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    UNCERTAIN = "UNCERTAIN"
    INVALID = "INVALID"


class Evidence(Frozen):
    chunk_id: str
    text: str
    title: str = ""


class Draft(Frozen):
    schema_version: str = "2.0"
    dataset: str
    record_id: str
    question: str
    text: str
    evidence: tuple[Evidence, ...]
    generator_config_hash: str
    prompt_version: str
    draft_id: str = ""
    text_hash: str = ""
    evidence_hash: str = ""

    @model_validator(mode="after")
    def hashes(self):
        text_hash = content_hash(self.text)
        evidence_hash = content_hash([e.model_dump() for e in self.evidence])
        identity = content_hash({"dataset": self.dataset, "record_id": self.record_id,
                                 "question": self.question, "text": text_hash,
                                 "evidence": evidence_hash, "generator": self.generator_config_hash,
                                 "prompt": self.prompt_version})
        for key, computed in (("text_hash", text_hash), ("evidence_hash", evidence_hash), ("draft_id", identity)):
            supplied = getattr(self, key)
            if supplied and supplied != computed:
                raise ValueError(f"Draft integrity check failed: {key}")
            object.__setattr__(self, key, computed)
        if len({e.chunk_id for e in self.evidence}) != len(self.evidence):
            raise ValueError("Duplicate evidence IDs")
        return self


class Claim(Frozen):
    claim_id: str
    answer_id: str
    original_text: str
    text: str
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    source_sentence: str
    citations: tuple[str, ...] = ()
    claim_type: str = "factual"
    extraction_model: str
    extraction_prompt_version: str
    citation_mapping: str = 'source_span_inheritance; semantic support assessed separately'

    def validate_source(self, draft: Draft) -> None:
        if self.answer_id != draft.draft_id or draft.text[self.start:self.end] != self.original_text:
            raise ValueError("Claim source identity/offset mismatch")
        if self.end <= self.start or not self.text.strip():
            raise ValueError("Invalid claim span/text")


class EvidenceSpan(Frozen):
    evidence_id: str
    quote: str = Field(min_length=1)


class Judgment(Frozen):
    claim_id: str
    verdict: Verdict
    supporting: tuple[EvidenceSpan, ...] = ()
    conflicting: tuple[EvidenceSpan, ...] = ()
    rationale: str

    def validate_evidence(self, evidence: tuple[Evidence, ...]) -> None:
        by_id = {e.chunk_id: e.text for e in evidence}
        for span in self.supporting + self.conflicting:
            if span.evidence_id not in by_id or span.quote not in by_id[span.evidence_id]:
                raise ValueError("Evidence quote/ID does not match supplied context")
        if self.verdict == Verdict.SUPPORTED and not self.supporting:
            raise ValueError("SUPPORTED requires an exact supporting quotation")
        if self.verdict == Verdict.CONTRADICTED and not self.conflicting:
            raise ValueError("CONTRADICTED requires an exact conflicting quotation")
