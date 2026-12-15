from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path
import random
import hashlib

from experiments.storage import atomic_json
from ingestion.fiqa import load_records as fiqa_records
from ingestion.ragtruth import load_records as ragtruth_records
from pipeline.schemas import content_hash


def grouped_sample(records: list[dict], count: int, seed: int, excluded: set[str] | None = None) -> list[dict]:
    """Deterministic round-robin task stratification with unique source groups."""
    rng = random.Random(seed)
    groups = defaultdict(list)
    for row in sorted(records, key=lambda r: r["id"]):
        group = row.get("source_id", row["id"])
        if group not in (excluded or set()):
            groups[group].append(row)
    buckets = defaultdict(list)
    for group in sorted(groups):
        chosen = rng.choice(groups[group])
        buckets[chosen.get("task_type", "QA")].append(chosen)
    for rows in buckets.values():
        rng.shuffle(rows)
    selected = []
    while len(selected) < count:
        before = len(selected)
        for category in sorted(buckets):
            if buckets[category] and len(selected) < count:
                selected.append(buckets[category].pop())
        if len(selected) == before:
            raise ValueError("Insufficient disjoint source groups for requested sample")
    return selected


def prepare_manifests(root: Path = Path("data/manifests"), seed: int = 17) -> dict:
    fiqa_dev, fiqa_test = fiqa_records(split="dev"), fiqa_records(split="test")
    historical = set()
    for path in Path("results/raw").glob("*.jsonl"):
        historical.update(json.loads(line)["id"] for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
    pools = {"fiqa": (fiqa_dev, [r for r in fiqa_test if r["id"] not in historical]),
             "ragtruth": (ragtruth_records(split="train"), ragtruth_records(split="test"))}
    manifest = {"schema_version": "2.0", "seed": seed, "sampling": "sorted IDs, seeded source-group selection, task round-robin",
                "historical_fiqa_exclusions": sorted(historical), "phases": {}}
    fiqa_root=Path('data/raw/fiqa/fiqa')
    manifest['dataset_provenance']={'fiqa':{'source':'https://github.com/beir-cellar/beir','files':{
        path.relative_to(fiqa_root).as_posix():hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(fiqa_root.rglob('*')) if path.is_file()}},
        'ragtruth':json.loads(Path('data/raw/ragtruth/manifest.json').read_text(encoding='utf-8'))}
    for dataset, (development, final) in pools.items():
        smoke = grouped_sample(development, 5, seed)
        used = {r.get("source_id", r["id"]) for r in smoke}
        pilot = grouped_sample(development, 25, seed + 1, used)
        test = grouped_sample(final, 150, seed + 2)
        used |= {r.get("source_id", r["id"]) for r in pilot}
        if used & {r.get("source_id", r["id"]) for r in test}:
            raise ValueError("Phase source leakage")
        for phase, rows in (("smoke", smoke), ("pilot", pilot), ("final", test)):
            manifest["phases"].setdefault(phase, {})[dataset] = [
                {"id": r["id"], "source_id": r.get("source_id", r["id"]),
                 "split": r.get("split", "test" if phase == "final" else "dev"),
                 "task_type": r.get("task_type", "QA")} for r in rows]
        manifest.setdefault("human_review", {})[dataset] = sorted(r["id"] for r in grouped_sample(test, 50, seed + 3))
    manifest["checksum"] = content_hash(manifest)
    target = root / "phases-v2.1.json"
    if target.exists():
        if json.loads(target.read_text(encoding="utf-8")) != manifest:
            raise ValueError("Existing phase manifest differs; do not overwrite")
    else:
        atomic_json(target, manifest)
    return manifest


if __name__ == "__main__":
    print(json.dumps(prepare_manifests(), indent=2))
