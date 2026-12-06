# Phase 1 implementation report

Date: 2026-12-06. Work is on branch `research/criticrag-v2` from historical HEAD `d91d4dd`. No history rewrite or commit was performed. Phase 1 implementation and one-GPU smoke engineering validation were carried out; scientific validation and several future execution capabilities remain partial. All requested benchmark execution stopped after the same 5 FiQA + 5 RAGTruth smoke IDs.

The latest smoke has 8 completed records, 2 partial records with invalid independent labels, and 0 record failures. All 10 E1/E5 pairs share immutable drafts/evidence and original claim populations. All saved engineering invariants, real resume and dashboard checks passed. Retention is only 4/39 supported FiQA claims and 9/31 RAGTruth claims, so research effectiveness is not demonstrated and immediate pilot scaling is not recommended.

## Implemented changes

- Repaired the project `.venv`, installed/locked CUDA torch and verified execution on the existing GPU. Exact packages, model artifacts/licenses/templates/digests and dataset revisions are recorded. Created the authorized research branch after resolving Git write permission; historical results remain intact.
- Added strict GPU policy, hardware discovery, runtime tensor/model placement, Ollama full-residency checks, sampled NVML telemetry, sequential loading/warmup/unload/release verification, bounded retries and adaptive encoder batching. No CPU inference/offload fallback, driver changes, firewall changes, network scan or remote service deployment.
- Upgraded existing BM25/dense/RRF/reranker implementations with CUDA numerical work, deterministic ties, persistent pinned embedding caches, full-corpus FiQA retrieval and complete score/rank/evidence traces.
- Added immutable schemas/draft and evidence hashes, semantic atomic extraction with exact original anchors/offsets, permanent content-based IDs, five-state evidence-bound judgments, windowed NLI/source alignment, selective correction/withholding and explicit abstention.
- Added blinded independent evaluation after saved decisions, cited-only NLI accounting, fixed-original-denominator metrics, supported preservation/removal, retrieval metrics, RAGTruth original human-span detection, answer rubrics, clustered exploratory summaries and complete failure coverage.
- Added strict FiQA/RAGTruth adapters, official data integrity manifests, disjoint seeded phase/source-group sampling and reproducible final human subset of 50 records per dataset.
- Added immutable SQLite checkpoints/raw response recovery, provenance/source/environment snapshots, compatible draft reuse, tested resume, overwrite rejection and separate exports including JSONL/CSV/LaTeX/PNG/SVG.
- Replaced placeholder entry points with real paired/ablation/model qualification execution and separate E6 additional retrieval. Added approval gates and final protocol-freeze checks.
- Added authenticated persistent local worker/controller queue interfaces, lease recovery/model matching/idempotency, PowerShell launch/health/stop scripts, human annotation templates/import/agreement/adjudication support and eleven saved-result Streamlit views. Partial capabilities are listed below.

## File inventory and issue status

The complete nonignored changed/created file list is [PHASE1_FILE_INVENTORY.txt](PHASE1_FILE_INVENTORY.txt), generated with Git including untracked files. Project-local virtual-environment/cache/model/dataset files are intentionally ignored; exact package/artifact/data identities are captured in locks and manifests. No claim is made that every generated venv file is source code.

All nineteen issue IDs, original problems, affected files, proposed/actual fixes, tests, validation and remaining limitations appear in [ISSUE_RESOLUTION_MATRIX.md](ISSUE_RESOLUTION_MATRIX.md). Pairing/persistence/device/retrieval invariants are engineering-validated. Semantic extraction/citation/reference validity, full ablation execution, human outcomes, remote research scheduling and old optional PDF tooling remain partial.

## Actual qualifications and hardware evidence

| Role | Passed | Context | Output cap | Mean fixture call s | Largest sampled call GiB | Mean decoded tokens/s | Saved report |
|---|---|---|---|---|---|---|---|
| generator | True | 8192 | 1024 | 0.578 | 2.743 | 65.05 | results/qualification/generator-20261205T215827Z.json |
| extractor | True | 6656 | 1536 | 3.427 | 5.186 | 57.11 | results/qualification/extractor-20261205T220152Z.json |
| critic | True | 8192 | 512 | 1.763 | 5.681 | 35.16 | results/qualification/critic-20261205T215853Z.json |
| evaluator | True | 8192 | 512 | 1.139 | 2.911 | 72.12 | results/qualification/evaluator-20261205T215906Z.json |
| encoders | True | encoder windows | N/A | See artifact | See artifact | N/A | results/qualification/encoders-20261205T213533Z.json |

These are deterministic tiny fixtures, not broad task accuracy. Generator tested grounded citation output; extractor decomposed three facts with valid offsets/numbers; critic/evaluator each passed support/missing-information/explicit-conflict fixtures. Latest encoder qualification passed embedding/reranking/NLI GPU checks. Earlier failures are preserved: compact Llama 3.2 could not reliably classify the fixture, so the already-installed Llama 3 8B Q4_0 was progressively qualified. Mistral/other large alternatives and secondary evaluation are not enabled or claimed qualified. Full sampled load/unload/memory traces and raw schema outputs are in each report.

GPU: NVIDIA RTX 3050 6GB Laptop, UUID `GPU-2f52a94c-6c60-edb1-5816-452b89d3d5a0`, compute 8.6, driver 610.60, project torch 2.7.1+cu128/Python 3.11.9. The local synchronized CUDA tensor calculation returned 14.0. `results/infrastructure/hardware-phase1.json` records the host. R2 has 203/203 before/after fully resident observed LLM calls; maximum sampled call memory is about 5.683 GiB. Per-dataset latency, tokens/s, stage telemetry, reused generation provenance and measurement limitations are detailed in the smoke report. No claim is made about the unverified lab GPUs.

## Tests and experiment outcomes

- Offline suite: `python -m pytest -q` → 33 passed, 2 intentionally skipped GPU tests, one Starlette/AnyIO deprecation warning. Explicit `CRITICRAG_TEST_GPU=1 python -m pytest tests/test_gpu_retrieval.py -q` → 2 passed. No test failures.
- Real smoke engineering validation: 15 saved invariant checks passed; real resume performed no new inference and left immutable state/results/GPU evidence unchanged.
- Dashboard: all eleven views rendered on All/FiQA/RAGTruth selections (33 checks) with network access denied; no rendering failures. Server was not automatically launched.
- Dependency compatibility passed; Python syntax parsed; historical result diff and whitespace validation were checked. Exact final evidence is in `results/infrastructure/validation.json`.
- Unexecuted: actual new human judgments, secondary model, full live ablations/E6, remote worker deployment and a clean second-host environment installation. None is counted as passed.

Dataset-separated results, baseline comparisons, supported retention, hallucination detection, citation support, answer completeness, failed/partial records and exact denominators are in [SMOKE_TEST_REPORT.md](SMOKE_TEST_REPORT.md). General factual answer correctness is N/A without references. No statistical significance or novelty claim is made. Earlier attempts and all qualification failures remain visible.

## Remaining blockers and pilot recommendation

1. Supported information retention is unacceptable for a preservation claim. Human review must distinguish extraction fidelity, NLI disagreement and critic/reference errors. No outcome-driven threshold tuning or record substitution was used.
2. One independent label per dataset is INVALID. Gemma passed basic fixtures but is not a validated domain reference; its full-claim and citation/evidence decisions require human calibration. Secondary evaluator not qualified.
3. Sentence-anchor hallucination projection has low exact/character overlap. Summary/Data2txt rubric uses short task labels; full prompt retention does not establish rubric task fidelity. Human extraction/completeness/reference validation and final statistical margins remain pending.
4. Worker infrastructure currently handles probes/qualification and persistent task orchestration, not full distributed research-record execution. Multi-GPU/backend isolation, remote failover and throughput are unvalidated. E6 is implemented/offline-tested but not live-run and needs stronger provenance qualification before research use.
5. Optional historical PDF font/dependency portability and some duplicate legacy comments/ignore entries remain cleanup. Existing guide/metrics are preserved historical artifacts, not the current protocol. Prior research paper unavailable; paper-dependent review and a sourced literature/novelty assessment remain pending.
6. Matplotlib may choose its default user cache through pandas LaTeX export before plot setup; exports succeed via temporary cache. Set project MPLCONFIGDIR before export/dashboard. This is infrastructure only. Final clean-host lock installation remains unexecuted.
Recommend reviewing/calibrating on these saved smoke outputs before approving the 25+25 pilot. The proposed baseline configuration is pinned Qwen 3B / Phi 3.5 / Llama 3 8B / Gemma 2, BGE-base and reranker, DeBERTa NLI, candidate 50/context 5/evaluation 10/RRF 60, sequential roles and current context/output caps. Threshold 0.8 is an engineering starting point, not a validated pilot policy. Agree preservation, extraction/span and evaluator criteria before any pilot; freeze after the approved pilot before final.

## Research documentation and commands

Updated baseline audit/plan/log/hardware/GPU documents and added architecture, methodology, dataset/experiment/metric/statistical/human/distributed/model selection/error/reproducibility reports, provisional paper outline and changelog. Exact Windows setup/qualification/dataset/test/run/resume commands are in [REPRODUCIBILITY.md](REPRODUCIBILITY.md). A prior paper was not supplied and no citations/findings were fabricated.

```powershell
$env:MPLCONFIGDIR = Join-Path (Get-Location) '.cache/matplotlib'
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

Open http://127.0.0.1:8501 and select `smoke-20261206-v2r2`. Exact saved result root: `results/smoke/paired/smoke-20261206-v2r2/`; earlier `smoke-20261206-v2` and `smoke-20261206-v2r1` remain alongside it. Dataset-separated query/claim/metric/figure exports are inside `fiqa/` and `ragtruth/`. No pilot, final experiment or additional-GPU deployment was started.
