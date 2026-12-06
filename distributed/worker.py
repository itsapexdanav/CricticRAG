"""Explicitly invoked local worker; supports qualified-role engineering tasks."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import time
from urllib.parse import urlparse

import httpx

from gpu.discovery import discover


def execute(task, device):
    payload = task["payload"]
    if payload["kind"] == "cuda_probe":
        import torch
        x = torch.arange(4, device=device)
        value = (x * x).sum().item()
        torch.cuda.synchronize()
        return {"value": value, "device": str(x.device)}
    if payload["kind"] == "qualification":
        from experiments.model_comparison import qualify
        artifact = json.loads((Path("configs/model_artifacts") / (task["role"] + ".json")).read_text(encoding="utf-8"))
        if artifact["digest"] != task["digest"]:
            raise ValueError("Task model digest mismatch")
        if device != "cuda:0":
            raise ValueError("Qualification CLI currently requires a worker process isolated to one visible GPU")
        return qualify(task["role"], artifact, payload.get("context", 4096))
    raise ValueError("Unsupported task kind; arbitrary command execution is prohibited")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controller", default="http://127.0.0.1:8765")
    parser.add_argument("--gpu-uuid", required=True)
    parser.add_argument("--worker-id", required=True)
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    if urlparse(args.controller).hostname not in {"127.0.0.1", "localhost", "::1"}:
        raise PermissionError("LAN deployment is not currently authorized")
    hardware = discover()
    cards = [g for g in hardware["gpus"] if g["uuid"] == args.gpu_uuid]
    if len(cards) != 1:
        raise ValueError("Requested GPU UUID unavailable")
    models = {}
    for path in Path("configs/model_artifacts").glob("*.json"):
        artifact = json.loads(path.read_text(encoding="utf-8"))
        if "digest" in artifact:
            models[artifact["role"]] = artifact["digest"]
    with httpx.Client(base_url=args.controller, timeout=30, headers={"Authorization": "Bearer " + os.environ["CRITICRAG_WORKER_TOKEN"]}) as client:
        response = client.post("/register", json={"worker_id": args.worker_id, "capabilities": {
            "gpu_uuid": args.gpu_uuid, "cuda": hardware["cuda_available"], "gpu": cards[0], "models": models}})
        response.raise_for_status()
        while True:
            response = client.post("/lease", json={"worker_id": args.worker_id, "seconds": 3600})
            response.raise_for_status()
            task = response.json()
            if task:
                identity = {"task_id": task["task_id"], "worker_id": args.worker_id, "lease": task["lease"]}
                try:
                    result = execute(task, f"cuda:{cards[0]['index']}")
                    response = client.post("/complete", json={**identity, "result": result})
                except Exception as exc:
                    response = client.post("/fail", json={**identity, "error": f"{type(exc).__name__}: {exc}"})
                response.raise_for_status()
            if args.once:
                break
            time.sleep(2)


if __name__ == "__main__":
    main()
