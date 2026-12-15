from __future__ import annotations

from datetime import datetime, timezone
import threading
import time

import pynvml


class Monitor:
    """NVML device-wide telemetry, including Ollama allocations outside PyTorch."""
    def __init__(self, uuid: str, interval: float = 0.25):
        pynvml.nvmlInit()
        self.handle = pynvml.nvmlDeviceGetHandleByUUID(uuid)
        self.interval = interval
        self.samples: list[dict] = []
        self.errors: list[str] = []
        self.stop_event = threading.Event()
        self.thread = None

    def sample(self) -> dict:
        memory = pynvml.nvmlDeviceGetMemoryInfo(self.handle)
        util = pynvml.nvmlDeviceGetUtilizationRates(self.handle)
        return {"timestamp": datetime.now(timezone.utc).isoformat(), "used_bytes": memory.used,
                "total_bytes": memory.total, "gpu_utilization_percent": util.gpu}

    def _run(self):
        while not self.stop_event.is_set():
            try:
                self.samples.append(self.sample())
            except pynvml.NVMLError as exc:
                self.errors.append(str(exc))
            self.stop_event.wait(self.interval)

    def __enter__(self):
        self.started = time.perf_counter()
        self.samples.append(self.sample())
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        return self

    def __exit__(self, *_):
        self.stop_event.set()
        self.thread.join(timeout=2)
        self.samples.append(self.sample())
        self.elapsed_seconds = time.perf_counter() - self.started

    def summary(self) -> dict:
        return {"samples": self.samples, "sample_errors": self.errors,
                "peak_device_used_bytes": max((s["used_bytes"] for s in self.samples), default=None),
                "peak_gpu_utilization_percent": max((s["gpu_utilization_percent"] for s in self.samples), default=None),
                "interval_seconds": self.interval, "scope": "device-wide sampled memory; not exclusive process allocation"}
