# Phase 1 engineering failure analysis

All attempts are retained under `results/smoke/paired/`. They use the same ten dataset IDs. Changes between attempts are engineering versions, not paired research comparisons across attempts.

Initial attempt `smoke-20261206-v2` accounted for ten records and marked all ten failed. Three FiQA extractions exceeded the conservative context budget; one draft exhausted output tokens; several Phi outputs paraphrased source quotations or invented schema/citation fields. Two RAGTruth records reached correction but failed the answer rubric because the model omitted required rationale. Partial labels also had poor coverage. These outcomes do not support a mitigation claim.

Revision `smoke-20261206-v2r1` saved all ten immutable drafts and improved execution, but retained failures for citation mapping, conservative byte-budget rejection and a source-alignment contradiction. Its results remain separate. Increasing a successful-record count is an engineering reliability change, not evidence of improved research effectiveness.

Current fixes: constrained original-source IDs instead of copied quotations; exact offset lookup; literal citation inheritance rather than model-generated IDs; mandatory schema-constrained answer rubric; qualified Phi context budget; actual pinned-GGUF token budgeting with schema/template reserve; content-based permanent claim identity; raw-response recovery across a draft checkpoint crash window; checksummed events; rejection of incompatible resume attempts without modifying old results.

Source-alignment conflicts remain failures requiring review. Do not turn off the guard, relabel INVALID as unsupported, remove difficult records, fabricate reference labels or relax NLI thresholds to improve scores. False positives/negatives, supported-information loss, wrong citation scope, missing extraction and correlated evaluator errors require actual human validation and approved pilot calibration.

The final smoke report links actual latest-run counts, error categories, retained/removed claims, reference-label coverage and GPU evidence. NLI is an assist; a strong source-alignment disagreement can be a model error as well as an extraction error. Record it as unresolved review, not established factual falsehood.

Actual r2 outcome: all ten records reached saved answers and rubrics; eight completed and two have an INVALID independent claim (`fiqa_dev_4670`, `ragtruth_8655`). All paired identities/ledgers, GPU checks, real resume and dashboard rendering passed. E5 retains only 4/39 independently supported FiQA facts and 9/31 RAGTruth facts; five records explicitly abstain. This is severe supported-information loss, not successful mitigation. Primary-critic RAGTruth response F1 is 0.80 but character-union F1 is only 0.1426 and exact span overlap is zero. Human review/calibration is necessary before pilot scaling; no threshold/evidence/population adjustment was used to conceal those outcomes.
