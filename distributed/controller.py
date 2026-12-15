from __future__ import annotations

import os
import secrets
import threading

from fastapi import Depends, FastAPI, Header, HTTPException

from distributed.queue import TaskQueue


def create_app(queue_path="results/workers/tasks.sqlite", token=None):
    application = FastAPI(title="CriticRAG local task controller")
    queue = TaskQueue(queue_path)
    lock = threading.RLock()
    secret = token or os.getenv("CRITICRAG_WORKER_TOKEN")

    def authorize(authorization: str = Header(default="")):
        if not secret:
            raise HTTPException(503, "Set CRITICRAG_WORKER_TOKEN before starting controller")
        if not secrets.compare_digest(authorization, "Bearer " + secret):
            raise HTTPException(401, "Unauthorized")

    @application.get("/health", dependencies=[Depends(authorize)])
    def health():
        with lock:
            return queue.health()

    @application.post("/register", dependencies=[Depends(authorize)])
    def register(body: dict):
        with lock:
            queue.register(body["worker_id"], body["capabilities"])
        return {"registered": True}

    @application.post("/submit", dependencies=[Depends(authorize)])
    def submit(body: dict):
        with lock:
            return {"task_id": queue.submit(**body)}

    @application.post("/lease", dependencies=[Depends(authorize)])
    def lease(body: dict):
        with lock:
            return queue.lease(body["worker_id"], body.get("seconds", 600))

    @application.post("/complete", dependencies=[Depends(authorize)])
    def complete(body: dict):
        with lock:
            queue.complete(**body)
        return {"committed": True}

    @application.post("/fail", dependencies=[Depends(authorize)])
    def fail(body: dict):
        with lock:
            queue.fail(**body)
        return {"recorded": True}

    return application
