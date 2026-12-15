"""Single-writer transactional stage checkpoints and atomic derived exports."""
from __future__ import annotations

from datetime import datetime, timezone
import json
import logging
import os
from pathlib import Path
import sqlite3
import time
import uuid

from pipeline.schemas import content_hash


def atomic_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + f".{uuid.uuid4().hex}.tmp")
    try:
        with temp.open("x", encoding="utf-8") as sink:
            json.dump(value, sink, indent=2, ensure_ascii=False, allow_nan=False)
            sink.flush()
            os.fsync(sink.fileno())
        # Windows indexers/OneDrive can briefly hold a destination handle without
        # FILE_SHARE_DELETE. Retry the same atomic replacement; never unlink the old file.
        for attempt in range(60):
            try:
                os.replace(temp, path)
                break
            except PermissionError:
                if attempt == 59:
                    raise
                if attempt in {0,5,15,30}:
                    logging.getLogger(__name__).warning('Transient checkpoint replacement lock: %s (retry %d/59)',path,attempt+1)
                time.sleep(min(0.05 * 2**attempt,0.5))
    finally:
        if temp.exists():
            temp.unlink()


class RunStore:
    def __init__(self, root: str | Path, manifest: dict | None = None, resume: bool = False):
        self.root = Path(root)
        manifest_path = self.root / "manifest.json"
        if manifest_path.exists():
            if not resume:
                raise FileExistsError("Run exists; use explicit --resume")
            actual = json.loads(manifest_path.read_text(encoding="utf-8"))
            if manifest is not None and content_hash(actual) != content_hash(manifest):
                raise ValueError("Resume configuration/manifest mismatch")
            self.manifest = actual
        else:
            if resume or manifest is None:
                raise FileNotFoundError("Cannot resume a missing manifest")
            if self.root.exists() and any(self.root.iterdir()):
                raise FileExistsError("Refusing nonempty run directory without a manifest")
            self.manifest = manifest
            atomic_json(manifest_path, manifest)
        self.db = sqlite3.connect(self.root / "state.sqlite", timeout=30)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.executescript("""
          CREATE TABLE IF NOT EXISTS stages(record_id TEXT, stage TEXT, payload TEXT NOT NULL,
            checksum TEXT NOT NULL, PRIMARY KEY(record_id,stage));
          CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, timestamp TEXT, record_id TEXT,
            stage TEXT, payload TEXT);
        """)

    def get(self, record_id: str, stage: str):
        row = self.db.execute("SELECT payload,checksum FROM stages WHERE record_id=? AND stage=?", (record_id, stage)).fetchone()
        if row is None:
            return None
        payload = json.loads(row[0])
        if content_hash(payload) != row[1]:
            raise ValueError("Checkpoint checksum mismatch")
        return payload

    def put(self, record_id: str, stage: str, payload) -> None:
        serialized = json.dumps(payload, ensure_ascii=False, sort_keys=True, allow_nan=False)
        digest = content_hash(payload)
        with self.db:
            row = self.db.execute("SELECT checksum FROM stages WHERE record_id=? AND stage=?", (record_id, stage)).fetchone()
            if row and row[0] != digest:
                raise ValueError("Attempt to overwrite immutable stage; use a new run")
            self.db.execute("INSERT OR IGNORE INTO stages VALUES(?,?,?,?)", (record_id, stage, serialized, digest))

    def event(self, record_id: str, stage: str, payload: dict) -> None:
        payload={**payload,'_payload_hash':content_hash(payload)}
        with self.db:
            self.db.execute("INSERT INTO events(timestamp,record_id,stage,payload) VALUES(?,?,?,?)",
                            (datetime.now(timezone.utc).isoformat(), record_id, stage, json.dumps(payload, allow_nan=False)))

    def errors(self, record_id: str | None = None) -> list[dict]:
        query = "SELECT timestamp,record_id,stage,payload FROM events"
        rows = self.db.execute(query + (" WHERE record_id=?" if record_id else ""), (record_id,) if record_id else ())
        output=[]
        for timestamp,rid,stage,serialized in rows:
            payload=json.loads(serialized)
            digest=payload.pop('_payload_hash',None)
            if digest is not None and content_hash(payload)!=digest:
                raise ValueError('Event payload checksum mismatch')
            output.append({'timestamp':timestamp,'record_id':rid,'stage':stage,**payload})
        return output

    def export(self, stage: str = "result") -> list[dict]:
        records = [json.loads(row[0]) for row in self.db.execute("SELECT payload FROM stages WHERE stage=? ORDER BY record_id", (stage,))]
        atomic_json(self.root / f"{stage}.json", records)
        atomic_json(self.root / "events.json", self.errors())
        return records

    def close(self):
        self.db.close()
