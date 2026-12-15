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

## Phase 1.6 completed controlled development

RAGTruth only. Git41f4ac7 checkpoints Phase1.5 source/provenance; raw historical hashes remain unchanged. Twenty fixed training source groups, six generators,7QA/6Data2txt/7Summary and7bad/13clean; metadata-only50pilot/300finalreservations are disjoint and unexecuted. All record IDs and original attributes remain preserved.

| Intervention | Observation / decision |
|---|---|
| New verifier benchmark |32development+32qualification fixtures,16categories; all ordinary/structured Qwen/Gemma protocols fail critical gate; no tuning afterward |
| Structured component alignment | Qwen25→20/32 and Gemma25→21/32 qualification; rejected as assumed improvement; natural E8/E9 data retained |
| Reference audit | Versioned development entity-label erratum; post-qualification existential label sensitivity retained separately; no prompt changes or discarded outputs |
| Tokenizer compatibility | Installed GGUF converter lacks Qwen3 architecture; exact pinned GGUF tokenizer metadata adapter; runtime backend bounds/full-GPU checks pass; initial failed attempt preserved |
| Extraction | Phi18/20,176claims; Qwen18/20,228claims; lexical12fixture scores9/12,10/12; semantic fidelity pending |
| Guard-scope correction | Saved-output replay identifies modal-scope overreach; ambiguous cases REVIEW_REQUIRED, zero new inference, no active population replacement |
| E4/E8/E9 | Same common186propositions; original42unchanged; original5 E4 reuses historical contract, new15 model comparison isolated |
| E10 | Direct exact error-quote localization, independent of atomic verdicts; original-human metrics by task |
| E11 | Full source-anchor deletion requires bad overlapping claims+direct error quote; exact output survivors; no factual rewrite |
| MiniCheck-adapted | Pinned published binary grounding checkpoint, explicit2048token windows and max support; separate diagnostic baseline, not published-score reproduction |
| Human workflow |42claims, actual answer/fidelity outputs, two blank reviewer copies, agreement/adjudication import; actualhumanlabels0 |
| Selection |E8 provisional development candidate; no critical-qualified verifier; no pilot-readiness claim |

All natural-policy results, original5/E5 comparisons, task-specific rates, source-group intervals, failed operations and costs are in PHASE1_6_VALIDATION_REPORT.md and comparison-v1. Historical FiQA remains available but inactive. No pilot/final/lab inference was executed.

## Phase 1.6 final engineering closeout

All 55 GPU-enabled tests passed with zero skips/failures/errors; one upstream Starlette/AnyIO deprecation warning remains. Dependency checking found no broken requirements. All 45 saved-data dashboard checks passed across fifteen views and the three task filters; historical dashboard validation separately passed 47 checks. PowerShell reported Streamlit bare-mode warnings as native stderr during dashboard validation; the structured validation artifact records every rendering check as passed.

All 23 final reproducibility checks passed. The 187 historical artifact hashes remain unchanged; all 65 recovered checkpoints and 559 parent raw events match. An actual completed-run resume preserved all 140 stage checksums, 801 raw events, result and telemetry hashes, with no additional inference. All 1,212 recorded LLM calls across the qualification, extraction, controlled comparison, baseline answer scoring and judge probe have full-GPU placement checks. MiniCheck tensor inference is recorded separately and is not included in that LLM-call count. The controlled comparison plus baseline answer scoring accounts for 811 calls. E8 verification took 532.72 call-seconds versus E9's 791.98 on the same twenty records; this excludes stage overhead and is not a generalized speed benchmark.

Human review remains pending: 42 claim items, 80 distinct answer items and 40 extraction-fidelity items, each prepared for two reviewers, with zero real annotations. The answer-judge abstention/incorrect-answer probe exposes unreliable utility ratings; those scores cannot establish success. E8 is a provisional research choice only. No tested instruction contract passes critical qualification. Pilot50, final300 and laboratory execution remain unstarted and unauthorized.

Evidence: results/development/phase16/final-tests.xml, dashboard-final-validation.json, dashboard-historical-validation.json, validation/validation.json and validation/source-sha256.json. The source ZIP captures the dirty working tree, including these final documents. This establishes local checkpoint reproducibility, not clean-host installation or stochastic replication.

## Phase 1.7 bounded development completed

Registered before inference: E12 saved-E8 selective contradiction removal plus source-output variant; E13complete-evidence unit ordering on 58 summary claims; E14fixed-state exact token alignment; E16one specialized MiniCheck T5 candidate. E15integration deferred because components fail joint selection. Allold1,212LLMcalls reused; new200LLMcalls and234CUDApairs, no successful inference repeated except explicitly registered presentation/repetition diagnostics. Newmodelrevision/digests, fixtures, contexts, token bounds, GPUplacement and failures persist.

E12TP3/FP4/FN13/TN166 improves retention but fails recall. E12-sourceTP1/FP1/FN15/TN169 retains information but barely mitigates. E13TP12/FP19/FN4/TN151 improves summary annotation recall97/107 but adds cleanFP and supported loss. E14doesnotimprove E8characterunion. E16TP13/FP30/FN3/TN140 increases recall but harms retention. FreshQwen/Gemma24/32 four-state andT526/32 binary allfail fixedqualification. Gemma freshanswerbounds pass7/20 qualification; no referencepromotion. E8provisional/E9competing controls retained; no pilotreadiness.

Negative/failed evidence retained: initial sandbox model-download failure; audit-v1 fallback-tag oversight corrected in audit-v2; firstfour presentation tests are identical prompts, followed by registered six-call counterbalancing amendment; review coverage augmented in analysis-v2; initial dashboard4legacy-page exceptions fixed by routing to new-schema saved views. No hidden prompt tuning, population replacement or historical overwrite. Expanded186claim/101 answer forms and48 semantic/30 answer fixture-review items remain genuinely unannotated. Finalreport and validation artifacts record real checks, not planned checks.

## Phase 1.7 final engineering closeout

All 82 tests passed with GPU tests enabled and zero skips/failures/errors. This includes 27 Phase 1.7 regressions; one upstream Starlette/AnyIO deprecation warning remains. The last regression exercises the annotation-import workflow on an authored toy source inside the test temporary directory. It creates no annotations or imported-human status in the research population. Actual genuine human annotations remain zero.

All 84 current saved-dashboard checks passed across 16 pages, 13 reliability sections and all three task categories. The 47 historical dashboard checks passed. The first dashboard run's four legacy metadata errors are preserved in dashboard-validation.json; corrected runs are dashboard-validation-v2/v3.json. The actual-import progress display was added and rerendered, so future genuine submissions can expose agreement and reference transitions without altering blank templates.

All 30 reproducibility/integrity checks passed. Actual completed resumes of seven new replay/inference runs added no calls and changed no stage checksums, event payloads, results or telemetry. The completed Phase 1.6 resume also added no inference. All 187 earlier artifacts and 138 Phase 1.6 files match their initial hashes. A full byte archive of the latter is retained in start/phase16-artifacts.zip.

The first integrity attempt stopped because SQLite removed its empty WAL and shared-memory cache on closing the Phase 1.6 resume. The database and scientific outputs were unchanged. The two transient files were restored from extant byte-identical sidecars and then protected in the full archive; the repeated check restores only missing transient sidecars from exact archived bytes. Recovery hashes and both failed/successful logs remain available. No changed database or scientific result was silently replaced.

All 200 new LLM calls passed before/after full-GPU placement and token-budget checks. All 234 MiniCheck-T5 pairs used CUDA parameters/buffers and CUDA tensor scoring. Maximum sampled device use was 4.173 GiB on the verified 6 GiB RTX 3050 Laptop GPU. Dependency versions match the checkpoint and pip check passed. Local hardware was rediscovered at closeout and matched the previous GPU UUID. Source archives and SHA inventories capture the final dirty working tree; Git checkpoint alone is insufficient to reproduce it. Clean-host installation and stochastic replication were not executed.

The final deliverable is a negative bounded development study, with E8 retained provisionally and E9 retained as a competing control. Model qualification, independent fixture review, genuine claim/fidelity/answer adjudication, summary annotation interpretation and reliable joint preservation/mitigation remain scientific blockers. No pilot, final or laboratory experiment has started. No further inference is scheduled.

Evidence: phase17/final-tests-v2.xml; dashboard-validation-v3.json; dashboard-historical-validation.json; validation/validation.json; validation/source-sha256.json; execution-progress.json. Read PHASE1_7_VALIDATION_REPORT.md first, then the dedicated failure, summarization, evaluator, feasibility and selective-correction reports.
