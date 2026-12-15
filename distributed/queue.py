from __future__ import annotations

import json
from pathlib import Path
import sqlite3
import time
import uuid

from pipeline.schemas import content_hash


class TaskQueue:
    def __init__(self, path: str | Path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, timeout=30, check_same_thread=False)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.executescript("""
          CREATE TABLE IF NOT EXISTS workers(id TEXT PRIMARY KEY, capabilities TEXT, heartbeat REAL);
          CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY, payload TEXT, role TEXT, digest TEXT,
            status TEXT, attempts INTEGER DEFAULT 0, max_attempts INTEGER, worker TEXT, lease TEXT,
            expires REAL, result TEXT, error TEXT);
        """)

    def register(self, worker_id, capabilities):
        if not capabilities.get("gpu_uuid") or not capabilities.get("cuda"):
            raise ValueError("Worker must explicitly identify a CUDA GPU")
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO workers VALUES(?,?,?)", (worker_id, json.dumps(capabilities), time.time()))

    def submit(self, payload, role, digest, max_attempts=2):
        if max_attempts < 1 or max_attempts > 3:
            raise ValueError("Task retry limit must be 1-3")
        task_id = content_hash({"payload": payload, "role": role, "digest": digest})
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO tasks(id,payload,role,digest,status,max_attempts) VALUES(?,?,?,?,?,?)",
                            (task_id, json.dumps(payload), role, digest, "queued", max_attempts))
        return task_id

    def lease(self, worker_id, seconds=600):
        if not 1 <= seconds <= 3600:
            raise ValueError("Invalid lease duration")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            now = time.time()
            self.db.execute("UPDATE tasks SET status=CASE WHEN attempts>=max_attempts THEN 'failed' ELSE 'queued' END, error='worker lease expired' WHERE status='running' AND expires<?", (now,))
            worker = self.db.execute("SELECT capabilities FROM workers WHERE id=?", (worker_id,)).fetchone()
            if worker is None:
                raise ValueError("Unregistered worker")
            capabilities = json.loads(worker[0])
            tasks = self.db.execute("SELECT id,payload,role,digest FROM tasks WHERE status='queued' AND attempts<max_attempts ORDER BY id").fetchall()
            task = next((t for t in tasks if capabilities.get("models", {}).get(t[2]) == t[3]), None)
            self.db.execute("UPDATE workers SET heartbeat=? WHERE id=?", (now, worker_id))
            if task is None:
                self.db.commit()
                return None
            token = uuid.uuid4().hex
            self.db.execute("UPDATE tasks SET status='running',worker=?,lease=?,expires=?,attempts=attempts+1 WHERE id=?", (worker_id, token, now + seconds, task[0]))
            self.db.commit()
            return {"task_id": task[0], "payload": json.loads(task[1]), "role": task[2], "digest": task[3], "lease": token}
        except Exception:
            self.db.rollback()
            raise

    def complete(self, task_id, worker_id, lease, result):
        serialized = json.dumps(result, sort_keys=True, allow_nan=False)
        with self.db:
            row = self.db.execute("SELECT status,worker,lease,expires,result FROM tasks WHERE id=?", (task_id,)).fetchone()
            if row and row[0] == "completed" and row[1:3] == (worker_id, lease) and row[4] == serialized:
                return  # Retry of the same commit is idempotent.
            if not row or row[0] != "running" or row[1:3] != (worker_id, lease) or row[3] < time.time():
                raise ValueError("Expired, duplicate or foreign completion")
            self.db.execute("UPDATE tasks SET status='completed',result=? WHERE id=?", (serialized, task_id))

    def fail(self, task_id, worker_id, lease, error):
        with self.db:
            cursor = self.db.execute("UPDATE tasks SET status=CASE WHEN attempts>=max_attempts THEN 'failed' ELSE 'queued' END,error=? WHERE id=? AND status='running' AND worker=? AND lease=?",
                                     (error, task_id, worker_id, lease))
            if cursor.rowcount != 1:
                raise ValueError("Invalid failure lease")

    def health(self):
        return {"tasks": dict(self.db.execute("SELECT status,COUNT(*) FROM tasks GROUP BY status")),
                "workers": [{"id": row[0], "capabilities": json.loads(row[1]), "heartbeat_age_seconds": time.time() - row[2]} for row in self.db.execute("SELECT * FROM workers")]}
