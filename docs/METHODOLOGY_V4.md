# CriticRAG methodology v4 — Phase 1.7

## Scientific objective and current decision

Measure evidence-grounded hallucination mitigation while controlling supported-information loss, review coverage, task failures and reference uncertainty. The empirical contribution is not established; no novelty or published-method superiority is claimed from combining atomic extraction and verification. RAGTruth remains exclusive; FiQA is preserved as history.

## Shared architecture and formal policy

Full public task/source -> fixed common propositions with exact original anchors -> evidence-bound four-state verifier -> separately authorized correction -> actual-output representation -> independent evaluation-only references. Extraction fidelity, source alignment, classification, localization, correction and evaluation remain distinct. Human spans and Gemma labels never enter correction. Datasets,186claimIDs and old/new/task groups stay frozen.

For C original propositions, v_i in {SUPPORTED,UNSUPPORTED,CONTRADICTED,UNCERTAIN,INVALID}, evidence references q_i, policy a_i in {RETAIN,REMOVE,REVIEW_REQUIRED,ABSTAIN}, and final represented P, compute TP/FP/FN/TN from the same S/B evaluable reference sets for every policy. Unknown original labels preserve unknown completeF1; retained bad claims under review count in FN. Complete source text is never silently truncated.

E8 is the provisional simpler control; E9 remains a competing structured control. E12 tests exact-conflict-bound removal, retaining uncertainty for review; E12-source additionally protects overlapping claims with full-anchor deletion and exact source survivors. E13 reorders all sentence evidence units for summaries under the unchanged ordinary Qwen interface, preserving full-document/task access. E14 uses unique full-proposition exact-token matches only, with no classification change. E16 is a standalone specialized binary baseline, not an NLI agreement gate. E15 is deferred after component failures. No new factual rewriting or partial editing is executed.

## Evaluation and readiness

Use original-human response/character/exact/one-to-one IoU localization, automated-reference correction metrics explicitly labelled diagnostic, all 3 tasks, clean/bad, old5/new15 and fallback strata. Report micro/macro eligibility, source-bootstrap uncertainty, paired differences, review/action coverage, residual risk and compliance separately. Factual consistency/completeness/semantic preservation need genuine independent human answer assessment. Fresh fixtures remain provisional pending independent review; all tested models fail capability qualification.

The current result is a negative bounded study: safer deletion rules can lose mitigation, evidence ordering can raise annotation overlap while harming supported content, and a compact specialist can raise recall while adding false positives. Keep E8/E9 for reviewed comparison, not pilot scaling. The full report contains raw counts, reference drift, costs and real engineering checks. No single automated quality score establishes success.

## Literature positioning

[RAGTruth](https://aclanthology.org/2024.acl-long.585/) motivates original-response word-level analysis; [MiniCheck](https://aclanthology.org/2024.emnlp-main.499/) motivates a specialized grounding comparison; [SelectiveNet](https://proceedings.mlr.press/v97/geifman19a.html) motivates explicit rejection coverage and risk; [judge reliability](https://arxiv.org/abs/2306.05685) motivates evaluator/presentation audits. Earlier FActScore, SummaC, AlignScore, RARR and FAVA positioning is retained in METHODOLOGY_V3.md. Only the adapted MiniCheck candidates are locally executed; other methods are conceptual comparisons, not reproduced baselines. A contribution requires human-adjudicated, held-out joint preservation/mitigation benefit after capability qualification.
