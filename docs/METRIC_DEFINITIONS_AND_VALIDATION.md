# Metric definitions and validation, Phase 1.5

The authoritative new implementation is `metrics/phase15.py`, version `phase15-v2`, extending the frozen `evaluation/development_metrics.py` v1 inference snapshot. Saved historical metrics remain unchanged. `experiments/phase15_audit.py` independently reconstructs raw counts without calling this implementation. Dashboard Policy Comparisons recomputes the new definitions from saved answers and references, including historical runs.

Let C be the fixed original extracted claim IDs, V the subset with independent SUPPORTED/UNSUPPORTED/CONTRADICTED labels, S the supported subset and B the union of unsupported and contradicted. P is the set actually represented in final output, checked against rendered character ranges or exact source-span coverage. R=C\P includes removal and withholding. INVALID denotes failed verification; UNCERTAIN denotes unresolved judgment. Neither is a factual bad label. Missing reference coverage is explicit.

| Measure | Numerator | Denominator / undefined case |
|---|---|---|
| Supported retention | count(S intersect P) | count(S); null if zero |
| Supported loss | count(S intersect R) | count(S) |
| Evaluable removal precision | TP=count(B intersect R) | TP+FP, FP=count(S intersect R); null if zero |
| Evaluable removal recall | TP | TP+FN=count(B); null if zero |
| Evaluable removal F1 | 2TP | 2TP+FP+FN; null if zero |
| Baseline bad rate | count(B) | count(V) |
| Final bad rate | FN=count(B intersect P) | count(V intersect P); null for no evaluable content |
| Fixed-denominator residual | FN | count(V), never the final claim count |
| Evaluation coverage | count(V) | count(C) |
| Abstention | Records without represented factual claims | Available branches; coverage separately |
| Completeness | Sum of available 0–4 scores | Scored answers; N/A absent |

Report unsupported and contradicted counts independently and jointly. Track uncertain, invalid, qualified, removed, withheld, and partial representations. Qualification does not erase residual errors: a reference-bad claim still present under an uncertainty notice stays in the residual numerator. Unqualified supported retention is additionally reported so notices are not disguised as fully useful retained assertions. No semantically revised/new factual claims are emitted by the selected policy family; E7 would require separate re-extraction and verification.

Actual representation: atomic renderers emit unchanged normalized claim strings plus valid original citation markers and store exact output ranges, rechecked against final text. E1 uses exact original source offsets. E2/E3 render original sentence substrings and project only fully present original claim source spans; this is conservative for multi-sentence anchors and does not establish sentence-level semantic correctness. Ledger intent alone is never sufficient. Smaller localization spans do not redefine the evaluation claim population.

Complete-population removal precision remains null if any removed claim has an unknown reference. Complete-population F1 remains null if ANY original claim has an unknown reference: retained unknowns may be false negatives. Version v2 fixes that additional edge case without modifying the completed inference snapshot. The original FiQA E5 precision is known, but its complete F1 is unknown because its INVALID-reference claim was retained. Evaluable metrics are still reported, with unknown counts and precision bounds TP/(TP+FP+U) through (TP+U)/(TP+FP+U), U unknown removed. In the original RAGTruth E5: TP=10, FP=22, FN=0, TN=9, U=1. Evaluable precision=10/32=31.25%, F1=20/42=47.62%, complete precision=N/A with bounds 30.30–33.33%. This is not an excuse to replace missing labels. FiQA E5: TP=2, FP=35, FN=0, TN=4, U=0. The independent audit and hand-calculated regression agree.

Aggregation: micro adds *all* row numerators and denominators. It never drops an entire record because one metric is undefined. Complete-population unknownness propagates. Macro averages defined per-record rates and exposes eligible/planned counts. Confusion is summed directly, not inferred from averaged percentages. The historical summary dropped rows with undefined removal metrics when constructing their displayed raw totals; versioned new summaries correct that bookkeeping without editing historical evidence.

Detection: RAGTruth response confusion uses any original human hallucination span versus any predicted bad original-response span. Character metrics use unions of Python character intervals, preventing double counting. Exact-span metrics use exact interval sets. Claim-level original-span overlap is a *projection of human span labels* onto extracted claims, not a human judgment of each normalized proposition. Report annotation subtleties and extraction errors. FiQA qrels supply retrieval P/R/Hit/nDCG@3/5/10 and MRR only; no FiQA human hallucination labels are invented.

Citation metrics remain cited-only semantic NLI estimates with explicit invalid IDs, coverage, pair/joint denominators and uncalibrated-model limitations. General answer correctness remains N/A without valid factual references. Coherence/relevance/completeness rubrics are automated context judgments, distinct from claim support. Identical answer strings are scored once per record and shared across conditions. Original and revised reference versions are both shown; repeatedly inspected smoke labels are development feedback.

Uncertainty is descriptive query/source-cluster bootstrap (seed 17, 2,000 replicates), never nested-claim iid sampling. Ratios with zero bootstrap denominators remain undefined and valid replicate coverage is recorded. Five source groups per dataset cannot support generalization/significance claims. Metric definitions are not tuned for the provisional 90% targets.

Regression suite `tests/test_phase15.py` covers known 10/22 removal counts, unknown-reference bounds, empty-answer N/A, preserved incomplete-row numerators, output-range validation, qualified bad claims remaining bad, evaluator truncation/missing-conflict repairs, unrelated-NLI veto rejection, exact evidence units, extraction qualifier failures and transient atomic export locks. Additional full validation results appear in PHASE1_5_VALIDATION_REPORT.md.

## Phase 1.6 additions

phase16/evaluation.py adds explicit incomplete historical-condition coverage: E5has5/20branches, never an implicit20record result. E1/E4/E8/E9/E11 use the common186proposition/source-sentence population (old42unchanged); extraction failures fall back transparently to source sentences. Interpret atomic metrics with that mixed-population limitation; fallback/no-fallback and original5/new15 are separately reported.

Original human span metrics include response confusion, union character micro/macro rates, exact-span P/R and maximum one-to-one overlap matching at IoU.1/.5. Empty prediction precision is undefined; clean-response false positives are explicit. Original normalized-claim human truth is unavailable: source-overlap claim metrics are proxies only. Original implicit_true/due_to_null/meta/category attributes remain attached to evaluation data, never inference. Human annotations are not transferred to corrected text.

Source patching stores exact survivor certificates and rejects partial anchor deletion or removal of overlapping supported/uncertain/invalid claims. Complete normalized propositions are checked against actual final output; ledger intent is insufficient. General correctness/new semantic errors remain human-pending. Original-task word counts are deterministic proxies with eligibility; full task answer rubrics remain automated. Identical answer strings share a score per record. All references, unknown counts, numerators/denominators and macro eligibility remain explicit.

Source-group bootstrap uses seed16017/2000replicates; micro-ratio intervals resample counts while paired-query difference intervals average per-source rate differences. These are different estimands. Zero denominator replicates are excluded with coverage. No significance/generalization claim is made on20inspected source groups. Candidate comparisons against E5 are restricted to original5; All20 E4−E8 includes historical prompt provenance, while New15 isolates model change and E8−E9 isolates structure.

New tests cover one-to-one matching, competing interval assignments, exact source survivors, shared good/bad anchor protection, partial-overlap rejection, public loader gold-field rejection despite matching hashes, verifier payload isolation, missing-condition coverage, blank-human-form rejection and modal-scope guard regression. Final XML/JSON evidence is under results/development/phase16/validation and corresponding test/dashboard files.

## Phase 1.7 estimands and reproducibility

Correction metrics retain phase15-v2 unknown/undefined behavior and source-group aggregation. Active Phase 1.7 analysis is comparison-v1/analysis-v2.json, preserving analysis.json. Report TP/FP/FN/TN, supported retention/loss, removalP/R/F1, original/final bad rates, fixed-original residual, reference coverage, abstention, review/action coverage and word-limit eligibility. Unknown/unreviewed human labels are materialized as UNCERTAIN for complete-population unknown propagation. Faithful human-reviewed subsets are separately named, never silently substituted for186 claims.

Review-required rate uses all original common claims, including planned removals blocked by source protection. Action coverage=1-review rate is distinct from removal/reference/record coverage. Whole-output residual risk includes retained bad review-deferred claims. Model bad-label localization differs from correction-deletion coverage; both are reported independently. Original-human category and implicit_true recall supplement character/exact/maximum-one-to-one IoU.1/.5. Offsets stay on original responses only.

All 20 source groups, Original5/New15,3 tasks,Clean/HumanAnnotatedBad andFallback/NoFallback are separate. E5coverage remains5/20. Bootstrap2000/seed17017 resamples source groups; undefined replicates expose coverage. Paired mean-record-rate intervals and micro-ratio intervals are different estimands. Absolute and relative differences preserve undefined baselines. One-label reference influence is hypothetical, not a revised truth set. No significance/generalization claim is supported. Raw output/source certificate recomputation and no-call resume are executed by phase17_validate.py.
