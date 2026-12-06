# Phase 1 smoke-test report

Date: 2026-12-06. Actual execution on the verified local RTX 3050 Laptop, 6 GiB. Only the same five FiQA and five RAGTruth IDs were used across three engineering attempts. No pilot/final records were inferred. The latest attempt reused r1 drafts/evidence without regenerating answers. Qualification fixtures are separate engineering inputs, not benchmark records.

The latest run passed the saved engineering invariants, but research effectiveness is not established. Eight records completed and two completed with verification failures (one invalid independent claim label in each dataset). There were no record-level failures, no empty branch answers, and all ten paired branches were saved. Supported retention is poor; a lower residual error rate cannot be presented as successful mitigation.

Authoritative run: `results/smoke/paired/smoke-20261206-v2r2`. `result.json` contains original responses/evidence, claims/offsets, judgments, decisions, answers, dataset annotations, metrics and errors. `state.sqlite` contains immutable stage state and checksums; `events.json` preserves raw requests/responses/retries. `manifest.json` and `source.zip` preserve configuration/model/environment/source identity. `gpu_telemetry.json`, `analysis.json`, `acceptance.json`, `resume_validation.json` and `dashboard_validation.json` provide validation evidence.

## Accounting and fixed populations

| Dataset | Planned | Completed | Partial / invalid verification | Failed | Original extracted claims | Valid independent labels |
|---|---|---|---|---|---|---|
| fiqa | 5 | 4 | 1 | 0 | 42 | 41/42 (97.62%) |
| ragtruth | 5 | 4 | 1 | 0 | 42 | 41/42 (97.62%) |

| Record | Status | Original claims | E5 retained | E5 abstained |
|---|---|---|---|---|
| fiqa_dev_5508 | completed | 10 | 1 | False |
| fiqa_dev_4670 | completed_with_verification_failures | 8 | 3 | False |
| fiqa_dev_10061 | completed | 9 | 0 | True |
| fiqa_dev_505 | completed | 6 | 0 | True |
| fiqa_dev_7838 | completed | 9 | 1 | False |
| ragtruth_8655 | completed_with_verification_failures | 8 | 0 | True |
| ragtruth_14078 | completed | 8 | 0 | True |
| ragtruth_2968 | completed | 6 | 0 | True |
| ragtruth_11702 | completed | 13 | 3 | False |
| ragtruth_15043 | completed | 7 | 6 | False |

Every E1/E5 pair has identical draft text hash, initial evidence hash and original claim ID list. Every ledger retains every original claim ID. Source offsets were checked against the unchanged original response. FiQA rankings retain at least ten full documents; five are supplied. RAGTruth uses the original response/context and has no retrieval metrics. Source-anchor sentence boundaries make its predicted hallucination spans coarse.

## Baseline and selective correction

These rates use independent automated evidence labels, not human ground truth. UNSUPPORTED and CONTRADICTED count as bad claims; INVALID/UNCERTAIN do not become truth labels. Withheld claims count as information loss. Fixed residual uses the original evaluable claim denominator; final-answer rate uses retained evaluable claims. Undefined or incompletely judged removal scores remain N/A.

| Dataset | Condition | Residual / original evaluable | Bad / retained evaluable | Supported retention | Bad removal recall | Removal precision | Removal F1 |
|---|---|---|---|---|---|---|---|
| fiqa | E1 | 2/41 (4.88%) | 2/41 (4.88%) | 39/39 (100.00%) | 0/2 (0.00%) | N/A | 0/2 (0.00%) |
| fiqa | E5 | 0/41 (0.00%) | 0/4 (0.00%) | 4/39 (10.26%) | 2/2 (100.00%) | 2/37 (5.41%) | 4/39 (10.26%) |
| ragtruth | E1 | 10/41 (24.39%) | 10/41 (24.39%) | 31/31 (100.00%) | 0/10 (0.00%) | N/A | 0/10 (0.00%) |
| ragtruth | E5 | 0/41 (0.00%) | 0/9 (0.00%) | 9/31 (29.03%) | 10/10 (100.00%) | N/A | N/A |

| Dataset | Condition | Total retained / original | Abstention | Branch coverage | Empty answers |
|---|---|---|---|---|---|
| fiqa | E1 | 42/42 | 0/5 (0.00%) | 5/5 (100.00%) | 0 |
| fiqa | E5 | 5/42 | 2/5 (40.00%) | 5/5 (100.00%) | 0 |
| ragtruth | E1 | 42/42 | 0/5 (0.00%) | 5/5 (100.00%) | 0 |
| ragtruth | E5 | 9/42 | 3/5 (60.00%) | 5/5 (100.00%) | 0 |

The E5 retention policy requires primary critic/NLI support agreement. The observed loss is a substantive blocker: FiQA retains only 4 of 39 independently supported claims and RAGTruth 9 of 31. No threshold was relaxed to improve these figures. Missing extraction can also hide information outside the extracted population; human extraction review remains essential.

## Detection against original RAGTruth human spans

The following is primary-critic detection on original responses (UNSUPPORTED/CONTRADICTED source spans), distinct from the E5 removal policy and independent evaluator. Reference annotations are the existing RAGTruth human labels.

| Level | Precision | Recall | F1 |
|---|---|---|---|
| Response | 2/2 (100.00%) | 2/3 (66.67%) | 4/5 (80.00%) |
| Character union | 37/402 (9.20%) | 37/117 (31.62%) | 74/519 (14.26%) |
| Exact span | 0/3 (0.00%) | 0/6 (0.00%) | N/A |

Response confusion: {"tp": 2, "fp": 0, "fn": 1, "tn": 2}. Detection coverage is 5/5. Sentence anchors predict broad ranges and miss some short hallucination intervals; this explains why response detection and character overlap differ. No detection statistic is invented for FiQA without human truth. Claim-level automated disagreements are in `analysis.json`.

## Retrieval, citations and answer rubrics

| FiQA k | Mean precision | Mean recall | Hit rate | Mean nDCG |
|---|---|---|---|---|
| 3 | 0.1333 | 0.4000 | 0.4000 | 0.3262 |
| 5 | 0.1200 | 0.4667 | 0.6000 | 0.3625 |
| 10 | 0.0800 | 0.5333 | 0.6000 | 0.3907 |

FiQA mean MRR over saved top-ten rankings: 0.3400. Qrels score retrieval only, not answer factual correctness.

| Dataset | Condition | Citation pairs | Invalid IDs | Cited-pair NLI support precision | Joint cited support / retained claims |
|---|---|---|---|---|---|
| fiqa | E1 | 5 | 0 | 3/5 (60.00%) | 3/42 (7.14%) |
| fiqa | E5 | 1 | 0 | 1/1 (100.00%) | 1/5 (20.00%) |
| ragtruth | E1 | 0 | 0 | N/A | 0/42 (0.00%) |
| ragtruth | E5 | 0 | 0 | N/A | 0/9 (0.00%) |

These are cited-only NLI estimates at threshold 0.8, not calibrated human citation accuracy. Literal source-sentence citation inheritance can overassign a citation to atomic propositions; absence of original RAGTruth citation IDs remains an actual coverage limitation. Inspect full pair/joint evidence and verdicts in query JSON.

| Dataset | Condition | Scored answers | Mean evidence support / 4 | Mean completeness / 4 | General factual correctness |
|---|---|---|---|---|---|
| fiqa | E1 | 5 | 4.00 | 3.40 | N/A |
| fiqa | E5 | 5 | 3.60 | 2.00 | N/A |
| ragtruth | E1 | 5 | 4.00 | 3.40 | N/A |
| ragtruth | E5 | 5 | 3.00 | 1.40 | N/A |

The rubric evaluator receives randomly/opaquely named answers without correction decisions. It does not choose correction actions. General factual correctness is N/A because no adjudicated factual references are supplied. For RAGTruth QA, the question is preserved; for Summary/Data2txt, the current short task label is used by the rubric while the original full prompt remains in dataset_record. Those rubric completeness values have limited task fidelity and need review.

## GPU execution and latency

The project CUDA tensor probe returned 14.0 on cuda:0. All 203 LLM calls observed in r2 passed before/after full-residency checks (`size_vram >= size`); strict transport requests num_gpu=999 and explicit main_gpu. Source r1 stores the five actual FiQA generation responses and GPU retrieval/reranking evidence; r2 copied these unchanged. No fresh FiQA generation occurred in r2. Encoder/NLI placement is asserted in code and its actual GPU qualification reports. CPU tokenization, source preparation, IO/networking, storage, rendering and small scalar/count/bootstrap bookkeeping are permitted infrastructure.

| Dataset | r2 LLM calls | Mean latency s | Median s | p95 s | Mean decoded tokens/s | Largest sampled call VRAM GiB |
|---|---|---|---|---|---|---|
| fiqa | 102 | 3.702 | 2.980 | 8.472 | 51.73 | 5.683 |
| ragtruth | 101 | 3.196 | 2.241 | 8.868 | 52.60 | 5.683 |

Per-call rates are observed extraction/critic/evaluation calls including retries, not end-to-end throughput. R2 excludes reused retrieval/generation. NVML samples are device-wide and can miss brief peaks. NLI stage includes correction assistance, citation evaluation and source-alignment checks, so it is not a pure deployment-overhead benchmark. Stage load/unload timing, GPU utilization samples and raw events remain available.

The source r1 generated five FiQA drafts in 26.331 summed call seconds (mean 5.266 s; mean decoded 71.04 tokens/s). All five passed full residency; their largest sampled call peak was 2.798 GiB.

| R1 reused stage | Wall seconds including stage lifecycle | Sampled peak GiB |
|---|---|---|
| retrieval | 11.826 | 0.940 |
| reranking | 8.447 | 1.746 |
| draft | 31.625 | 2.798 |

| R2 stage warmup | Seconds |
|---|---|
| atomic | 3.372 |
| critic_E5 | 6.150 |
| independent | 4.187 |
| answer_evaluation | 4.427 |

| Stage | Wall seconds (if recorded) | Sampled VRAM peak GiB | Peak utilization % |
|---|---|---|---|
| atomic | 114.760 | 5.19 | 100 |
| critic_E5 | 307.095 | 5.683 | 100 |
| nli_and_citations | 20.307 | 1.543 | 100 |
| independent | 249.487 | 3.044 | 100 |
| answer_evaluation | 60.080 | 2.971 | 100 |

## Failures, retries and engineering attempts

| Run | FiQA completed / partial / failed | RAGTruth completed / partial / failed |
|---|---|---|
| smoke-20261206-v2 | 0 / 0 / 5 | 0 / 0 / 5 |
| smoke-20261206-v2r1 | 2 / 0 / 3 | 2 / 2 / 1 |
| smoke-20261206-v2r2 | 4 / 1 / 0 | 4 / 1 / 0 |

The first attempt had output/context-budget/extraction schema and answer-rubric failures. R1 preserved all drafts but failed some citation mappings, byte-based budget checks and one source-alignment check. R2 uses the same draft/evidence identities, model propositions over deterministic source anchors, programmatic literal citations, and actual pinned-GGUF token budgets. These engineering revisions are not separate sample draws or a research model leaderboard. Every earlier failure remains saved; the r1 alignment conflict was not suppressed. The revised extracted population had no source-alignment contradiction in r2.

- `fiqa_dev_4670`, `C-7a22890d941be2caf52db3cd`, independent: Technical verification failure: INVALID_STRUCTURED_OUTPUT after 2 attempts: ['ValueError: OUTPUT_TRUNCATED: output token budget exhausted; raw response preserved', 'ValueError: OUTPUT_TRUNCATED: output token budget exhausted; raw response preserved']
- `ragtruth_8655`, `C-b91b5092871692e80efa4f0d`, independent: Technical verification failure: INVALID_STRUCTURED_OUTPUT after 2 attempts: ['ValueError: CONTRADICTED requires an exact conflicting quotation', 'ValueError: CONTRADICTED requires an exact conflicting quotation']

Latest claim labels by dataset: `{"fiqa": {"SUPPORTED": 39, "INVALID": 1, "CONTRADICTED": 2}, "ragtruth": {"SUPPORTED": 31, "INVALID": 1, "UNSUPPORTED": 4, "CONTRADICTED": 6}}`. Primary/independent disagreements and response/character errors remain inspectable. No missing/invalid label was filled with zero or relabeled unsupported.

The NLI tokenizer emits a warning when obtaining the full token list before windowing; actual model inputs use validated <=512-token windows, including joint boundaries. Earlier exports emitted a Matplotlib cache-permission warning; PNG/SVG exports succeeded using a temporary cache. Set MPLCONFIGDIR to `.cache/matplotlib` before exports/dashboard to keep this infrastructure cache local. No model inference ran on CPU.

## Acceptance evidence

| Check | Observed result |
|---|---|
| exactly_ten_unique_manifest_records | PASS |
| five_each | PASS |
| stage_checksums | PASS |
| draft_and_claim_source_integrity | PASS |
| all_ten_have_paired_branches | PASS |
| paired_identity_and_population | PASS |
| original_ledger_preserved | PASS |
| nonempty_answers | PASS |
| explicit_abstention | PASS |
| ten_ranked_fiqa_documents | PASS |
| ragtruth_original_responses | PASS |
| decisions_before_independent | PASS |
| observed_calls_fully_resident | PASS |
| independent_payload_isolation | PASS |
| independent_did_not_change_decisions | PASS |
| Resume same run | PASS; no additional LLM calls, stages/results/GPU evidence unchanged |
| Dashboard saved data | 33/33 render checks: eleven views × All/FiQA/RAGTruth; network access denied |
| Default offline tests | 33 passed, 2 explicitly skipped CUDA checks, 1 dependency deprecation warning |
| Explicit CUDA retrieval tests | 2 passed |
| Dependency compatibility | pip check passed |
| Python syntax | 84 sources parsed before additional report scripts; final count recorded in validation.json |

Fixtures cover device/offload rejection, immutable drafts and stable IDs, source offsets/semantic extraction contract, uncertainty/invalid/contradiction, retained/removed ledgers, explicit abstention, evaluator isolation, null denominators, annotation alignment, queue expiry/idempotency, checkpoint/crash recovery and saved-data loading. They establish engineering behavior, not broad model accuracy. Live secondary evaluation, full E0–E6 sweeps, remote distributed deployment, clean second-host installation and real human annotation remain unexecuted.

## Decision and stop condition

Do not proceed directly to the full pilot. The 10.26% FiQA and 29.03% RAGTruth supported retention, low character-level detection and two invalid reference labels require human inspection of source/extraction/NLI disagreements and approved calibration. The current checkpoint passes its structural engineering checks but does not satisfy a useful preservation objective. No pilot/final efficacy or statistical significance conclusion is made, even where exploratory intervals exclude zero.

A proposed future pilot starts from the pinned current model/retrieval configuration, exactly 25+25 preselected source-disjoint records, batch 1 for the 8B critic, sequential roles and saved checkpoints. First review this smoke and agree an extraction/span policy, preservation endpoint, evaluator acceptance criteria and calibration plan. Keep E1/E5 paired; run E0–E4 and E6 as explicitly separate approved conditions. Qualify any changed role/prompt/context before use. Human labels, secondary-model evaluation and final noninferiority margins remain pending. Approval is required to enable pilot; final 150+150 and lab deployment require separate approval.

Dashboard command (manual, loopback):

```powershell
$env:MPLCONFIGDIR = Join-Path (Get-Location) '.cache/matplotlib'
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

Saved exports: `fiqa/queries.json`, `fiqa/queries.jsonl`, `fiqa/claims.csv`, `fiqa/metrics.csv`, `fiqa/metrics.tex`, `fiqa/residual-rates.png`, `fiqa/residual-rates.svg`, with matching `ragtruth/` files under the authoritative run. Historical metrics/raw artifacts were preserved.
