from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys

import psutil
import torch


def discover() -> dict:
    result = subprocess.run(["nvidia-smi", "--query-gpu=index,name,uuid,memory.total,memory.used,utilization.gpu,driver_version,compute_cap", "--format=csv,noheader,nounits"],
                            capture_output=True, text=True, check=True)
    fields = ["index", "name", "uuid", "memory_total_mib", "memory_used_mib", "utilization_percent", "driver", "compute_capability"]
    cards = [dict(zip(fields, (v.strip() for v in line.split(",")))) for line in result.stdout.splitlines()]
    return {"timestamp": datetime.now(timezone.utc).isoformat(), "python": sys.version,
            "executable": sys.executable, "os": platform.platform(), "gpus": cards,
            "torch": torch.__version__, "torch_cuda_build": torch.version.cuda,
            "cuda_available": torch.cuda.is_available(), "cuda_count": torch.cuda.device_count(),
            "ram": dict(psutil.virtual_memory()._asdict()), "disk": dict(shutil.disk_usage(".")._asdict())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("results/infrastructure/hardware.json"))
    args = parser.parse_args()
    report = discover()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not report["cuda_available"]:
        raise SystemExit("CUDA unavailable: no CPU fallback")
