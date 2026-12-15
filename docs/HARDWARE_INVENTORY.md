# Phase 0 hardware discovery

Date: 2026-12-06 (Asia/Calcutta). One local Windows host inspected. Snapshot values change with workload. No lab-wide discovery or scanning was performed.

Phase 1 addition: the repaired project `.venv` now runs torch 2.7.1+cu128 and passed synchronized CUDA execution (14.0 on cuda:0). Actual model/encoder qualifications and the ten-ID smoke were executed on this same UUID, with full-residency checks and sampled NVML telemetry. See `results/infrastructure/hardware-phase1.json`, `results/qualification/` and SMOKE_TEST_REPORT.md. This does not verify any laboratory GPU. Earlier missing-environment statements in the audit describe the Phase 0 state.

| Property | Measured result |
|---|---|
| OS | Microsoft Windows 11 Home Single Language, 10.0.26300 |
| Python | 3.11.9, global executable under user's Python311 installation |
| Local GPU count | 1 |
| GPU name | NVIDIA GeForce RTX 3050 6GB Laptop GPU |
| UUID | `GPU-2f52a94c-6c60-edb1-5816-452b89d3d5a0` |
| Compute capability | 8.6 (`nvidia-smi` query) |
| VRAM | 6,144 MiB total, 150 MiB used at initial discovery |
| Initial utilization | 0%; WDDM driver mode |
| NVIDIA driver | 610.60 |
| NVIDIA CUDA compatibility display | CUDA UMD Version 13.3; not evidence that CUDA toolkit is installed |
| Visible physical RAM | 16,454,352 KiB, approximately 15.69 GiB |
| Free physical RAM | 2,281,808 KiB, approximately 2.18 GiB at snapshot |
| C: disk | 483,211,079,680 bytes total; 87,573,561,344 bytes free at CIM snapshot (~81.56 GiB) |
| Ollama | 0.40.19; `ollama ps` showed no loaded models |
| Project `.venv` | Python 3.11.9, only criticrag 0.1.0, pip 24.0 and setuptools 65.5.0 in package metadata |
| Global installed packages | torch 2.12.1+cu132, PyYAML 6.0.2, sentence-transformers 3.3.1, NumPy 2.4.6, PyMuPDF 1.25.1 |
| Global PyTorch CUDA | build 13.2, available=True, device_count=1 |
| Project PyTorch CUDA | Import failed: `ModuleNotFoundError: No module named 'torch'` |
| Actual CUDA execution probe | Sum of squares [1,2,3] returned 14.0 on `cuda:0`; explicit synchronize; peak tensor allocation 1,536 bytes |

The device probe confirms basic global-Python CUDA tensor execution only. It does not validate model inference, GPU retrieval, Ollama full placement, peak model VRAM or sustained throughput. Global package compatibility has not been established by a clean install or full inference test. No package version was installed/changed.

`ipconfig` showed active Wi-Fi with a private IPv4 address/default gateway and an Ethernet 2 private adapter without a gateway, with several disconnected adapters. This establishes local interface configuration only. No inference that lab computers share a LAN, that Ethernet 2 is usable for workers, or that SSH/firewall access is available is justified. Exact local IPs are not needed in reproducibility manifests.

## Commands and permission observations

Executed `python --version`, `nvidia-smi`, GPU CSV queries for name/UUID/VRAM/usage/utilization/driver and compute capability, `ollama --version`, `ollama list`, `ollama ps`, `ipconfig`, environment package inspection and a tiny CUDA tensor probe. Read-only OS/RAM/disk CIM queries were denied in the sandbox and then completed through approved escalation. No drivers, firewall, services or system settings were changed.

Installed Ollama artifacts:

| Tag | Local short ID | Listed size |
|---|---|---|
| `llama3.2:latest` | `a80c4f17acd5` | 2.0 GB |
| `llama3:latest` | `365c0bd3c000` | 4.7 GB |
| `nomic-embed-text:latest` | `0a109f422b47` | 274 MB |

No active model means no present full-residency information can be inferred from `ollama ps`. Do not report a CPU fallback count of zero from an idle snapshot; that metric is unmeasured for model inference.

## Unverified hardware

The reported 30-50 lab GPUs have not been inspected. Their host layout, exact model/VRAM, drivers, network connectivity, physical authorization, power/thermal constraints, free disk/RAM and scheduling availability remain unknown. Do not sum their reported VRAM into an available memory pool. Inventory each authorized host manually before worker deployment. No remote access credentials are required for the initial one-GPU smoke plan.
