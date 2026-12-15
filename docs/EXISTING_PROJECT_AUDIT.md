# CriticRAG 2.0: Phase 0 audit

Audit date: 2026-12-06 (Asia/Calcutta). Status: audit complete; implementation awaits approval.
Checkout: `main`, commit `d91d4dd` (Initial commit). Initial working tree was clean.
No existing source, configuration, dataset, result, or documentation was changed. No inference experiment was launched.
Branch creation is deferred to Phase 1: `.git` is read-only under the current workspace policy; create `research/criticrag-v2` with the required filesystem permission after approval. No reset, stash, commit, or checkout was performed.

## Inspection scope and evidence

Read all 38 project Python files, all YAML configurations/registry, packaging and ignore rules, README, annotation guidelines, the project guide Markdown, and its six-page PDF. Inspected all seven tracked metric JSONs and all seven local raw JSONLs. Inspected dataset schemas/counts, archive checksum, installed package metadata, Git status/history, and local hardware. Excluded virtual-environment internals, model weights, and embedding caches from source traversal. Local raw outputs are ignored by Git and must be preserved independently.

No `AGENTS.md` was found in the workspace. No previous research paper or standalone problem-analysis report was found. The project guide is implementation documentation, not a research paper. No separate historical logs directory was present. Claims in previous documentation are distinguished below from direct observations.

## Existing structure and completed work

| Location | Existing responsibility | Assessment |
|---|---|---|
| `configs/` | Base, dataset, models, retrieval, three condition YAMLs | Useful starting point; runner consumes models/retrieval only |
| `ingestion/` | FiQA download/checksum, qrel adapter, character chunker | Preserve IDs/checksum and archive traversal protection |
| `retrieval/` | BM25, dense cache/search, RRF, optional cross-encoder | Real implementation, not a placeholder; GPU policy absent |
| `generation/` | Ollama/OpenAI-compatible adapters, sentence extraction | Reuse transport and historical extractor |
| `critic/` | Prompt, strict verdict parsing, citation-ID checks, filtering | Parser rejects malformed outputs; correction lacks abstention |
| `pipeline/` | Callable baseline/critic, in-memory retrieval cache | Separate from CLI orchestration; cache not wired to CLI |
| `evaluation/` | Recall/hit, claim counts, citation proxy, McNemar helper | Reuse with expanded contracts and tests |
| `experiments/` | Retrieval-only runner, RAG runner, aggregation, stubs | `run_rag.py` is the actual generation/critic entry point |
| `data/` | Local FiQA archive/corpus/queries/qrels; annotation instructions | No RAGTruth or human annotation records found |
| `results/` | Seven tracked summaries, seven ignored raw JSONLs | Historical artifacts; preserve in place |
| `docs/` | Project guide, PDF and PDF builder | Useful history; some descriptions are stale |
| Root tests | Three extraction assertions, prompt inspection, live-model diagnostic | No comprehensive automated suite |
| `.venv/`, `.cache/`, `criticrag.egg-info/` | Environment/cache/generated metadata | Excluded from application-source audit |

## Current architecture

`run_rag.main`: full FiQA corpus -> BM25 + dense -> RRF -> optional rerank -> top-k evidence -> fresh generation -> sentence claims -> optional per-claim critic/filter -> re-extract final claims -> evaluator -> exclusive-create JSONL -> aggregate summary.

The baseline and critic are separate invocations. The retrieval cache is not used. The runner records draft text but no immutable draft object/hash. Final extraction renumbers claims and loses the original denominator. The CLI uses single-claim structured review; `pipeline/critic_rag.py` instead does a batch review without requesting JSON mode and returns an unmarked draft when no claims are extracted. These paths need one shared orchestration contract.

## Models and execution paths

Configured in `configs/models.yaml`: Ollama at `http://localhost:11434`; generator `llama3.2:latest`; critic and evaluator both `llama3:latest`. Environment variables may override these values. There is no extraction model, NLI model, secondary evaluator, prompt version registry, or revision pin. Different Llama versions do not constitute different families.

Local Ollama 0.40.19 lists `llama3.2:latest` (short ID `a80c4f17acd5`, 2.0 GB), `llama3:latest` (`365c0bd3c000`, 4.7 GB), and `nomic-embed-text:latest` (`0a109f422b47`, 274 MB). The embedding model is not used by the configured dense path. `ollama ps` had no loaded model. Listed disk size does not establish VRAM footprint or full GPU residency. Full digests/quantization remain to be collected before experiments.

| Operation | Verified implementation path | Runtime conclusion |
|---|---|---|
| BM25 numerical scoring | Python loops/Counters/math in `BM25.search` | CPU |
| RRF | Python dictionaries/sort in `fuse` | CPU |
| Dense similarity/ranking | NumPy encode result or `.npy` mmap, matrix product, Python sort | CPU similarity/ranking |
| Embedding/reranker inference | SentenceTransformer/CrossEncoder without explicit device | Library auto-placement; actual model inference not inspected |
| Generation/critic/evaluation | HTTP to Ollama or configurable remote endpoint | No placement verification; historical CPU/GPU placement unknown |
| Extraction/correction/metrics/statistics | Regex/Python bookkeeping | CPU |
| I/O, parsing, tokenization, scheduling | Host-side infrastructure | CPU appropriate; document in future operation inventory |

Global Python has working CUDA (see hardware report). This does not prove the application or historical model runs used GPU.

## Historical results: saved and locally recomputed

| Artifact | Records / failures | Evaluable / supported / unsupported / contradicted | Unsupported rate | Citation proxy |
|---|---|---|---:|---:|
| `baseline_6_metrics.json` | 6 / 1 | 73 / 52 / 21 / 0 | 28.77% | 18/28 = 64.29% |
| `critic_6_metrics.json` | 6 / 0 | 39 / 35 / 4 / 0 | 10.26% | 17/24 = 70.83% |
| `baseline_pilot_v2_metrics.json` | 5 / 0 | 54 / 54 / 0 / 0 | 0% | 35/38 = 92.11% |
| `critic_pilot_v2_metrics.json` | 5 / 0 | 50 / 50 / 0 / 0 | 0% | 47/47 = 100% |
| `baseline_1_metrics.json` | 5 / 0 | 71 / 71 / 0 / 0 | 0% | 17/23 = 73.91% |
| `critic_1_metrics.json` | 5 / 0 | 58 / 58 / 0 / 0 | 0% | 12/22 = 54.55% |

The names containing `_1` describe five records, not one. The six-record pair has Recall@5 0.25 and hit@5 0.3333. Recall@10 is null because only five IDs were saved. The five-record v2 pair has Recall@5 and @10 0.30 and hit rate 0.40. `fiqa_hybrid_pilot.json` explicitly records hybrid+reranker retrieval, five records, k=10, recall 0.30 and hit 0.40; it is a retrieval-only artifact.

Raw filenames differ from `input` paths in four older summaries. Reaggregation of local `baseline_fiqa_test_6.jsonl`, `critic_fiqa_test_6.jsonl`, `baseline_pilot_v2.jsonl`, and `critic_pilot_v2.jsonl` exactly matched their corresponding saved claims, retrieval and citation summaries. Matching statistics do not prove identity of a renamed file; no original file hashes are available. The hybrid report has inline `per_example` records, rather than an `input` path.

The six-record pair shares six query IDs and identical retrieved ID lists; all five successful shared drafts are textually identical. The sixth baseline generation failed with HTTP 500 and has no draft. The v2 pair shares all five drafts and retrieved ID lists exactly. Thus observed successful drafts match, but the code does not enforce reuse or immutability. The older five-record pair has 71 versus 58 final claims; it was not used to establish a paired effect.

An additional local baseline file, `baseline_fiqa_test_20261027T101840Z.jsonl`, has 11 records, one evaluator timeout, 126 evaluable claims, 92 supported and 34 unsupported (26.98%); no corresponding tracked metric report was found. Across the seven raw files, no completed answer was empty. Empty correction is nevertheless reproducible with an all-unsupported fixture.

These are automated historical estimates, with unequal claim populations and no human validation. They do not establish causal mitigation, correctness, completeness, or generalization. The five-record files are historical pilots, not the newly requested 5-FiQA + 5-RAGTruth smoke phase.

## Documentation claims versus verification

The guide correctly reports sentence extraction, absent real ablation/model runners, and missing human labels. It also calls older results BM25-only: historical provenance is insufficient to establish that for every artifact, and the explicit hybrid report contradicts a blanket statement. The guide mentions an empty baseline file; none of the seven currently available raw files is empty. README says no outputs/findings are included despite tracked metric summaries. README's evaluator-fallback description differs from actual critic-model fallback. The registry's old E4/E5/E6 meanings conflict with the new requested E0-E6 definitions. Preserve these as history and add a versioned v2 registry after approval.

## Validation actually performed

- Git working tree/history inspection; initially clean with one commit.
- AST parsing of all 38 project Python files: passed. This is syntax validation only.
- `.venv` execution of `test_claim_extractor.py`: all three existing assertions passed.
- All-unsupported correction fixture returned `''`; compound sentence fixture stayed one claim; SUPPORTED with empty evidence IDs was accepted by parser. Decimal fixture `5.5 percent` remained intact; no decimal-splitting bug was demonstrated.
- Four raw/summary reaggregation comparisons: exact matches on claims/retrieval/citation fields.
- FiQA counts: 57,638 corpus records; 6,648 queries; adapter yields train/dev/test 5,500/500/648. Archive MD5 `17918ed23cd04fb15047f73e6c3bd9d9` matches code and official BEIR listing.
- Global Python CUDA tensor calculation returned 14.0 on `cuda:0`, synchronized, peak allocated tensor memory 1,536 bytes. This is a hardware probe, not an experiment or model benchmark.
- No live-model test, end-to-end experiment, pytest suite, model download, dependency installation, or distributed validation was performed.

See [PROBLEM_ANALYSIS.md](PROBLEM_ANALYSIS.md) for the issue register, [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) for proposed changes, and [HARDWARE_INVENTORY.md](HARDWARE_INVENTORY.md) for measured hardware and blockers.
