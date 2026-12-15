from __future__ import annotations

import gc
from typing import Callable, TypeVar

import torch

T = TypeVar("T")


class GPUExecutionError(RuntimeError):
    pass


def require_cuda(device: str = "cuda:0", minimum_free_bytes: int = 0) -> torch.device:
    selected = torch.device(device)
    if selected.type != "cuda" or not torch.cuda.is_available():
        raise GPUExecutionError(f"Strict GPU mode requires CUDA, requested {device}")
    if selected.index is None:
        raise GPUExecutionError("Use an explicit CUDA device index")
    if selected.index >= torch.cuda.device_count():
        raise GPUExecutionError(f"CUDA device does not exist: {device}")
    torch.cuda.set_device(selected)
    free, _ = torch.cuda.mem_get_info(selected)
    if free < minimum_free_bytes:
        raise GPUExecutionError(f"Insufficient free VRAM: {free} < {minimum_free_bytes}")
    return selected


def verify_model(model, device: str = "cuda:0") -> None:
    selected = require_cuda(device)
    devices = {p.device for p in model.parameters()} | {b.device for b in model.buffers()}
    if not devices or devices != {selected}:
        raise GPUExecutionError(f"Model placement {devices}, required {selected}; CPU offload forbidden")


def release_cuda() -> None:
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.synchronize()
        torch.cuda.empty_cache()


def adaptive_batches(items: list[T], operation: Callable, batch_size: int = 16,
                     on_retry: Callable | None = None) -> list:
    """Retry only the failed batch on CUDA OOM; never move execution to CPU."""
    if batch_size < 1:
        raise ValueError("batch_size must be positive")
    output, offset, size = [], 0, batch_size
    while offset < len(items):
        try:
            output.extend(operation(items[offset:offset + size]))
            offset += size
        except torch.OutOfMemoryError:
            if size == 1:
                raise GPUExecutionError("CUDA OOM at batch size 1; task stopped")
            release_cuda()
            size = max(1, size // 2)
            if on_retry:
                on_retry({"error": "CUDA_OOM", "batch_size": size, "offset": offset})
    return output


def stable_topk(scores: torch.Tensor, ids: list[str], k: int) -> list[int]:
    """CUDA stable sort by score after lexicographic ID ordering for exact ties."""
    if scores.device.type != "cuda":
        raise GPUExecutionError("Ranking scores must be CUDA tensors")
    if len(ids) != scores.numel() or k < 1:
        raise ValueError("Invalid ranking inputs")
    order = sorted(range(len(ids)), key=ids.__getitem__)
    idx = torch.tensor(order, device=scores.device, dtype=torch.long)
    ranked = torch.argsort(scores[idx], descending=True, stable=True)[:k]
    return idx[ranked].tolist()
