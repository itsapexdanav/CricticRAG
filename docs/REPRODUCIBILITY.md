# Windows reproduction commands

Validated host: Windows 11, Python 3.11.9, RTX 3050 Laptop 6 GiB, driver 610.60. Project PyTorch is 2.7.1+cu128. Use the project interpreter, not global Python. The exact installed package lock is `requirements-v2.lock.txt`; install CUDA torch first so the CUDA build is retained. No driver/firewall changes are required on this validated host.

```powershell
.\scripts\setup_environment.ps1
.\.venv\Scripts\python.exe -m pip install -r requirements-v2.lock.txt
.\.venv\Scripts\python.exe -m pip check
.\scripts\check_gpu.ps1 -Output results/infrastructure/my-host.json
```

Prepare the official dataset and verify immutable revision/checksums:

```powershell
.\.venv\Scripts\python.exe scripts/prepare_datasets.py --revision c103204b9ce28d6bbad859304bf30de72b8ed8fe
.\.venv\Scripts\python.exe -m experiments.sampling
```

FiQA must exist under `data/raw/fiqa/fiqa`; the existing checked download helper is `ingestion.fiqa.download`. It validates the official archive MD5. Do not overwrite benchmark files. The sampling command creates/checks `data/manifests/phases-v2.1.json`, including the approved final human-review IDs; it does not execute final records.

Acquire only the currently selected role artifacts. Existing metadata pins revisions/digests; a different upstream artifact requires review rather than silent replacement. Ollama must already be installed/running locally. Weight storage is several GB and is excluded from Git.

```powershell
.\.venv\Scripts\python.exe scripts/prepare_models.py --role generator
.\.venv\Scripts\python.exe scripts/prepare_models.py --role extractor
.\.venv\Scripts\python.exe scripts/prepare_models.py --role critic
.\.venv\Scripts\python.exe scripts/prepare_models.py --role evaluator
.\.venv\Scripts\python.exe scripts/prepare_models.py --role embedding
.\.venv\Scripts\python.exe scripts/prepare_models.py --role reranker
.\.venv\Scripts\python.exe scripts/prepare_models.py --role nli
```

Qualify the exact output contract/context before a new run. These are small deterministic engineering fixtures, not research sample records or domain-accuracy estimates:

```powershell
.\.venv\Scripts\python.exe -m experiments.model_comparison --role generator --context 8192 --max-tokens 1024
.\.venv\Scripts\python.exe -m experiments.model_comparison --role extractor --context 6656
.\.venv\Scripts\python.exe -m experiments.model_comparison --role critic --context 8192
.\.venv\Scripts\python.exe -m experiments.model_comparison --role evaluator --context 8192
.\.venv\Scripts\python.exe -m experiments.qualify_encoders
```

Strict budgeting tokenizes with metadata from the actual local pinned GGUF, without loading/evaluating model tensors on CPU. Schema and chat-template reserves are included and checked against backend prompt counts. Tokenizer conversion/cache work is CPU infrastructure, not CPU model inference. Unsupported tokenization/placement fails explicitly. Saved old runs may use the earlier conservative byte-bound policy; their source snapshots identify that version.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
$env:CRITICRAG_TEST_GPU = '1'
.\.venv\Scripts\python.exe -m pytest tests/test_gpu_retrieval.py -q
```

A new authorized smoke run uses exactly the frozen five FiQA/five RAGTruth IDs. Choose a new directory; existing runs are never silently overwritten:

```powershell
.\.venv\Scripts\python.exe -u -m experiments.run_paired --config configs/smoke-v2.yaml --run-dir results/smoke/paired/my-new-run
.\.venv\Scripts\python.exe -u -m experiments.run_paired --config configs/smoke-v2.yaml --run-dir results/smoke/paired/my-new-run --resume
.\.venv\Scripts\python.exe scripts/analyze_run.py --run-dir results/smoke/paired/my-new-run
```

Resume requires the original code, model metadata, dependencies, backend version and configuration. A new core version requires a new run ID; every run contains a source archive and content hashes. `--reuse-run PATH --reuse-drafts-only` explicitly preserves compatible initial evidence/drafts while rebuilding verification under a new engineering version. Generation/retrieval provenance is checked; this is not permission to mix incompatible drafts. A saved successful generation response is recovered after a checkpoint crash window rather than generated again.

Dataset-separated exports appear in each run's `fiqa/` and `ragtruth/` subdirectories. Raw stage state and model events remain in SQLite; derived query/claim JSONL, CSV, LaTeX and standalone PNG/SVG figures are separate. `source.zip`, `manifest.json`, `events.json`, `gpu_telemetry.json`, `result.json` and `summary.json` retain provenance and failures.

Start the saved-result dashboard manually:

```powershell
$env:MPLCONFIGDIR = Join-Path (Get-Location) '.cache/matplotlib'
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

Read-only engineering validation and real resume checks for the saved smoke:

```powershell
.\.venv\Scripts\python.exe scripts/validate_smoke.py --run-dir results/smoke/paired/smoke-20261206-v2r2
.\.venv\Scripts\python.exe scripts/validate_dashboard.py --run-dir results/smoke/paired/smoke-20261206-v2r2
.\.venv\Scripts\python.exe scripts/validate_resume.py --run-dir results/smoke/paired/smoke-20261206-v2r2
```

The first two commands write derived check reports without inference. The last invokes the runner with `--resume`; the executed Phase 1 check added no model calls and preserved checkpoint/result/telemetry hashes. Keep its original core source/config/environment to reproduce that outcome. Set the project MPLCONFIGDIR before LaTeX/plot exports as well, since pandas may initialize Matplotlib before the plotting helper sets it.

Then open `http://127.0.0.1:8501`. Navigation does not launch inference. Worker/controller commands are in DISTRIBUTED_EXECUTION.md and are optional; no lab deployment is authorized. Pilot/final remain disabled in the phase approval file. No actual human labels or missing historical model digests can be reconstructed from automated outputs.
