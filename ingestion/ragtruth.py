from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path


def load_records(root: str | Path = "data/raw/ragtruth", split: str | None = None) -> list[dict]:
    root = Path(root)
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    for name, digest in manifest["sha256"].items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"RAGTruth integrity failure: {name}")
    source_rows = [json.loads(line) for line in (root / "source_info.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    sources = {row["source_id"]: row for row in source_rows}
    if len(sources) != len(source_rows):
        raise ValueError("Duplicate RAGTruth source IDs")
    records, seen, groups = [], set(), defaultdict(set)
    with (root / "response.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            item = json.loads(line)
            if item["id"] in seen or item["source_id"] not in sources:
                raise ValueError("Duplicate response or missing source")
            seen.add(item["id"])
            groups[item["source_id"]].add(item["split"])
            source = sources[item["source_id"]]
            for label in item["labels"]:
                start, end = label["start"], label["end"]
                if not (0 <= start < end <= len(item["response"])) or item["response"][start:end] != label["text"]:
                    raise ValueError(f"Annotation offset mismatch: {item['id']}")
            if split and item["split"] != split:
                continue
            context = source["source_info"]
            text = context if isinstance(context, str) else json.dumps(context, ensure_ascii=False, sort_keys=True)
            records.append({"id": f"ragtruth_{item['id']}", "response_id": item["id"],
                            "dataset": "ragtruth", "source_id": item["source_id"], "split": item["split"],
                            "task_type": source["task_type"], "question": context.get("question", source["task_type"]) if isinstance(context, dict) else source["task_type"],
                            "original_response": item["response"], "source_context": context,
                            "original_prompt": source["prompt"], "annotations": item["labels"],
                            "generation_metadata": {k: item[k] for k in ("model", "temperature", "quality")},
                            "evidence": [{"chunk_id": f"source_{item['source_id']}", "text": text}],
                            "dataset_revision": manifest["revision"]})
    if any(len(splits) > 1 for splits in groups.values()):
        raise ValueError("RAGTruth source group leaks across official splits")
    return records


def annotation_overlap(start: int, end: int, labels: list[dict]) -> list[dict]:
    return [label for label in labels if max(start, label["start"]) < min(end, label["end"])]
