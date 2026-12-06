> Historical Phase1/1.5 document. Active Phase1.6 research uses RAGTruth only; see RAGTRUTH_EXPERIMENTAL_PROTOCOL.md and METHODOLOGY_V3.md. Pilot/final execution remains unauthorized.

# CriticRAG 2.0 paper working outline

Status: provisional research scaffold. No final abstract, novelty claim, results claim or conclusion is established. The prior paper was unavailable; this outline follows verified code, protocol and actual experiment artifacts.

## 1. Abstract

Pending approved final results and human validation.

## 2. Introduction

Frame evidence-grounded answering and the joint objectives of reducing unsupported/contradicted propositions while preserving supported information, completeness and attribution. Distinguish evidence support from general factual correctness. Add verified primary literature before publication.

## 3. Problem statement

Compare the original draft and selective correction on a fixed original claim population. Empty/abstaining answers and deleted supported facts must remain visible.

## 4. Related work

Literature review pending: atomic claim extraction, post-generation verification/correction, citation entailment, NLI calibration, cross-model judging and information-preservation evaluation. Do not infer novelty from combining models or GPUs.

## 5. Research gap

Evaluate denominator control, evaluator dependence, deletion cost and reproducible resource accounting. Establish any gap using verified literature, not the repository's existence.

## 6. Research questions

Use the approved RQ1–RQ9 covering unsupported claims, preservation, cross-model verification, atomic extraction, NLI, extra retrieval, human-annotation detection, computation cost and cross-dataset generalization.

## 7. Proposed methodology

See METHODOLOGY.md and the source/version snapshots in each run. E1/E5 share the immutable draft and initial evidence. E6 is separate; regeneration is not a primary condition.

## 8. System architecture

See ARCHITECTURE.md for stage batching, strict GPU lifecycle, schemas, transactional storage and saved-result presentation.

## 9. Dataset description

See DATASET_PROTOCOL.md and versioned manifests. FiQA qrels are retrieval relevance labels. RAGTruth detection uses original responses/context and existing hallucination spans.

## 10. Experimental setup

Record actual model digests/revisions/quantization, role prompts, context limits, seeds, environment, GPU and sampling. Only one local RTX 3050 6 GiB has been verified. Final settings remain to be approved/frozen after pilot.

## 11. Evaluation metrics

See METRICS.md. Report preservation/removal and fixed-denominator residual measures alongside final-answer rates, coverage, failures, abstention, semantic citations and computational cost.

## 12. Results

Final research results pending. SMOKE_TEST_REPORT.md contains engineering observations only, with actual failed records and automated-label limitations.

## 13. Ablation studies

Executors exist; broader ablations are not claimed executed. Predefine the primary comparison and distinguish exploratory pilot analyses from confirmatory testing.

## 14. Statistical analysis

See STATISTICAL_ANALYSIS.md. Cluster by query/source, retain missingness, report paired effect estimates/95% intervals, and approve formal margins/multiplicity policy before final.

## 15. Error analysis

See ERROR_ANALYSIS.md and raw run events. Include extraction/verification/attribution failures and supported-information loss, not only residual bad claims.

## 16. Computational performance

Use actual saved GPU placement, device-wide sampled peaks, backend token rates, per-call/stage timings and model switching. Separate initialization, user pipeline and offline assessment where timing boundaries permit.

## 17. Limitations

Automated reference labels require human validation; different families can share errors. NLI may miss long-distance support or misjudge source alignment. Source-span anchors can make word-level predictions coarse. FiQA lacks claim/answer gold labels. Citation scope and extraction completeness remain uncertain. Smoke sample size is insufficient for effectiveness conclusions. Lab fleet topology, domain model accuracy and final dataset redistribution terms remain unverified.

## 18. Future work

Subject to approval: pilot calibration and human review; final frozen evaluation; authorized lab worker deployment; improved fine-grained span attribution and separately controlled additional retrieval/regeneration.

## 19. Conclusion

Pending final evidence. Do not present implementation success as research effectiveness.

## 20. References

Verified source repositories/model documentation are linked in DATASET_PROTOCOL.md and MODEL_SELECTION.md. Formal paper citations/authors/DOIs must be checked before inclusion; none are invented here.
