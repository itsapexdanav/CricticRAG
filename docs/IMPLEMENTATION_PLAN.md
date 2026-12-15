# CriticRAG 2.0 implementation plan

Date: 2026-12-06. Phase 1 was approved and implementation/smoke validation is recorded in PHASE1_IMPLEMENTATION_REPORT.md and SMOKE_TEST_REPORT.md. This plan preserves the original proposal; it is not a completion checklist. The approved final human subset is now 50 FiQA plus 50 RAGTruth, superseding smaller proposed subsets. Progressive qualification selected Llama 3 8B rather than the failed compact critic. Pilot/final and remote deployment remain unapproved. Issue IDs refer to [PROBLEM_ANALYSIS.md](PROBLEM_ANALYSIS.md).

## Proposed primary architecture

```mermaid
flowchart TD
  D[Versioned dataset record] --> A{Dataset}
  A -->|FiQA| R[GPU hybrid retrieval and ranking]
  R --> G[Generate once]
  A -->|RAGTruth| O[Original response and source context]
  G --> I[Immutable hashed draft and evidence snapshot]
  O --> I
  I --> X[Atomic extraction with permanent IDs and source offsets]
  X --> B[E1 original answer]
  X --> C[E5 primary critic and GPU NLI assist]
  C --> S[Bounded evidence sufficiency policy]
  S --> F[Selective correction or explicit abstention]
  X --> E[Blinded independent reference judgments]
  E --> M[Paired original-claim ledger and final-answer evaluation]
  B --> M
  F --> M
  M --> T[Transactional versioned artifacts and grouped statistics]
  T --> U[Saved-result Streamlit dashboard and exports]
```

Evaluation payloads contain only blinded claim text/opaque IDs and the fixed reference evidence, optionally task/question as needed. They omit experimental condition, action, primary verdict/confidence/rationale and retention. Primary correction cannot read independent or secondary evaluator labels. Judge original claims once against the common initial context for retention/removal measures; evaluate final/new claims independently where needed. Hash draft text, evidence text/order and complete configuration separately. Parent-child claim mapping must distinguish a paraphrase from a new claim.

Primary correction remains post-generation verification, with no unrestricted regeneration. SUPPORTED is retained; CONTRADICTED requires logged conflict; UNSUPPORTED removal follows the prevalidated policy. UNCERTAIN receives bounded checks on the same evidence, then an explicit unresolved decision; INVALID invokes bounded structured recovery or technical failure. Do not invent a consensus threshold now: calibrate on development/pilot labels, document the critic/NLI disagreement policy and freeze it before final. Pure substring validation does not establish semantic extraction faithfulness. When atomic claims share a source sentence, conservatively render only verified propositions and audit for new claims/meaning changes. If reliable facts cannot be retained, explicitly abstain. An extraction failure is a technical failure, not a valid abstention.

E1-E5 share immutable draft/evidence. E0 preserves historical behavior separately. E2 same-model/sentence; E3 cross-model/sentence; E4 cross-model/atomic; E5 adds NLI-assisted selective filtering. E6 alone adds targeted retrieval for FiQA, stores both context versions and evaluates both. Fresh generation on RAGTruth is not part of primary detection. Regeneration is an optional separately approved condition with independent verification of every introduced claim.

## Proposed model qualification and deployment

Candidate availability was checked against official libraries/model cards on the audit date. Availability is not validation or approval of a final role assignment. Explicit tags still require full local digests, GGUF metadata, source revisions and license records; no `latest` tags in frozen experiments.

| Role | Candidate for qualification | Deployment decision |
|---|---|---|
| Generator | `qwen2.5:3b-instruct-q4_K_M`; compare requested 7B on available hardware | Compact 3B first for memory margin; select quality only after pilot |
| Atomic extractor | `phi3.5:3.8b-mini-instruct-q4_K_M` | Separate Phi family; test offset/qualifier preservation, not just JSON validity |
| Primary critic | Existing Llama 3.2 3B artifact, resolve explicit quantization tag/digest | Smaller than installed Llama 3 8B-class artifact; no assumed residency |
| Independent evaluator | `mistral:7b-instruct-v0.3-q4_K_M` | Conditional on full-GPU fit at approved context; no CPU offload |
| Secondary evaluator | `gemma2:2b-instruct-q4_K_M` | Independent secondary judgments, never correction input |
| Dense/reranker | Existing MiniLM/BGE reranker as references; compare `BAAI/bge-base-en-v1.5` | Explicit CUDA; pin revisions and measure context/VRAM |
| NLI | `cross-encoder/nli-deberta-v3-base` | DeBERTa family; inspect label order; calibrate on domain evidence |

Qwen 3B model card lists `qwen-research`; Phi lists MIT; Llama and Gemma have custom terms. Do not assume all sizes of a model family have the same license. The NLI card lists Apache-2.0 and outputs contradiction/entailment/neutral. BGE, MiniLM, Mistral exact license/revision records remain to be captured before acquisition/selection. No legal suitability determination is made here.

On one 6 GiB GPU, run role stages sequentially, release/unload models between large stages and verify residency each time. Do not claim all roles fit concurrently. If Mistral fails full-GPU/context qualification, Gemma may be considered as primary independent evaluator, but then the secondary role needs a different qualified family; do not quietly reuse Gemma or an intervention model as independent secondary evaluation. Treat long-context failure as a recorded blocker; preserve exact context/truncation and use a predeclared evidence window protocol rather than truncating opportunistically. Stage role batches only with persisted drafts and deterministic task order.

Qualification records: structured-output reliability, extraction coverage/faithfulness, detection precision/recall against development human labels, full placement, context capacity, peak VRAM, latency, throughput, quantization, model digest/revision, prompt hash, seed, temperature/top-p/output limits. Warm-up/cold start separate. Candidate quality and hardware throughput are currently unknown.

Sources: [Qwen tags](https://ollama.com/library/qwen2.5/tags), [Phi tags](https://ollama.com/library/phi3.5/tags), [Mistral tags](https://ollama.com/library/mistral/tags), [Gemma tags](https://ollama.com/library/gemma2/tags), [Qwen card](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct), [Phi card](https://huggingface.co/microsoft/Phi-3.5-mini-instruct), [Llama card](https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct), [Gemma card](https://huggingface.co/google/gemma-2-2b-it), [NLI card](https://huggingface.co/cross-encoder/nli-deberta-v3-base).

## File-by-file work packages and order

| Order | Existing files to modify / new files to add | Purpose and acceptance evidence |
|---:|---|---|
| 1 | `pyproject.toml`, `.gitignore`, `.env.example`; new Windows lock/config files; `scripts/setup_environment.ps1` | Separate clean environment, compatible pinned CUDA packages, explicit artifact downloads; clean installation and `pip check` |
| 2 | New `gpu/discovery.py`, `gpu/policy.py`, `gpu/telemetry.py`; `scripts/check_gpu.ps1`, `start_gpu_worker.ps1`, `stop_gpu_worker.ps1`, `check_worker_health.ps1` | Capability/UUID/device inventory, strict fail-closed placement, adaptive batching and bounded OOM; no-CUDA/offload failure tests |
| 3 | New shared validated schemas in `pipeline/schemas.py`, `experiments/storage.py`; extend `pipeline/retrieval_cache.py` | Hashes, immutable drafts/evidence, permanent claim IDs, versioned artifacts and resumable checkpoints; tamper/crash/duplicate tests |
| 4 | `ingestion/fiqa.py`, `configs/dataset.yaml`; new `ingestion/dataset.py`, `ingestion/ragtruth.py`, `experiments/sampling.py` | Validate full corpus/qrels and source/response joins; deterministic disjoint manifests with hashes and group leakage checks |
| 5 | `retrieval/bm25.py`, `dense_search.py`, `rrf.py`, `hybrid.py`, `reranker.py`, `configs/retrieval.yaml` | Sparse/chunked CUDA BM25, CUDA embedding/search/fusion/reranking, separate depths; reference parity and device tests |
| 6 | `generation/generator.py`, `configs/models.yaml`; new role prompts/version metadata | Backend placement validation, bounded context/token/seed options, role pinning and model qualification |
| 7 | `generation/claim_extractor.py`; new extraction schemas/prompts | Configurable semantic extraction with source offsets plus preserved historical heuristic; annotated fixture tests |
| 8 | `critic/verifier.py`, `evidence_checker.py`, `correction.py`; new `critic/nli.py`, policy YAML | Five states, checked evidence spans, bounded retries, NLI/disagreement handling, explicit abstention and full decision ledger |
| 9 | `pipeline/baseline.py`, `critic_rag.py`; new `pipeline/paired.py`; `experiments/run_rag.py` | One shared draft and evidence; consistent callable/CLI behavior; one-generation fake-backend integration test |
| 10 | New `evaluation/independent.py`, `evaluation/human_annotations.py`; annotation guidelines | Blinded evaluation, human export/import/adjudication, separate primary/secondary labels; leakage and agreement tests |
| 11 | All `evaluation/` metric modules; new `evaluation/span_metrics.py`, `evaluation/answer_metrics.py`; `experiments/calculate_metrics.py` | Numerators/denominators, coverage, removal/preservation, semantic citations, RAGTruth spans, answer rubrics and grouped paired analysis |
| 12 | `experiments/ablations.py`, `model_comparison.py`, `run_baseline.py`, `run_critic.py`, registry and experiment YAMLs | Actual execution and aggregation, versioned E0-E6, prevent overwrite; condition dispatch tests |
| 13 | New `distributed/controller.py`, `worker.py`, `queue.py`, client/config | Persistent local task queue, capabilities, leases/heartbeats, bounded retries/timeouts and idempotent collection; local simulation first |
| 14 | New `dashboard/app.py`, loaders, view modules, export helpers, Streamlit theme | Eleven saved-result views, actual provenance and missing data; no page-triggered inference; export/schema/UI checks |
| 15 | Root diagnostics and new `tests/` offline/integration/GPU fixtures | Safe collection, actual assertions, explicit opt-in inference; run focused suite followed by required integration/device checks |
| 16 | README/CHANGELOG and research documents listed below | Accurate implemented/tested/validated status, evidence-linked reports and repeatable commands |

The schemas/storage layer precedes expensive inference so every later step is auditable. Preserve trusted BM25/RRF CPU implementations as explicit reference/historical modes; strict mode cannot select them silently. Use sparse postings/CSR or chunked indexed tensors rather than a dense document-term matrix. Cache corpus vectors with model revision, preprocessing and dtype metadata; transfer chunks to CUDA for search when necessary. Keep tie-breaking deterministic by document ID and test numerical tolerances. No mandatory FAISS-GPU dependency on Windows.

## Distributed plan

Only one local GPU has been discovered. No lab topology, LAN access, remote account or SSH availability is assumed. Smoke runs on one GPU; physical access and one-at-a-time scripts suffice. For several GPUs in one host, assign explicitly selected UUIDs to role/query workers with bounded memory/concurrency. For multiple Windows hosts, use FastAPI workers, HTTPX clients, local Ollama/PyTorch and a controller-owned persistent SQLite queue. Do not put SQLite on a network share: the controller alone writes it and workers submit via API.

Task identity includes run/dataset/source/response/condition/stage and configuration hash. Use task leases, heartbeats, attempt limits, timeouts, unique result constraints and idempotent commits. Route by verified model/digest/context/VRAM capability, then measured throughput/load. Prefer replicated models and independent records over cross-host sharding; memory is not pooled. Keep worker endpoints loopback-only initially. LAN binding/authentication, authorized machines and firewall changes require a separately approved deployment. No automatic use of all 30-50 reported GPUs. Determine worker count from pilot throughput; native-Windows distributed framework suitability must be tested rather than assumed.

## Dataset and evaluation protocol

Local FiQA has 57,638 corpus passages and official train/dev/test qrel query counts 5,500/500/648. Keep complete corpus. Proposed sampling: smoke 5 and pilot 25 distinct dev queries, final 150 test queries excluding historically inspected IDs, using seed 17 with deterministic sorted-ID sampling and immutable manifests. The final exclusion list and resulting population limitation must be explicit. Do not inspect final outcomes while tuning. Split/corpus/version/license provenance must be frozen. Qrels score retrieval relevance only; independently label draft claims and define human answer correctness/completeness rubrics.

RAGTruth official schema joins `response.jsonl` to `source_info.jsonl` on `source_id`, preserving original response, labels, generation metadata, quality flags, split and task type. It has QA/Data2txt/Summary tasks and flags including `implicit_true` and `due_to_null`; preserve these rather than equating all annotations with factual falsehood. Proposed inclusion is all three tasks, stratified by available category counts, reported separately. Validate current dataset revision/licenses/offset indexing and official split/source grouping before freezing. Use source-disjoint train groups for smoke/pilot and test groups for final; if groups cross official splits, quarantine overlap and record exclusions before sampling. No new responses against old labels and no RAGTruth retrieval metrics.

Span protocol to freeze before final: source-response character offsets validated against annotated substrings, interval union so overlaps are not double-counted, character-overlap micro precision/recall/F1 plus exact span and response-level detection; publish matching rules and exclusions. Claim-level gold labels require a declared mapping rule and manual validation; overlap alone does not establish every atomic proposition's truth. Keep published span labels and independently judged evidence support distinct. Corrected responses need new evaluation for preservation; original hallucination spans alone do not establish answer completeness.

| Phase | FiQA | RAGTruth | Gate |
|---|---:|---:|---|
| Smoke | 5 | 5 | Exactly 10; report actual failures and stop for approval |
| Pilot | 25 | 25 | Exactly 50; calibration/ablations, freeze config and stop for approval |
| Final | 150 | 150 | Exactly 300 only after explicit approval; no tuning |

Total planned unique records: 360; group identities remain disjoint across phases. Existing runs are not counted as new smoke/pilot completions. Do not replace difficult or failed records silently. Additional development fixtures/model qualification do not count toward research sample totals and must have distinct logs.

Primary proposed comparison is E1 versus E5, on the common original draft population, reporting residual unsupported/contradicted rate and supported retention jointly. Report final-answer rates alongside fixed-denominator measures, explicit abstention/failure/evaluation coverage, and no success claim from shorter answers alone. Removal precision/recall/F1 use independently validated labels. Store each numerator and denominator; undefined is null. Separate FiQA and RAGTruth findings, evidence faithfulness and factual correctness, and pipeline versus offline-evaluation latency.

Statistical proposal: paired per-query differences with query bootstrap for FiQA, source-group bootstrap for RAGTruth; 95% confidence intervals and effect sizes; McNemar only for valid paired binary endpoints with missingness reported. Do not bootstrap claims as independent samples. Exploratory ablations are labeled and multiplicity handled in the preregistration. Formal success criteria/non-inferiority margins remain unapproved; targets from the request are aspirations, not thresholds for manipulating data. Freeze analysis, model/prompt/context policies, seed, all thresholds and primary endpoint before final. Human annotations require real independent annotators and adjudication; availability is currently a blocker for human-validated conclusions.

Proposed FiQA human-validation workload, subject to approval: both annotators independently review all 25 pilot queries, then a preselected seeded random subset of 30 of the 150 final queries. Review all original claims, extraction coverage, evidence/citation support, and answer correctness/completeness; derive incorrect-removal measures only after blinded labels are locked. Annotation exports conceal critic decisions/condition labels; answer-level comparisons use randomized blinded presentation. Report pre-adjudication Cohen's kappa and raw agreement, disagreements/adjudication, critic/evaluator confusion matrices, precision/recall/F1 and annotation coverage. If a label class is absent or a statistic undefined, report null and counts. Pilot workload estimates must use actual claim counts before committing annotator time. This subset estimates human validity with uncertainty and cannot establish human validation of every final answer. Do not replace real annotations with model labels if annotators are unavailable.

Official dataset sources: [BEIR repository and format](https://github.com/beir-cellar/beir), [RAGTruth schema](https://github.com/ParticleMedia/RAGTruth), [RAGTruth repository license](https://github.com/ParticleMedia/RAGTruth/blob/main/LICENSE). Repository software licenses do not establish rights for every underlying source passage. Exact redistribution terms and immutable revisions remain to be archived before experiments.

## Metric and storage contract

Claim metrics: draft/final bad-claim rate includes UNSUPPORTED + CONTRADICTED; supported retention/loss; removal precision/recall/F1; fixed-draft-denominator residual rate; extraction/evaluation coverage; uncertain/invalid/missing counts. Answer rubrics cover correctness, relevance, completeness, faithfulness, coherence/usefulness with actual references/annotations. Citation metrics count claim-citation pairs, invalid references, sufficiently supported cited claims and joint support separately; old overlap proxy retained with a historical label. Retrieval reports precision/recall/hit at 3/5/10, MRR and nDCG with explicit judged relevance and saved depths.

Store new runs under `results/{smoke,pilot,final}/{fiqa,ragtruth}/{run_id}/`, plus ablations/human annotations as appropriate. Include schema-versioned manifest, source/dataset manifest hashes, Git/environment/config/model/prompt snapshots, original evidence/full contexts, immutable draft, original claims, actions, critic/NLI/independent/human labels, raw responses/errors, timers and historical telemetry. JSONL detail plus controller transactions/checkpoints; optional Parquet derived views and atomic metric/figure exports. Exclusive creation/unique keys prevent silent overwrite and duplicate records. Leave historical files in place; add checksummed historical index instead of relocating them without need. Never fill absent metrics with invented/synthetic values.

## Streamlit dashboard plan (implementation deferred)

No existing Streamlit app or dependency was found. At implementation time use the developing-with-streamlit skill and discover documentation matching the newly validated project installation; no Streamlit installation is needed for Phase 0.

Shared filters: dataset, phase/run, model/retrieval configuration, query/response ID, verdict and failure category. Schema-aware cached loaders read saved files only; historical adapter labels old proxies and missing fields; new results use structured claim/draft identity. Null values show N/A with coverage/tooltips, not zero.

| View | Planned content |
|---|---|
| Research overview | Failure-inclusive record counts, paired rates/retention/removal, correctness/completeness/citations where available, CIs and latency |
| Query explorer | Original/draft/baseline/final side-by-side, retained/removed text, counts, failures, provenance |
| Evidence | FiQA full passages/component scores/ranks/qrels/context inclusion; RAGTruth original sources and annotations |
| Claims | Every original claim, offsets/citations/actions and critic/NLI/independent/human disagreement |
| Citations | Per-pair semantics/invalids/conflicts, sufficient joint evidence and historical proxy |
| Models | Role/digest/quantization, JSON reliability, latency/tokens/sec, measured placement/peak VRAM |
| Ablations | Actual executed conditions and paired preservation/cost outcomes, missing conditions explicitly pending |
| Errors | Technical stage failures, incorrect removals/residual errors, uncertainty, abstention, empty answers and GPU failures |
| GPU monitoring | Historical telemetry by default; explicit optional live refresh with timestamp; workers/tasks/utilization/VRAM/fallback count |
| Human evaluation | Coverage, agreement/adjudication/confusion matrices; no fabricated labels |
| Export | Filtered CSV/JSON/JSONL, tables/metadata, standalone publication figures and LaTeX with metric definitions |

Dashboard checks cover missing/corrupt/incomplete artifacts, filtering and exports, original HTML escaping, label/color accessibility, distinction between historical/live telemetry, and zero inference calls during navigation. Plotly is appropriate for interactive exploration; publication figures are standalone exports with actual evidence and labeled denominators.

## Validation sequence

1. Offline assertion tests: schemas, hashes, offsets, parser states/recovery, paired ledger, correction/no new facts, null/coverage metrics, ranking formulas and fixture span metrics. Keep model diagnostics opt-in to avoid inference during test collection.
2. Fake-backend integration: one retrieval/generation, same immutable draft/evidence across E1-E5; blind evaluator envelope, task crash/resume, per-stage failures and duplicate protection.
3. GPU integration: explicit placement, model/input tensor devices, sparse/chunked ranking parity, OOM backoff/termination, no-GPU and partial-offload rejection, telemetry/timing boundaries. An available CUDA runtime alone does not pass these tests.
4. Real-model qualification on development fixtures: structured output, extraction/evidence errors, context-fit/quality/latency trade-offs and human checks. No expensive downloads or tests on final records before protocol freeze.
5. Exactly 10-record smoke after Phase 1; save actual results and stop. Then approved 50-record pilot, calibration, ablations and configuration freeze; stop. Final 300 only after explicit approval.

## Research documentation and deliverable tracking

Phase 0 delivers EXISTING_PROJECT_AUDIT, PROBLEM_ANALYSIS, IMPLEMENTATION_PLAN, RESEARCH_LOG, HARDWARE_INVENTORY and initial GPU_SETUP. Phase 1 maintains METHODOLOGY, ARCHITECTURE, MODEL_SELECTION, DISTRIBUTED_EXECUTION, DATASET_PROTOCOL, METRICS, EXPERIMENT_PROTOCOL, EXPERIMENT_LOG, HUMAN_ANNOTATION, ERROR_ANALYSIS, STATISTICAL_ANALYSIS, REPRODUCIBILITY, README and CHANGELOG. Use Mermaid architecture diagrams and a research decision log. Every change records date/problem, files, before/after, scientific/technical motivation, alternatives, implementation, actual validation, limitations and remaining work.

SMOKE_TEST_REPORT, PILOT_TEST_REPORT and FINAL_EXPERIMENT_REPORT are written when those phases run, with pending/failed status where appropriate. No completed report is created for an unexecuted phase. PAPER_DRAFT will organize the requested IEEE sections, distinguish hypotheses/related work from actual evidence, and link every empirical claim to run artifacts; abstract/results/conclusions stay provisional until final evidence exists. Verify all external references rather than inventing citations or novelty claims. Literature review remains pending for claim verification/correction, atomic fact extraction, citation entailment, cross-model judging, NLI calibration and information-preservation evaluation. Combining models or GPUs alone is not established as a novel contribution.

## Approval boundary and outstanding blockers

The attached request explicitly says in Phase 0: "STOP and wait for my approval before modifying the core implementation." This plan is the reviewable proposal for that gate. Phase 1 starts only after approval; separate gates remain after smoke/pilot and before final. Material methodology changes, formal margins, system driver/firewall changes and LAN service exposure retain their explicit approval requirements.

Current blockers: incomplete project environment; no real role qualification/full residency evidence; other lab GPU topology/access unverified; no RAGTruth files/version manifest; no human annotations/annotators; no prior research paper; dataset/license provenance not fully frozen; `.git` write permission required for development branch. Hardware fundamentals work locally. None of these is evidence that the proposed research targets will be attained.
