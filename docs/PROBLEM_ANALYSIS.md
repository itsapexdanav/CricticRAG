# Phase 0 problem register

Date: 2026-12-06. This is the preserved Phase 0 problem register. Current implementation and validation status is maintained in [ISSUE_RESOLUTION_MATRIX.md](ISSUE_RESOLUTION_MATRIX.md); proposed solutions and observations below describe the audit state. P0 blocks valid primary experiments; P1 blocks a required capability; P2 is cleanup/efficiency.

## P0-01: comparison is not paired by construction

- File/function: `experiments/run_rag.py:190`, `main`; `pipeline/baseline.py:5`, `run_baseline`; `pipeline/critic_rag.py:8`, `run_critic_rag`.
- Behavior/root cause: each condition generates anew; no draft hash, shared saved evidence, or immutable branching object. Retrieval cache is not used.
- Technical impact: repeated inference and potential configuration/draft drift.
- Research impact: differences can be caused by different drafts. Observed successful six-record/v2 drafts match; this does not establish a protocol guarantee.
- Solution: retrieve/generate/extract once, persist a hashed draft and evidence snapshot, branch E1-E5 from that object.
- Validation: counting fake backend establishes one generation/retrieval per record; content hashes and claim IDs equal across branches; altered snapshots fail validation.

## P0-02: original claim population is lost

- File/function: `experiments/run_rag.py:212-295`, `main`; `evaluation/aggregate.py:5`, `aggregate_records`.
- Behavior/root cause: correction metadata is discarded, final claims are re-extracted and renumbered, and only final claim labels are aggregated. Action verdicts survive only indirectly in raw model text.
- Technical impact: removed claims lack structured decisions and stable links.
- Research impact: supported-information loss and fixed-denominator residual error cannot be measured; smaller answers may appear better.
- Solution: permanent draft claim IDs, original/retained/removed ledger, independent draft labels and separately evaluated new/final claims.
- Validation: independently labeled toy ledger verifies supported retention/loss, removal precision/recall/F1 and both denominators by hand; serialize and reload without changing IDs.

## P0-03: destructive filtering and extraction failure

- File/function: `critic/correction.py:3`, `filter_claims`; `pipeline/critic_rag.py:12`, `run_critic_rag`; `experiments/run_rag.py:219`, `main`.
- Behavior/root cause: keep only SUPPORTED; joining an empty list returns empty text. Callable pipeline returns the original unmarked answer on no claims; CLI may complete with no evaluable claims.
- Technical impact: empty or unverified answers, lost readability and no explicit abstention state.
- Research impact: abstention/extraction failure can masquerade as mitigation; partial sentence support can destroy useful facts.
- Solution: evidence-aware decisions, explicit abstention/technical-failure statuses, original preservation, bounded uncertainty handling, meaning-preserving rendering and no unverified fallback/regeneration.
- Validation: all-removed fixture reproduced empty string during audit; future fixtures cover supported preservation, all uncertain/invalid, no factual content versus extraction failure, mixed claims, and no introduced facts.

## P0-04: uncertainty conflated with insufficient evidence

- File/function: `critic/verifier.py:6`, `VERDICTS`; `critic_prompt`, `parse_verdicts`, `review_claims`; `evaluation/claim_metrics.py:3`.
- Behavior/root cause: only three verdicts; prompt directs uncertainty to UNSUPPORTED. Parser correctly raises on invalid JSON/IDs; it does not silently relabel parse errors. No bounded recovery/retry policy. SUPPORTED with no evidence IDs is accepted.
- Technical impact: no structured UNCERTAIN/INVALID or evidence-span validation; one malformed claim can fail the query.
- Research impact: model uncertainty can trigger unjustified factual removals and obscure technical failures.
- Solution: five-state schema, separate failure taxonomy, evidence sufficiency, supporting/conflicting quotations checked against exact context, bounded repair and audit trail.
- Validation: malformed, missing, duplicate, invented IDs; wrong types; unknown evidence; conflict versus absent fact; uncertainty exhaustion. Invalid outputs must never count as unsupported truth labels.

## P0-05: evaluator shares critic model and prompt

- File/function: `configs/models.yaml`; `experiments/run_rag.py`, role construction and evaluator `review_claims`; `critic/verifier.py`, `critic_prompt`.
- Behavior/root cause: critic and evaluator both `llama3:latest`, generator also Llama family; shared evaluator prompt/code. Separate pass excludes explicit critic verdict fields but assesses a filtered final answer.
- Technical impact: correlated role errors; no secondary evaluation or blinded evaluation envelope.
- Research impact: an automated evaluator can confirm the critic's bias. Different families alone will not guarantee independent errors.
- Solution: role-specific families/prompts, blinded independent draft-claim evaluation and human validation. Evaluator/secondary evaluator never influence primary correction.
- Validation: spy client asserts no condition/retention/verdict/confidence/rationale leakage; family/digest validation; two-annotator adjudicated sample with agreement/confusion matrices.

## P0-06: sentence candidates are not atomic claims

- File/function: `generation/claim_extractor.py:24`, `extract_claims`; `ingestion/chunker.py`, `chunk_document`.
- Behavior/root cause: regex sentence splitting and text cleanup; compound fixture remains one claim. No original answer ID, exact source text, character span, claim type or extraction provenance. Chunker offsets refer to whitespace-normalized text, not original document text.
- Technical impact: no reliable mapping to original RAGTruth spans; headings/greetings and citation mapping are heuristic.
- Research impact: partially unsupported sentences cause excessive removal; hallucination detection alignment is unreliable.
- Solution: schema-validated semantic decomposition with original-response offsets and immutable source identity; preserve heuristic as historical condition. Keep normalized-document offsets explicitly distinguished.
- Validation: manually annotated extraction fixtures including conjunctions, negation, numbers/units/dates, qualifiers, headings, inline citations, repeated substrings, duplicates and invented claims. Exact substring checks plus human semantic review; substring checks alone cannot prove faithful paraphrase.

## P0-07: citation score is an overlap proxy

- File/function: `evaluation/citation_metrics.py:31`, `citation_metrics`, and `:80`, `citation_faithfulness_from_records`; `critic/evidence_checker.py:3`, `validate_citations`.
- Behavior/root cause: metric counts SUPPORTED claims with any overlap of cited/support IDs; ID validity helper is not integrated into runner. No cited-only semantic entailment or per-pair accounting.
- Technical impact: irrelevant/invalid extra citations can coexist with a passing claim.
- Research impact: proxy can overstate citation precision/completeness and is not independent citation ground truth.
- Solution: evaluate exact cited passages individually and jointly, record support/conflict spans; GPU NLI assist with human calibration; retain historical proxy under explicit name.
- Validation: valid-but-irrelevant IDs, invalid IDs, one good plus one bad citation, contradiction, joint evidence, no citations; numerator/denominator tests.

## P0-08: GPU policy absent

- File/function: `retrieval/bm25.py`, `BM25.search`; `retrieval/rrf.py`, `fuse`; `retrieval/dense_search.py`, `DenseSearch`; `retrieval/reranker.py`, `CrossEncoderReranker`; `generation/generator.py`, adapters.
- Behavior/root cause: CPU BM25/RRF and NumPy search; auto device placement for transformer models; no Ollama placement inspection or strict mode.
- Technical impact: potential CPU inference/offload and uncontrolled memory/batch/context behavior.
- Research impact: strict-GPU requirement and computational-performance comparisons cannot be substantiated.
- Solution: explicit CUDA devices, sparse/chunked BM25, CUDA dense/RRF/top-k, reranker placement, fail-closed backend checks and telemetry. CPU tokenization/index preparation/I/O remain justified infrastructure.
- Validation: no-CUDA/CPU model/offload negative tests; tensor/model device inspection, Ollama residency plus backend diagnostics/NVIDIA samples, OOM/retry limits, CPU fallback counter. Hardware CUDA probe passed globally; application model placement untested.

## P0-09: failures lose evidence and stage progress

- File/function: `experiments/run_rag.py:177`, `main` retrieval call; `:311`, exception handler; `evaluation/aggregate.py`, `aggregate_records`.
- Behavior/root cause: retrieval is outside per-record try; downstream error rows discard already generated drafts/partial claims. Aggregation exposes failures and unevaluated counts but no per-stage coverage, abstention or fixed-population coverage.
- Technical impact: retrieval failure can abort the run; partial work cannot resume.
- Research impact: missing claims and selective completed-case rates bias interpretation.
- Solution: stage checkpoints, persist raw outputs before parsing, failure-inclusive planned-record denominator, missing/invalid coverage and abstention separately.
- Validation: fault injection at each stage, partial final line, interrupted writes, resumed run, duplicate task attempts; never silently drop a record.

## P0-10: provenance/sampling/statistical protocol incomplete

- File/function: `experiments/run_rag.py`, `main`; `configs/base.yaml`; `evaluation/statistical_tests.py`, `paired_binary`; result manifests absent.
- Behavior/root cause: first-N test selection; seed in base YAML not consumed by runner. No disjoint manifests, revisions, frozen prompt versions, independent labels, confidence intervals or grouped analysis. McNemar helper is not integrated.
- Technical impact: uncontrolled experiment identity and configuration drift.
- Research impact: historical test exposure, tuning leakage, pseudoreplication of claims/responses and unjustified significance.
- Solution: immutable seeded phase manifests, exclude historically inspected FiQA IDs from final candidates; source-grouped RAGTruth assignment; query/source bootstrap and preregistered paired endpoint. Keep failed-pair coverage explicit. Approve formal margins before final.
- Validation: stable manifest hashes, disjoint record/group IDs, no final access in tuning, hand-checked paired counts, deterministic confidence intervals on analytical fixtures.

## P1-11: dataset integration/validation incomplete

- File/function: `ingestion/fiqa.py`, `load_records`; `configs/dataset.yaml`; no RAGTruth adapter.
- Behavior/root cause: FiQA silently skips unmatched qrel IDs; configured paths omit the extra `fiqa/` folder used by actual runner defaults; no dataset version/split manifest. Full corpus is correctly loaded by current runner.
- Technical impact: silent data loss on changed data; configuration/CLI disagreement.
- Research impact: relevance judgments cannot supply claim labels, answer correctness, or RAGTruth detection references.
- Solution: validated common interface plus separate FiQA/RAGTruth adapters, qrel diagnostics, source/response joins and annotation offset checks. Preserve original RAGTruth response/context and quality metadata.
- Validation: count/hash assertions, duplicate IDs, missing joins, Unicode offset fixtures, official split/group checks. Local FiQA archive matches expected MD5; licensing/version pinning remains necessary.

## P1-12: retrieval traces and performance incomplete

- File/function: `retrieval/hybrid.py`, `hybrid_search`; `retrieval/dense_search.py`, `DenseSearch`; `experiments/run_rag.py`, retrieval output.
- Behavior/root cause: one k controls supplied/saved evidence; no separate evaluation depth; component scores and full passages absent from output; corpus ID map rebuilt per query; CPU full sorting for dense search.
- Technical impact: extra host overhead, insufficient ranking/evidence trace, context may overflow without budgeting.
- Research impact: Recall@10 unavailable on k=5 runs; cannot reconstruct exact support/context from results alone.
- Solution: separate candidate/rerank/context/evaluation depths, save >=10 evaluation ranks plus full supplied context and truncation maps; prebuild ID map and chunk GPU search. Preserve RRF `sum(1/(60+rank))` and tie semantics by default.
- Validation: fixture ranking parity/tie tests, top-k depths, context token-budget checks, cache hash includes model revision and preprocessing.

## P1-13: metric suite incomplete

- File/function: `evaluation/retrieval_metrics.py`, `aggregate.py`, `claim_metrics.py`, `statistical_tests.py`; `experiments/run_baseline.py`, `main`.
- Behavior/root cause: only recall/hit and final claim/citation summaries; retrieval-only runner uses `value or 0` in averages, unlike aggregate null handling. No precision/MRR/nDCG, removal/detection/span/answer/performance suite or CIs.
- Technical impact: undefined values can be zero-filled in retrieval-only runner; null issue is conditional on absent positives, not observed in current FiQA counts.
- Research impact: preservation, correctness, detection and computational claims cannot be tested.
- Solution: typed metrics with raw numerators/denominators, eligibility, micro/macro summaries and independent reference labels; undefined remains null. Specify span matching and answer rubrics in advance.
- Validation: manually calculated cases for zero denominators, failures, ties, joint citations, Unicode spans, grouped paired samples; no test copies implementation logic as its oracle.

## P1-14: result persistence lacks run identity/resume

- File/function: `experiments/run_rag.py`, output creation; `experiments/calculate_metrics.py`, `main`; `experiments/run_baseline.py`, `main`; `.gitignore`.
- Behavior/root cause: raw exclusive-create and per-record flush are valuable, but no stage transactions/checkpoints/schema/run manifest. Metric writers overwrite output paths. Ignored raw data has no backup manifest.
- Technical impact: flush alone is not a crash-proof transaction; derived summaries can overwrite history.
- Research impact: weak provenance and missing/duplicate results may invalidate comparisons.
- Solution: versioned unique runs, immutable snapshots/checksums, SQLite task state and atomic artifact writes, append-only validated detail with recovery, explicit archival inventory without moving originals.
- Validation: interrupted write and restart fixtures, duplicate task attempts, checksum validation and refusal to overwrite run artifacts.

## P1-15: ablation/model scripts and registry are placeholders

- File/function: `experiments/ablations.py`, `model_comparison.py`, `run_critic.py`, each `main`; `experiments/experiment_registry.yaml`; `configs/experiments/`.
- Behavior/root cause: printing/checking configuration only; registry labels E5 READY for retrieval-depth selection, conflicting with v2 E5 NLI condition. Condition YAMLs are not dispatched by actual runner.
- Technical impact: declared conditions do not ensure executed behavior.
- Research impact: readiness/completion labels may overstate evidence.
- Solution: versioned E0-E6 definitions with real execution, paired storage and aggregation, parameterized retrieval/model ablations; regeneration remains separate and independently verifies new claims.
- Validation: fixture condition matrix asserts intended calls, shared drafts/evidence and separate E6 expansion; compare manifests to executed actions.

## P1-16: environment and model reproducibility

- File/function: `pyproject.toml`; `.venv/pyvenv.cfg`; `generation/generator.py`; `retrieval/dense_search.py`; `retrieval/reranker.py`; `configs/models.yaml`.
- Behavior/root cause: lower-bound dependencies, floating model tags/revisions, broad cached-model load exceptions trigger download path, no explicit download consent/config. Seed/token/context controls and runtime digests absent.
- Technical impact: current `.venv` has only criticrag/pip/setuptools; required PyYAML/torch absent. Global Python has CUDA dependencies but is not a locked project environment.
- Research impact: results cannot be reliably reproduced across installations.
- Solution: preserve `.venv`, create separate validated v2 environment and resolved Windows CUDA lock; explicit offline/download modes, digest/revision/prompt/config snapshots; bounded context/output/seed controls.
- Validation: clean install dependency check, offline cache-miss errors, exact package/model manifests, JSON reliability and full-residency model qualification. No package has been established as deprecated; absence of pins is verified, deprecation is not inferred.

## P1-17: missing distributed, dashboard, human workflow

- Files/classes: no `gpu/`, `distributed/`, `dashboard/`, worker scripts, annotation importer/exporter or adjudication modules; `data/evaluation/annotation_guidelines.md` is instructions only.
- Behavior/root cause: capabilities not implemented.
- Technical impact: no resource scheduling, health/failover, research UI, or annotation validation.
- Research impact: cannot demonstrate GPU throughput, disagreements or human validity.
- Solution: one-GPU sequential validation first, opt-in workers/controller with persistent tasks; saved-result-only Streamlit views; blinded annotation export/import/adjudication.
- Validation: worker lifecycle/lease/idempotency tests, dashboard missing-data/export checks, no inference from page rendering, agreement calculations and duplicate-annotator checks.

## P1-18: tests can perform unrequested inference

- File/function: root `test_verifier_model.py` top-level loop, `test_verifier_prompt.py` top-level printing, `test_claim_extractor.py` top-level assertions.
- Behavior/root cause: live model calls at import, printed PASS/CHECK without assert for verdicts; no separation of integration/GPU tests from unit discovery.
- Technical impact: pytest collection could load a model; absent/misbehaving model may hang/fail or print CHECK while exiting normally.
- Research impact: printed diagnostics are not evidence of a passing reliability suite.
- Solution: real assertion-based offline tests, explicit opt-in GPU/integration markers and main guards; mocked transport/schema fixtures.
- Validation: default suite has zero network/model calls; opt-in suite asserts device/verdicts with recorded runtime manifest. Audit ran only the three extraction assertions and source fixtures.

## P2-19: duplicate orchestration and stale documentation

- Files/functions: `pipeline/critic_rag.py` versus `experiments/run_rag.py`; `evaluation/citation_metrics.py` commented duplicate; README, project guide, PDF builder.
- Behavior/root cause: callable and CLI flows diverge; older code retained as comments; docs conflate actual/historical retrieval, role defaults and registry meanings. PDF builder requires undeclared PyMuPDF and an absolute Windows font path; README has trailing encoding artifacts; ignore rules repeat entries.
- Technical impact: maintenance drift, inconsistent failure/JSON behavior and nonportable PDF build.
- Research impact: readers may misattribute historical results or execute obsolete commands.
- Solution: one shared pipeline; explicitly version historical condition and documentation, dependency grouping, portable font discovery, cleanup only after preserving history.
- Validation: CLI/callable fixture parity, documentation command checks, optional PDF build, diff confirms historical artifacts untouched.
