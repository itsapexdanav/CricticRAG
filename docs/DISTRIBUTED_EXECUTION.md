# Local worker interface and future lab deployment

Implemented modules: authenticated FastAPI controller, SQLite task/worker registry, capability-aware leasing by role/digest, bounded attempts, expiry recovery, idempotent result commit and worker polling. Queue tests exercise stale/foreign leases, worker failure, duplicate submission/completion, retry exhaustion and HTTP authentication. This is infrastructure validation, not evidence of lab throughput.

Only one local GPU is verified. No lab hosts were scanned, contacted or occupied. Services are loopback-only by default, require `CRITICRAG_WORKER_TOKEN`, and are not automatically started. Worker job types are CUDA probes and explicit model qualification; arbitrary shell execution is rejected. The primary research runner itself uses durable local stage batching and does not require workers.

Multi-host research-record scheduling and throughput tuning remain deployment work to validate on authorized hardware. Qualification workers currently require an isolated single visible GPU for nonzero physical-device selections; do not treat physical VRAM as pooled memory or assume an existing Ollama service obeys another worker's GPU environment. Discover and bind each host/backend explicitly before deployment. A controller owns its SQLite database locally; do not place it on a shared network filesystem.

PowerShell startup/stop/health scripts exist under `scripts/`. Starting services is optional and requires deliberate manual invocation. A loopback controller command is:

```powershell
# Set a private token in this shell; do not commit its value.
.\.venv\Scripts\python.exe -m uvicorn distributed.controller:create_app --factory --host 127.0.0.1 --port 8765
```

No firewall changes, LAN binding, driver installation or public endpoints are authorized. Real multi-machine lifecycle, failure injection, GPU binding and throughput measurements remain pending separate deployment approval.
