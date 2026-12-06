# Model and verification validation — Phase 1.5

All roles use pinned existing artifacts, with no new model downloads or score-driven replacement. Fixture success is not domain validity.

| Role | Artifact | Fixture result | Decision |
|---|---|---|---|
| critic | llama3:8b-instruct-q4_0 | 10/14, INVALID 0; basic gate False | Diagnostic only; expanded failures remain |
| secondary | qwen2.5:3b-instruct-q4_K_M | 11/14, INVALID 0; basic gate True | Diagnostic only; expanded failures remain |
| evaluator | gemma2:2b-instruct-q4_K_M | 12/14, INVALID 0; basic gate False | Diagnostic only; expanded failures remain |
| extractor | phi3.5:3.8b-mini-instruct-q4_K_M | 6/6, INVALID 0; basic gate True | Targeted extraction regressions pass; fidelity pending |

DeBERTa `cross-encoder/nli-deberta-v3-base` revision `6c749ce3425cd33b46d187e45b92bbf96ee12ec7` has mapping 0=contradiction, 1=entailment, 2=neutral. Evidence is premise; claim is hypothesis. Legacy pair-construction tensors equal the standard paired tokenizer API on all 14 authored fixtures. Twelve expected states match. Irrelevant evidence and a some/all distinction produce false contradiction. Long-distance support, domain suitability and score calibration remain limitations. The .80 threshold is a held-fixed sensitivity anchor, not a calibrated probability guarantee.

Critic failures include negation, quantifier, temporal and conflicting-source handling; secondary failures include temporal, neutral distractor and conflicting sources; evaluator failures include negation and conflicting sources. A quote ID validates provenance, not entailment. Rationale-first prompting does not eliminate these failures. Earlier verdict-first trials and interrupted Windows export attempts remain saved, including raw responses. No invalid execution is silently treated as unsupported truth.

The old extractor passed 4/6 earlier coarse checks, but those checks missed loss of shared time and an elliptical predicate. The new six-fixture contract requires per-claim qualifiers and complete predicates; the quantifier case accepts two complete claims rather than insisting on one. Therefore 4/6→6/6 is not an unchanged-metric improvement estimate. Audited extraction on the ten saved drafts yields 78 claims (38 FiQA, 40 RAGTruth), with all exact source offsets valid and no technical failures; coverage/fidelity/duplication judgments require real review. The original 84 IDs remain the controlled population.

Generator Qwen 2.5 3B Q4_K_M drafts and BGE embedding/retrieval outputs are reused from the historical smoke; their quality is not newly established here. Qwen's new role is separate evidence review. Phi3.5 3.8B Q4_K_M uses context 6656/output1536; Llama3 8B Q4_0, Qwen and Gemma2 2B Q4_K_M verifier/rubric contexts use 8192/output768. Temperature, seed, exact tokenizer/backend and all other inference settings are recorded per raw call; seed17 is the main setting. BGE reranker performs new CUDA within-evidence selection, not retrieval expansion. See configs/model_artifacts and manifests for exact digests/revisions; no floating tag is accepted as the complete identity.

Strict GPU policy checks both placement and token budgets, rejects CPU fallback and truncation, and unloads models between stages. CUDA NLI and reranker use their pinned local checkpoints. Unavoidable tokenization/storage/orchestration and explicit retrieval correctness references use CPU.

## Observed combined-run LLM costs

These are new calls including retries and development evaluation, not end-to-end policy latency. Old E4 primary inference is reused and is not claimed free. E2/E3 use saved sentence populations with different call counts. Stage elapsed times include overhead; per-call sums do not.

| Stage | Calls | Call seconds | Mean tokens/s | Peak device GiB | Full GPU calls |
|---|---|---|---|---|---|
| E2 | 96 | 309.66 | 40.75 | 2.573 | 96 |
| E3 | 93 | 692.68 | 20.10 | 5.809 | 93 |
| E4-P | 84 | 163.97 | 31.88 | 5.727 | 84 |
| answer_evaluation | 58 | 147.40 | 67.37 | 3.074 | 58 |
| independent | 84 | 160.38 | 54.71 | 3.096 | 84 |
| localization | 116 | 99.76 | 36.16 | 5.704 | 116 |
| rubric | 83 | 220.40 | 67.38 | 2.971 | 83 |
| secondary | 62 | 99.60 | 64.46 | 2.974 | 62 |
| selected_critic | 84 | 157.24 | 31.89 | 5.842 | 84 |

| GPU stage | Elapsed seconds | Telemetry sample errors |
|---|---|---|
| claim_evidence_selection | 29.18 | 0 |
| audited_nli | 33.48 | 0 |
| selected_critic | 170.25 | 0 |
| localization | 113.64 | 0 |
| secondary | 106.78 | 0 |
| independent | 171.12 | 0 |
| answer_evaluation | 155.73 | 0 |
| E2_sentence_verification | 322.78 | 0 |
| E3_sentence_verification | 1352.15 | 1 |
| E4-P_full_evidence_revised_prompt | 174.93 | 0 |
| full_task_answer_rubric | 231.72 | 0 |

One NVML sampling error occurred during E3; full before/after placement checks pass but memory inside the gap is unknown. Memory values are sampled device-wide use, not exclusive allocation or a proof that no unsampled peak occurred. All compared model operations were run sequentially on RTX 3050 Laptop 6 GiB, UUID `GPU-2f52a94c-6c60-edb1-5816-452b89d3d5a0`; driver 610.60, Python3.11.9, torch2.7.1+cu128. Qualifications, extraction and synthetic bias-probe costs are separately preserved in their own GPU/raw-response artifacts and excluded from the 760-call comparison total.

## Evaluation isolation and selection

Independent claim payloads contain only question, complete original evidence, claim ID and text. Correction does not import evaluator outputs. Full-task answer scoring receives opaque answer IDs, source context and original task only, randomizes order and scores identical answer strings once. Old and revised reference labels are applied to every method, not selected per method. Revised claim reference coverage is 84/84 with zero INVALID states, but this is execution coverage, not factual accuracy.

Three synthetic bias groups (ten actual calls) show stable scalar scores under two orders and no concise/verbose difference in one easy case. Abstention leniency is observed. Latent family bias is unmeasured. Gemma's 12/14 fixture result and 14/42 RAGTruth label changes preclude claiming an independently validated judge. Human adjudication remains required.

The measured candidate is E4, single critic without mandatory NLI. It trades some residual error for much better preservation and lower model complexity. NLI/secondary/selected-evidence/localizer additions do not demonstrate robust net benefit under both reference versions. This is a provisional architecture decision; the current critic is not cleared for a scientific pilot.

