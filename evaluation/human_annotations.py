"""Blinded annotation templates and validated imports; no automatic human labels."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from evaluation.paired_metrics import classification
from pipeline.schemas import content_hash

LABELS = {"SUPPORTED", "UNSUPPORTED", "CONTRADICTED", "UNCERTAIN"}


class Annotation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    item_id: str
    annotator: str = Field(min_length=1)
    verdict: str
    evidence_ids: list[str] = Field(default_factory=list)
    citation_correctness: str | None = None
    factual_correctness: str | None = None
    extraction_complete: bool | None = None
    answer_completeness: int | None = Field(default=None, ge=0, le=4)
    information_preserved: bool | None = None
    comments: str = ""


def export_template(records, selected_ids: set[str] | None = None):
    output = []
    for record in records:
        if selected_ids is not None and record["id"] not in selected_ids:
            continue
        for claim in record.get("claims", []):
            output.append({"item_id": content_hash({"record": record["id"], "claim": claim["claim_id"]})[:24],
                           "record_id": record["id"], "claim_id": claim["claim_id"], "claim": claim["text"],
                           "original_text": claim["original_text"], "start": claim["start"], "end": claim["end"],
                           "question": record["question"], "evidence": (record.get("draft") or {}).get("evidence", []),
                           "citations": claim.get("citations", []), "annotator": "", "verdict": None,
                           "evidence_ids": [], "citation_correctness": None, "factual_correctness": None,
                           "extraction_complete": None, "answer_completeness": None, "information_preserved": None, "comments": ""})
    return output


def import_annotations(rows, template):
    known = {r["item_id"]: r for r in template}
    output, seen = [], set()
    fields = set(Annotation.model_fields)
    for row in rows:
        annotation = Annotation.model_validate({k: v for k, v in row.items() if k in fields})
        if annotation.item_id not in known or annotation.verdict not in LABELS:
            raise ValueError("Unknown annotation item or invalid/missing human verdict")
        identity = (annotation.item_id, annotation.annotator)
        if identity in seen:
            raise ValueError("Duplicate annotation from the same annotator")
        seen.add(identity)
        evidence = {e["chunk_id"] for e in known[annotation.item_id]["evidence"]}
        if set(annotation.evidence_ids) - evidence:
            raise ValueError("Human evidence ID outside supplied context")
        output.append(annotation.model_dump())
    return output


def agreement(first: dict[str, str], second: dict[str, str]):
    ids = sorted(first.keys() & second.keys())
    if not ids:
        return {"paired_items": 0, "agreement": None, "cohens_kappa": None, "disagreements": []}
    observed = sum(first[i] == second[i] for i in ids) / len(ids)
    a, b = Counter(first[i] for i in ids), Counter(second[i] for i in ids)
    expected = sum(a[label] * b[label] for label in set(a) | set(b)) / len(ids)**2
    return {"paired_items": len(ids), "agreement": observed,
            "cohens_kappa": (observed - expected) / (1 - expected) if expected != 1 else None,
            "disagreements": [i for i in ids if first[i] != second[i]]}


def compare_to_human(human: dict[str, str], automated: dict[str, str]):
    ids = sorted(human.keys() & automated.keys())
    evaluated = [i for i in ids if human[i] in LABELS - {"UNCERTAIN"} and automated[i] in LABELS - {"UNCERTAIN"}]
    return {"matched": len(ids), "evaluable": len(evaluated),
            "confusion": classification([human[i] != "SUPPORTED" for i in evaluated], [automated[i] != "SUPPORTED" for i in evaluated])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = json.loads(args.results.read_text(encoding="utf-8"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as sink:
        for row in export_template(rows):
            sink.write(json.dumps(row, ensure_ascii=False) + "\n")
