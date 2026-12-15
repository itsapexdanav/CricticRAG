from __future__ import annotations

from contextlib import contextmanager
import json
from pathlib import Path
import time
import urllib.request

from gpu.policy import GPUExecutionError, release_cuda, require_cuda, verify_model
from gpu.telemetry import Monitor


class ModelLifecycle:
    """One active model stage; unloading and placement are observable conditions."""
    def __init__(self, device: str, uuid: str, base_url: str = "http://127.0.0.1:11434"):
        self.device = str(require_cuda(device))
        self.uuid, self.base_url = uuid, base_url.rstrip("/")
        self.active: str | None = None
        self.events: list[dict] = []

    def api(self, path: str, body: dict | None = None) -> dict:
        req = urllib.request.Request(self.base_url + path,
                                     data=json.dumps(body).encode() if body is not None else None,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=600) as response:
            return json.load(response)

    def placement(self, artifact: dict) -> dict:
        model = next((m for m in self.api("/api/ps")["models"] if m["digest"] == artifact["digest"]), None)
        if model is None:
            raise GPUExecutionError("Expected model is not loaded")
        if model.get("size_vram", 0) <= 0 or model["size_vram"] < model.get("size", 1):
            raise GPUExecutionError(f"CPU offload or unverifiable Ollama placement: {model}")
        return model

    def unload_ollama(self) -> None:
        for model in self.api("/api/ps")["models"]:
            self.api("/api/generate", {"model": model["name"], "keep_alive": 0})
        for _ in range(40):
            if not self.api("/api/ps")["models"]:
                return
            time.sleep(0.25)
        raise GPUExecutionError("Ollama did not release loaded models")

    @contextmanager
    def stage(self, name: str):
        if self.active is not None:
            raise GPUExecutionError(f"Concurrent model stages prohibited: {self.active} / {name}")
        self.unload_ollama()
        release_cuda()
        monitor = Monitor(self.uuid)
        baseline = monitor.sample()["used_bytes"]
        self.active = name
        started = time.perf_counter()
        try:
            with monitor:
                yield monitor
        finally:
            self.unload_ollama()
            release_cuda()
            released = monitor.sample()["used_bytes"]
            self.events.append({"stage": name, "seconds": time.perf_counter() - started,
                                "baseline_bytes": baseline, "released_bytes": released, **monitor.summary()})
            self.active = None
            if released > baseline + 384 * 1024**2:
                raise GPUExecutionError(f"GPU stage memory not released: {baseline} -> {released}")

    def warm(self, artifact: dict, context: int) -> dict:
        installed = next((m for m in self.api("/api/tags")["models"] if m["name"] == artifact["tag"]), None)
        if installed is None or installed["digest"] != artifact["digest"]:
            raise GPUExecutionError("Model tag/digest differs from pinned artifact")
        started = time.perf_counter()
        self.api("/api/generate", {"model": artifact["tag"], "prompt": "", "keep_alive": "30m",
                                   "options": {"num_ctx": context, "num_gpu": 999, "main_gpu": int(self.device.split(":")[1])}})
        return {"warm_load_seconds": time.perf_counter() - started, "placement": self.placement(artifact)}
