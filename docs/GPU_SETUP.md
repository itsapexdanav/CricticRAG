# Windows GPU setup: audit and proposed procedure

Date: 2026-12-06. Phase 1 update: setup and strict placement checks are implemented and executed in the repaired project `.venv`. PyTorch 2.7.1+cu128 executed a CUDA tensor calculation (14.0 on cuda:0). Qualified LLMs and encoders use the one verified RTX 3050; actual reports are under `results/infrastructure/`, `results/qualification/` and `results/smoke/paired/`. See REPRODUCIBILITY.md for current commands and SMOKE_TEST_REPORT.md for measured outcomes. The remaining sections preserve the original Phase 0 discovery/proposal history; statements about missing packages below describe that earlier state.

Current CPU paths: tokenization (including GGUF vocabulary conversion without loading tensor weights), regex/source-anchor preparation, sparse posting construction, dataset parsing, schema/hash checks, storage/networking, rendering and small scalar/count/bootstrap statistics. Heavy embedding/search/BM25/RRF/reranking and all model inference explicitly require CUDA. No secondary evaluator has been qualified or executed. NVML peaks are sampled device-wide observations, not exact model allocation peaks. Sequential unloading verifies release relative to the host baseline; context overflow fails rather than dropping evidence. No drivers, firewall rules or remote machines were changed.

Local RTX 3050 Laptop GPU capability 8.6 and 6 GiB VRAM were verified. Global PyTorch ran a synchronized CUDA tensor calculation successfully. The existing project `.venv` lacks PyTorch/PyYAML and cannot run the configured research pipeline. Preserve it and build a separately named, locked research environment after approval; do not replace drivers or use the global environment as an unrecorded reproducibility dependency.

[Ollama hardware documentation](https://docs.ollama.com/gpu) lists RTX 3050 in its supported 8.6 family and describes UUID-based GPU selection. [PyTorch Windows installation guidance](https://pytorch.org/get-started/locally/) supplies platform-specific CUDA wheels. This supports technical feasibility, not a claim that the proposed models fit or that package combinations have been validated. Select the exact wheel/dependency lock against the measured driver and Python after approval. Native-Windows CUDA tensor retrieval avoids making FAISS-GPU mandatory.

## Read-only discovery commands for each authorized host

Run from the project root in PowerShell. Commands do not install drivers/packages or start inference.

```powershell
python --version
nvidia-smi
nvidia-smi --query-gpu=index,name,uuid,memory.total,memory.used,utilization.gpu,driver_version,compute_cap --format=csv
ollama --version
ollama list
ollama ps
ipconfig
Get-CimInstance Win32_OperatingSystem | Format-List Caption,Version,TotalVisibleMemorySize,FreePhysicalMemory
Get-CimInstance Win32_LogicalDisk -Filter "DriveType=3" | Format-List DeviceID,Size,FreeSpace
python -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available(), torch.cuda.device_count())"
```

Record the interpreter path with `Get-Command python`. To inspect the existing project environment explicitly:

```powershell
.\.venv\Scripts\python.exe -m pip list
.\.venv\Scripts\python.exe -c "import torch; print(torch.cuda.is_available())"
```

The final command currently fails here because torch is absent. This is an observed environment failure, not evidence that the GPU is incompatible. CIM may require read permission outside the agent sandbox; it succeeded through the approved read-only request. No administrative driver commands are needed for the currently working GPU. If another host needs a driver/system change, supply host-specific manual commands for approval rather than executing a generic update.

## Proposed strict GPU contract

- Assign a configured device/UUID explicitly for every model and heavy tensor task; verify input/model devices, available memory and backend placement before/during execution.
- For Ollama, record loaded-model residency (`ollama ps`/backend placement), digest, context and NVIDIA memory/utilization samples; partial CPU offload must fail strict mode. Idle or nonzero VRAM alone is not proof. Backend diagnostics must resolve placement if API fields are ambiguous.
- CUDA dense embeddings/search/top-k, sparse/chunked BM25 and RRF, explicit CUDA reranker and NLI. CPU reference implementations are opt-in historical/reference modes only.
- On OOM, release stage allocations and retry with bounded protocol-approved batch/context settings; record every change. Do not alter evidence semantics silently. Reschedule only on a qualified worker. Stop a task if no compliant execution remains.
- Record cold/warm timings separately, synchronize CUDA around tensor work, include transfer/model-load costs explicitly, distinguish offline evaluator cost from answer latency.
- CPU is intentional for file/database operations, JSON/schema checks, required tokenization, postings preparation, scheduling/HTTP, logs, text rendering and small metric bookkeeping. Use GPU for substantial batched metrics/statistics only when appropriate; document workload/transfer trade-offs.

Use sequential role loading on 6 GiB initially. Quantized weight size does not include KV cache, activations, context and runtime overhead. 7B/8B candidates may not fit fully; no silent offload. Reserve measured memory headroom for the Windows display/runtime. Free RAM at discovery was only ~2.18 GiB; dense-index construction and repeated corpus dictionaries need measured host-memory budgets too. Context/evidence truncation must follow a frozen, recorded policy, particularly for long RAGTruth sources.

## Scripts planned after approval

`scripts/check_gpu.ps1` will export a timestamped structured inventory and exit nonzero for required missing capability. `setup_environment.ps1` will create a separate compatible environment from pinned dependencies and require explicit model-download mode. `start_gpu_worker.ps1` will select a UUID/config and launch a hidden, loopback-only worker with logs/PID state. `stop_gpu_worker.ps1` will stop only the recorded worker process after identity checks. `check_worker_health.ps1` will report host/GPU/model/task capability and health without launching inference. No scripts are falsely presented as existing deliverables in Phase 0.

For lab expansion, run discovery locally on physically accessible authorized machines, collect inventories, then benchmark a small selected worker set. Endpoint LAN binding/firewall/authentication require explicit deployment authorization. No automatic network scan, public endpoint or assumption of remote SSH access.
