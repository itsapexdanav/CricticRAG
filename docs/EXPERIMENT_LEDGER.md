# Phase 1.5 controlled development ledger

Authorization: same ten saved smoke records only. No pilot/final inference, no laboratory deployment, no new human labels. Historical evidence SHA-256 inventory is `results/development/phase15/audit-v1/historical-sha256.json`. Any inspected smoke label is development feedback, not independent confirmation.

| Intervention | Hypothesis and control | Outcome / decision |
|---|---|---|
| A0 independent reconstruction | Recount original claim references and actual rendered answers without importing production metric functions | Reproduced all headline original rates; 53 of 57 supported losses are primary-supported/NLI-veto cases, four primary/reference disagreements. RAGTruth evaluable removal precision 10/32, F1 20/42; one removed invalid-reference claim prevents complete-population scoring. |
| A1 NLI implementation probe | Compare legacy pair construction with standard tokenizer paired API; premise=evidence, hypothesis=claim; 14 authored cases | Tensor inputs match; label mapping correct. Unrelated premise falsely contradicted with >.999 confidence. Short exact evidence sometimes changes neutral/contradiction to support. Domain/granularity error demonstrated; no tokenizer reversal defect found. |
| A2 verdict-first bounded verifier | Limit rationale length and make verdict first to address runaway output | Rejected as candidate contract: critic 10/14, Qwen secondary 12/14, Gemma 11/14; critic/Gemma failed negation, rationale/verdict inconsistency. Complete failures preserved. |
| A3 bounded reasoning before verdict | Same model/context/fixtures; short comparison before evidence IDs and verdict; explicit time/entity binding and conflicting-source handling | Executed qualification results and subsequent controlled experiment appended below; never choose by favorable correction score. |
| A4 finer evidence and auxiliary aggregation | Fixed original draft/evidence/claim population; CUDA BGE rank exact sentence/window units, top6 + at most2 cited units; NLI per unit and joint top3 | Compare relevance-filtered any-support, score-weighted, citation-only and joint methods; threshold grid .50/.60/.70/.80/.90/.95 is sensitivity only, not calibrated selection. |
| A5 correction ablations | E1 original answer, E4 critic-only, E5 preserved strict gate, E5-A revised aggregation with strict policy, E5-B bounded secondary evidence review, E5-C explicit unresolved qualification | All use common original 84 claims and both frozen/revised independent reference populations. E4-S separately tests selected evidence with revised primary prompt; it changes two components and is not attributed solely to selection. |
| A6 source localization | Select a smaller exact original quote per frozen claim without giving the localizer truth labels; preserve permanent claim IDs | Compare original/selected detection crossed with old/new span projection; exact substring checks do not establish semantic alignment. |
| A7 extraction fixtures | Six authored compound/number/unit/negation/conditional/quantifier/entity/time cases using current Phi extractor | 4/6 exact fixture expectations passed, no invalid execution. Counts/marker checks are imperfect proxies; full outputs preserved. Original 84-claim controlled population remains frozen. |
| I/O recovery | Observed temporary Windows destination-handle lock during atomic export | Bounded retry of the same os.replace; prior file never deleted. Injected-lock regression passes. Interrupted qualification attempts remain saved. |

Selection rules before controlled run: use current .80 NLI threshold for the main comparison, do not tune it for 90% targets. Secondary is Qwen using a separately qualified evidence-review contract; its generator-family coupling is disclosed. Gemma remains isolated from correction. Test model capabilities on authored fixtures; retain all failed/inconclusive results. No model replacement or additional download was performed.

## Completed Phase 1.5 decisions

The authoritative combined comparison is `results/development/phase15/comparison-v2`; v1 remains preserved. The v2 reporting-only change propagates retained unknown references into complete-population F1 and rejects unknown state names. It does not rerun or change any inference, answer or reference. Controlled source hashes therefore remain resumable.

| Experiment | Observed result | Decision |
|---|---|---|
| Rationale-first verification | Llama10/14, Qwen11/14, Gemma12/14; Llama/Gemma basic negation gate fails | Diagnostic execution explicitly marked; no scientifically qualified verifier claimed |
| Audited extraction | 6/6 targeted fixtures; all ten drafts complete, 78 exact-offset claims | Preserve as candidate contract; fidelity pending; original84 denominators unchanged |
| E1/E4/E5/E5-A/B/C | 100 total branches after supplemental controls, all original ten records | E4 provisional simpler architecture, not pilot-ready |
| E2/E3 | Real sentence verification, 96/93 calls including retries | No consistent advantage over atomic E4 |
| E4-P / E4-S | Real full/selected evidence with same new prompt | Selection has reference-sensitive trade-off; exclude from provisional E4 |
| Localizer | 61 exact alignments,23 explicit fallbacks; original-detector charF1 .143→0 | Reject for candidate; retain original source anchors |
| Bias probe | 10 actual calls; scalar order/verbosity invariance on one easy case; abstention leniency | Cannot establish unbiased judge |
| Full task rubric | 83 distinct-answer calls; all100 branches covered | Use complete original RAGTruth task; keep earlier short-task scores separately |
| NLI aggregation/thresholds | Four methods, six thresholds; strict-gate supported loss remains severe | Remove mandatory NLI; retain diagnostic evidence |
| Reference drift | 2/42 FiQA,14/42 RAGTruth judgments change | Report both references; require adjudication |
| Final reproducibility | Historical87 hashes unchanged;110 checkpoints/489events unchanged on actual resume | Local reproducibility passes; dirty tree archived, no cross-host claim |

Metric/merge preparation had one reporting-script type error (string versus Path) before any comparison file was written; fixed, then comparison-v1 completed. No inference was repeated for it. An existing full-train data-alignment integrity test was narrowed to the saved five RAGTruth records so routine development tests no longer scan reserved annotations. No held-out outcome influenced selection.

E4 improves preservation but does not dominate strict E5 on residual hallucination. E5-B's attractive frozen RAGTruth result is not stable under revised references and is worse than E4 on FiQA. The simple candidate is selected with those costs disclosed. E6, E7, pilot, final, distributed execution and real human annotation remain unexecuted.
