from __future__ import annotations

import json
from pathlib import Path
import sqlite3


def find_runs(root: Path = Path("results")) -> list[dict]:
    runs = []
    for path in root.rglob("manifest.json"):
        try:
            manifest = json.loads(path.read_text(encoding="utf-8-sig"))
            if manifest.get("schema_version") == "2.0" and "run_id" in manifest:
                runs.append({"path": str(path.parent), "run_id": manifest["run_id"], "phase": manifest["phase"]})
        except (ValueError, OSError) as exc:
            runs.append({"path": str(path.parent), "run_id": str(path.parent), "phase": "invalid", "error": str(exc)})
    for path in (root / "raw").glob("*.jsonl"):
        runs.append({"path": str(path), "run_id": path.stem, "phase": "historical"})
    return sorted(runs, key=lambda r: (r["phase"], r["run_id"]))


def load_run(path: str | Path):
    path = Path(path)
    if path.suffix == ".jsonl":
        records = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                records.append({**row, "dataset": "fiqa", "historical": True,
                                "conditions": {row.get("condition", "historical"): {"answer": row.get("answer", ""), "metrics": {}}}})
        return {"run_id": path.stem, "phase": "historical", "models": {}}, records, []
    manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8-sig"))
    if (path / "result.json").exists():
        records = json.loads((path / "result.json").read_text(encoding="utf-8"))
    elif (path / "state.sqlite").exists():
        connection = sqlite3.connect(f"file:{path.as_posix()}/state.sqlite?mode=ro", uri=True)
        records = []
        for identity in manifest.get("records", []):
            def checkpoint(stage):
                row = connection.execute("SELECT payload FROM stages WHERE record_id=? AND stage=?", (identity["id"], stage)).fetchone()
                return json.loads(row[0]) if row else None
            dataset = checkpoint("dataset") or {}
            draft = checkpoint("draft") or {}
            records.append({**identity, "question": dataset.get("question", ""), "dataset_record": dataset,
                            "draft": draft.get("draft"), "claims": (checkpoint("atomic") or {}).get("claims", []),
                            "conditions": checkpoint("correction") or {}, "retrieval": checkpoint("retrieval"),
                            "status": "pending", "errors": []})
        connection.close()
    else:
        records = []
    telemetry = json.loads((path / "gpu_telemetry.json").read_text(encoding="utf-8")) if (path / "gpu_telemetry.json").exists() else []
    return manifest, records, telemetry


def flatten_claims(records):
    return [{"record_id": r["id"], "dataset": r["dataset"], "claim_id": c["claim_id"],
             "text": c["text"], "start": c.get("start"), "end": c.get("end"),
             "critic": (c.get("critic") or {}).get("verdict", c.get("verdict")),
             "nli": (c.get("nli") or {}).get("verdict"),
             "independent": (c.get("independent") or {}).get("verdict"),
             "action": (c.get("decision") or {}).get("action"), "citations": c.get("citations", [])}
            for r in records for c in r.get("claims", [])]
