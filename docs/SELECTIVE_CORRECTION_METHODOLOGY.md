# Selective correction methodology — Phase 1.7

## Hypothesis, mechanism and estimands

Let C be the fixed common propositions, E complete public source evidence, v_i the saved E8 factual state, q_i exact source-conflict provenance, a_i the correction action and P the propositions actually represented in output. No evaluator label or human span participates in v_i, q_i or a_i.

E12 uses a_i=REMOVE only if v_i=CONTRADICTED and every cited conflicting quote is an exact nonempty substring of its supplied evidence ID. SUPPORTED maps to RETAIN. All other states map to REVIEW_REQUIRED and remain represented. Quote validity proves provenance, not semantic contradiction. The system does not pretend that agreeing models or exact quotes establish truth. Unsupported/uncertain content remains in residual-risk counts; no notice or review flag makes it safe.

The normalized renderer keeps unchanged common proposition text with exact output ranges. E12-source instead deletes a complete original anchor only when every overlapping claim is removal-authorized and wholly inside that anchor. A shared supported, uncertain or invalid claim, or partial overlap, blocks deletion. Exact survivor certificates prove literal text provenance, not semantic preservation. Blocked planned removals count as requiring review in analysis-v2. No partial factual editing or new rewriting is attempted.

Ret=|S intersect P|/|S|; loss=1-Ret; TP=|B minus P|; FP=|S minus P|; FN=|B intersect P|; TN=|S intersect P|. Precision=TP/(TP+FP), recall=TP/(TP+FN), F1=2TP/(2TP+FP+FN). Fixed residual=FN/|V|; final risk=FN/|V intersect P|. V comprises evaluable original references; unknowns propagate into complete-population metrics. Review rate=review-required original claims/|C|. Action coverage=1-review rate is distinct from removal rate, factual-reference coverage and response coverage. Conditional review risk never replaces whole-output residual risk.

## Observed rejection

E12 has TP3/FP4/FN13/TN166; retention97.65%, precision42.86%, recall18.75%, F126.09%. Twenty-one claims require review. E12-source has TP1/FP1/FN15/TN169; retention99.41%, recall6.25%, F111.11%. Five additional planned removals are blocked, giving26 review-required claims. Both fail the registered TP>=11preservation/mitigation criterion. High retention is not useful mitigation by itself.

The separate deterministic structured check recognizes only exact named-entity reservation/outdoor-seating grammar and explicit boolean source fields. Null/missing is UNKNOWN, never false. Unsupported paraphrases are NOT_APPLICABLE. It is an audited diagnostic, not a learned universal verifier or an executed replacement correction pipeline; recognized coverage and disagreements are saved. No schema-unjustified inference is used to patch benchmark scores.

## Remaining dependencies

Selective prediction motivates exposing rejection coverage and risk ([SelectiveNet](https://proceedings.mlr.press/v97/geifman19a.html)); that trained method is not reproduced here. The current policy has no calibrated confidence model and no tuned threshold. E15 integration is deferred because no component demonstrates the required joint benefit. Source-preserving factual rewriting remains deferred until introduced claims can be independently verified. Genuine fidelity/claim/answer adjudication is still required.

## Observed deterministic-check coverage

The narrow boolean grammar matches 5 of 86 data-to-text propositions: four supported and one contradicted by explicit entity-bound source booleans. It does not match a null-valued proposition in this natural population; null handling is checked with authored unit tests. The reservation case exposes a Gemma polarity inconsistency, but this limited coverage does not establish a complete task-aware verifier or a new human reference.
