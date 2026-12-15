# Research decision and change log

## 2026-12-06: Phase 0 repository and hardware audit

**Status:** completed audit/planning only. Phase 1 pending user approval. No smoke, pilot or final v2 experiment was executed.

**Request and scope:** follow the attached CriticRAG 2.0 upgrade request's explicit Phase 0 gate. Inspect current code/results/documentation/hardware and produce a concrete plan before any core implementation modification.

**Problems established:** separate generation invocations without enforced immutable pairing; discarded original claim ledger; empty-answer path and unmarked no-claim fallback; uncertainty collapsed into UNSUPPORTED; same critic/evaluator Llama model and prompt; sentence extraction with no source offsets; citation overlap proxy; CPU numerical retrieval and missing inference placement policy; incomplete storage/metrics/model/dataset/test infrastructure. Full details, root causes, effects and validation criteria are in PROBLEM_ANALYSIS.md.

**Files created:** `docs/EXISTING_PROJECT_AUDIT.md`, `PROBLEM_ANALYSIS.md`, `IMPLEMENTATION_PLAN.md`, `HARDWARE_INVENTORY.md`, `GPU_SETUP.md`, `RESEARCH_LOG.md`. A temporary inspection script was placed under ignored `.cache/` solely for local audit calculations; it is not an experimental runner or committed application change. Existing files remain unchanged.

**Before/after:** previously no v2 audit/protocol proposal existed. Now measured findings, source-backed issues, historical recomputation, hardware evidence and ordered implementation/approval gates are documented. Runtime behavior is unchanged.

**Scientific motivation:** prevent changes in claim denominators, evaluator dependence, information deletion, missingness and unvalidated citations from being mistaken for causal improvements. Preserve original RAGTruth annotations and FiQA relevance semantics.

**Technical motivation:** qualify real CUDA placement on limited VRAM, keep models/configurations reproducible, consolidate divergent orchestration and make failures/checkpoints durable before expensive inference.

**Alternatives considered:** full rewrite rejected in favor of existing module upgrades; FAISS-GPU is optional rather than a native-Windows prerequisite; distributed execution deferred until one-GPU validation; regeneration separated from primary filtering; global Python used only for read-only diagnostics, not selected as the reproducible project environment. No final model, critic/NLI threshold, statistical margin or dataset selection was silently adopted.

**Validation and actual outcomes:** all 38 Python files parsed; three existing extractor assertions passed; all-unsupported fixture returned an empty string; compound sentence remained one claim; parser accepted SUPPORTED with empty evidence list. Four raw/summary metric comparisons matched exactly. Global PyTorch CUDA calculation succeeded; `.venv` torch import failed. NVIDIA/Ollama/CIM discovery recorded one 6 GiB RTX 3050 Laptop GPU, working CUDA globally, no loaded Ollama model. FiQA archive checksum/counts verified. No real-model inference or costly test was launched.

**Historical evidence interpretation:** six-record totals reproduce 73/39 evaluable claims and 21/4 unsupported claims. Five successful drafts in that pair are identical; the remaining baseline record failed generation. V2 historical five-record drafts also match. This does not validate enforced pairing, original-population preservation, independent judgment, correctness or human agreement. Zero contradicted labels does not prove absence of contradictions. No completed saved answer was empty, despite the reproduced source-code risk.

**Permission handling:** read-only CIM OS/RAM/disk discovery required and received sandbox escalation; no system modification. Git started clean on `main` at `d91d4dd`. `.git` is read-only in the current policy, so development branch creation is deferred to approved Phase 1 with the required filesystem permission; no branch/history operation attempted.

**External verification:** consulted official BEIR/RAGTruth schemas, Ollama GPU/model libraries, PyTorch setup guidance, and candidate model cards. Exact sources are linked in implementation/GPU documents. Candidate availability is distinguished from fit/quality validation. Underlying dataset redistribution terms, immutable revisions and some exact model licenses remain to be captured before experiments.

**Known limitations:** no prior research paper/problem report available; no RAGTruth data or real human annotation files; only local GPU verified, not reported lab fleet; floating historical tags lack recorded full digests; ignored raw files require backup preservation; full pipeline/device/performance qualification not executed.

**Remaining work:** obtain Phase 1 approval; create authorized research branch/environment; implement schemas/storage/GPU controls and qualified models; integrate paired FiQA/RAGTruth pipelines, independent evaluation, metrics, workers and saved-result dashboard; run required offline/integration/GPU checks; execute exactly 10-record smoke and stop for approval. Approved pilot is 50 and final 300 with separate gates. Do not create completed experiment reports or final paper conclusions before actual evidence exists.

## Decision ledger

| ID | Decision | State |
|---|---|---|
| D001 | Preserve existing repository/results and upgrade modules in place | Required by user; Phase 0 respected |
| D002 | Stop before core changes at Phase 0 gate | Required by user; awaiting approval |
| D003 | Immutable shared draft/evidence and permanent claim ledger for E1-E5 | Proposed implementation of requested protocol |
| D004 | Independent reference labels cannot participate in correction | Requested methodological boundary |
| D005 | One-GPU sequential qualification before distribution | Proposed hardware-feasible implementation; model fit untested |
| D006 | Primary selective correction without unrestricted regeneration | Requested methodological boundary |
| D007 | Exact critic/NLI thresholds, span rules, final models and formal margins frozen after pilot | Pending validation and required approval |
| D008 | Historical tests/results are observations, not v2 phase completions | Required evidence distinction |

## 2026-12-06: approved Phase 1 implementation and smoke

**Authorization:** the user approved environment repair, branch creation, implementation and exactly 5 FiQA + 5 RAGTruth smoke IDs. The final human subset was updated to 50 records per dataset. Pilot/final and remote laboratory deployment remain separate gates. D002's Phase 0 stop was superseded by this explicit approval, not bypassed.

**Environment and hardware:** repaired the project `.venv` rather than discarding it; installed torch 2.7.1+cu128 and pinned dependencies. Its synchronized CUDA calculation returned 14.0 on cuda:0. Created `research/criticrag-v2` after the required Git write approval; no commit/history rewrite. No drivers, firewall or other hosts changed. Current host evidence is in results/infrastructure; the exact dependency lock and model/dataset metadata capture installed artifacts. CPU tokenization/preparation/IO/small bookkeeping are documented separately from required CUDA inference/numerical retrieval.

**Core architecture (P0-01–09, P1-12–14):** upgraded existing retrieval modules; introduced gpu policy/lifecycle/telemetry, immutable schemas, source spans, paired branches, semantic extractor, evidence-bound five-state verification, NLI/citation assistance, selective correction and blinded independent reference evaluation. SQLite stages and checksummed events preserve raw attempts before parsing; decisions precede evaluation, and evaluator labels cannot alter them. One full-corpus retrieval and one FiQA draft feed both conditions; original RAGTruth responses/context/spans remain untouched. Tests use counter/spy/fault-injection and analytical expected counts rather than impressive target scores. Files and individual checks are in the resolution matrix.

**Data and provenance (P0-10, P1-11/16):** verified official full FiQA archive/corpus and pinned RAGTruth SHA, joins, split groups and all annotation offsets. Selected reproducible disjoint smoke/pilot/final manifests and final human IDs before outcomes. Only smoke IDs were inferred. Qrels are retrieval references only; no RAGTruth retrieval metric or new-response-to-old-span comparison. Source archives, hashes, environment, config and exact model identities persist per attempt.

**Progressive qualification decisions:** compact Llama 3.2 failed deterministic relation classification; selected the already-installed Llama 3 8B Q4_0 after measured full-GPU qualification. Qwen 3B, Phi 3.5 and Gemma 2 provide separate role families. Do not infer domain validity from their tiny fixtures. Secondary Mistral/large generator were not downloaded as a sweep or declared qualified. Sequential stages fit the one verified 6 GiB GPU; the current 8B critic uses batch 1 and qualified 8192 context. Latest pinned artifact reports and earlier failures remain under results/qualification.

**Failure-driven engineering changes:** initial smoke had byte-bound/context/output/schema/citation errors and missing answer-rubric rationale. R1 saved all drafts but retained citation/budget/source-alignment failures. Model-generated quotations/citation lists proved unreliable; deterministic source IDs now map to exact original offsets and literal citations, while the LLM still performs semantic decomposition. Actual pinned GGUF tokenization plus schema/chat reserve replaced the overly conservative UTF-8 byte bound. Empty/truncated outputs fail explicitly; raw generation survives a crash before draft checkpoint. Each core change created a separate run, with earlier outcomes preserved. R2 explicitly reused compatible r1 drafts/evidence, without a new generation sample. The source-alignment guard was kept; no NLI threshold was tuned to reach a desired result. Sentence anchors are a known coarse span projection, not a claim of minimal span accuracy.

**Auxiliary implementation (P1-15/17/18, P2-19):** added real E0–E6 dispatch/separate E6 executor, fixed null handling/overwrite and import-time inference risks, authenticated lease queue/controller/worker interfaces and Windows scripts, actual-label-only human IO/agreement/adjudication, eleven persisted-data dashboard views and scientific exports. Runtime paired entry points are shared; historical code/results/guide remain explicit history. Full remote research-record execution, E6 live provenance validation, optional PDF portability and actual human evaluation remain partial, as the matrix states. Blank smoke human materials contain 84 claims and 20 opaque answer tasks with full original response/task/evidence and no model verdicts; the coordinator answer key is separate.

**Actual validation:** offline pytest 33 passed/2 opt-in GPU skips, then both explicit CUDA retrieval tests passed; one dependency deprecation warning. Fifteen saved smoke engineering invariants passed, including immutable pairing/offsets/ledgers, nonempty/explicit-abstention answers, complete ten-ID accounting and independent payload isolation. Real resume added no model calls and preserved immutable checkpoints/result/GPU evidence. All eleven dashboard views rendered for All/FiQA/RAGTruth (33 checks) while network access was denied. Dependency checks/source parsing/historical diff evidence are saved in results/infrastructure/validation.json. No full live ablation, secondary inference, real new human labels or remote deployment is counted as passed.

**Observed smoke outcome:** r2 has 4 completed + 1 partial per dataset, no record failures; 84 original claims and 82 valid independent labels. All 203 observed new LLM calls were fully GPU-resident before/after; sampled peak about 5.683 GiB. E5 retains only 4/39 independently supported FiQA claims and 9/31 RAGTruth claims, with two and three explicit abstentions respectively. Primary RAGTruth response detection F1=0.80, character-union F1=0.1426, exact-span overlap zero. General factual answer correctness remains N/A; rubric/citation judgments are automated, uncalibrated context estimates. The lower residual unsupported count is accompanied by severe information loss and cannot establish useful mitigation.

**Research decision:** stop after smoke and report all attempts, invalid labels and remaining limitations. Recommend human review of extraction/NLI/critic/reference disagreements before approving 25+25 pilot scaling. Final sampling IDs are not final inference; final 150+150, formal margins, paper-dependent review and laboratory deployment remain pending. Detailed reports, complete nonignored file inventory and all 19 issue statuses are linked from README.

| ID | Decision | State |
|---|---|---|
| D009 | Project-local CUDA environment and exact artifact/source provenance | Executed and checked locally; clean second-host install unexecuted |
| D010 | Use the same ten IDs for engineering retries and reuse compatible drafts | Executed; no pilot/final records inferred |
| D011 | Replace unreliable source quotation/citation generation with deterministic anchors | Implemented and smoke-validated structurally; human semantic validation pending |
| D012 | Use actual pinned-GGUF token vocabulary budgeting; never crop supplied evidence | Qualified and executed; backend counts checked |
| D013 | Preserve invalid/uncertain labels, failures and supported-information loss | Executed; no relabeling as unsupported truth |
| D014 | Do not scale current low-retention policy directly to pilot | Recommendation from observed smoke; awaiting review/approval |

## Phase 1.5 — completed development investigation

Reconstructed three historical attempts and all84claims; found53primary-supported/NLI-veto losses and4primary/reference disagreements among57supported losses. Preserved all87historical files byte-for-byte. Added independent metric reconstruction, five-state bounded evidence checks, exact-unit CUDA reranking/NLI comparisons, threshold sensitivity, secondary evidence review, qualification notices, extraction guards, source localization and saved-artifact dashboard views.

Executed the authorized same ten-record controls only: E1/E4/E5/E5-A/B/C plus E4-S, sentenceE2/E3 and prompt-onlyE4-P. Full original-task answer scoring produced83distinct-answer calls; combined comparison records760fullyGPU-resident LLM calls. Repeated extraction produced78claims separately; original84IDs remain fixed. Failed fixtures, interrupted exports and localization regressions are disclosed. Two additional reports consolidate model evidence and final conclusions; previous Phase1 prose remains historical.

Selected E4 as a provisional simpler architecture, not a scientifically validated method. Against frozen labels, supported retention is36/39FiQA and30/31RAGTruth; revised RAGTruth residual remains10/42. Reference drift16/84 and critic/evaluator basic negation failures block a strong scientific claim. Newlocalizer rejected; NLI gate/secondary complexity not justified. Actualhumanvalidation pending;84claim/20answer materials audited and future50+50ID-only roster prepared.

Metricv2 explicitly propagates unknown retained references into completeF1, while the immutable inference snapshot and completed resume remain compatible. Final evidence lives in results/development/phase15/comparison-v2 and validation. All100branch representations recompute under both references;43fullsuite tests includingCUDA passed, then9metric regressions passed including the new unknown-retained case. Final fullsuite/dashboard rerun is recorded in the corresponding XML/JSON artifacts. No pilot/final/lab execution was initiated; wait for explicit scaling authorization.

## Phase 1.6 — RAGTruth-exclusive development

Recovered/verifiably checkpointed Phase1.5 at41f4ac7; preserved all historical raw evidence. Froze the official RAGTruth revision and20source-group development manifest with oldfive, three task categories, six generators and clean/bad coverage. Reserved50+300metadata only; no held-out outcomes used for optimization. Removed retrieval improvement and cross-dataset claims from active contribution.

Acquired pinned Qwen3/Gemma3 4B candidates and MiniCheck baseline under strict single6GiBGPU execution. Exact GGUF tokenizer metadata resolves converter compatibility; failures/download/socket retries are logged. Broader authored capability tests show all critical gates fail and structured alignment performs worse. Kept fixed-v2 scores and versioned authored-reference sensitivity; no qualification prompt tuning or favorable-case selection.

Executed separate extraction, fixed common-population E4/E8/E9, independent direct localization and source-preserving E11 correction. Phi/Qwen guard failures remain, two exact-source fallbacks keep every record visible. A no-inference replay routes multi-clause modal scope ambiguity to human review rather than silently rejecting legitimate independent clauses. Automatic support/correction metrics remain unvalidated; original-human spans evaluate only original-response detection. All3task outputs and old/new subsets remain separate.

SelectedE8 as provisional candidate according to the consolidated joint-tradeoff report; no tested verifier is scientifically cleared. Prepared42claim and actual corrected-answer/fidelity forms for two real reviewers, with separate ADMIN keys; actualhumanannotations0. Updated15view observatory retains historical FiQA and reads only saved artifacts. Durable progress/commands/checkpoints/source snapshots support interruption recovery without repeated successful inference. Pilot50/final300/lab remain unexecuted and require explicit future authorization after review.

## Phase 1.6 final engineering closeout

All 55 GPU-enabled tests passed with zero skips/failures/errors; one upstream Starlette/AnyIO deprecation warning remains. Dependency checking found no broken requirements. All 45 saved-data dashboard checks passed across fifteen views and the three task filters; historical dashboard validation separately passed 47 checks. PowerShell reported Streamlit bare-mode warnings as native stderr during dashboard validation; the structured validation artifact records every rendering check as passed.

All 23 final reproducibility checks passed. The 187 historical artifact hashes remain unchanged; all 65 recovered checkpoints and 559 parent raw events match. An actual completed-run resume preserved all 140 stage checksums, 801 raw events, result and telemetry hashes, with no additional inference. All 1,212 recorded LLM calls across the qualification, extraction, controlled comparison, baseline answer scoring and judge probe have full-GPU placement checks. MiniCheck tensor inference is recorded separately and is not included in that LLM-call count. The controlled comparison plus baseline answer scoring accounts for 811 calls. E8 verification took 532.72 call-seconds versus E9's 791.98 on the same twenty records; this excludes stage overhead and is not a generalized speed benchmark.

Human review remains pending: 42 claim items, 80 distinct answer items and 40 extraction-fidelity items, each prepared for two reviewers, with zero real annotations. The answer-judge abstention/incorrect-answer probe exposes unreliable utility ratings; those scores cannot establish success. E8 is a provisional research choice only. No tested instruction contract passes critical qualification. Pilot50, final300 and laboratory execution remain unstarted and unauthorized.

Evidence: results/development/phase16/final-tests.xml, dashboard-final-validation.json, dashboard-historical-validation.json, validation/validation.json and validation/source-sha256.json. The source ZIP captures the dirty working tree, including these final documents. This establishes local checkpoint reproducibility, not clean-host installation or stochastic replication.

## Phase 1.7 — scientific reliability and selective correction

Phase 1.6 source/evidence checkpointed at e721cf1c7367de2e338e3fbd4bfa87e3187097f9. Independently reconstructed principal counts. Audited186 claims/11 spans and27specific provisional source disputes. Found uncertainty-withholding tradeoff, extraction omission masked by broad anchors, erroneous evaluator polarity/reasons, and summary implicit-conversion/rhetorical-source annotation disagreements. Preserved alloldreferences and genuine-human status0.

Executed bounded fresh qualification/evaluator probes and registered E12/E13/E14/E16diagnostics with strict CUDA and transactional reuse. None meets complete joint scientific criteria. Rejected E15integration; retained E8/E9 controls. Updated saved-only observatory, full-population blinded human imports/adjudication with unknown propagation, task/source intervals and reference sensitivity. Pilot/final/lab remain unstarted. Genuine source/fixture/answer adjudication and reliable semantic capability are next dependencies; no indefinite automatic optimization is scheduled.

## Phase 1.7 final engineering closeout

All 82 tests passed with GPU tests enabled and zero skips/failures/errors. This includes 27 Phase 1.7 regressions; one upstream Starlette/AnyIO deprecation warning remains. The last regression exercises the annotation-import workflow on an authored toy source inside the test temporary directory. It creates no annotations or imported-human status in the research population. Actual genuine human annotations remain zero.

All 84 current saved-dashboard checks passed across 16 pages, 13 reliability sections and all three task categories. The 47 historical dashboard checks passed. The first dashboard run's four legacy metadata errors are preserved in dashboard-validation.json; corrected runs are dashboard-validation-v2/v3.json. The actual-import progress display was added and rerendered, so future genuine submissions can expose agreement and reference transitions without altering blank templates.

All 30 reproducibility/integrity checks passed. Actual completed resumes of seven new replay/inference runs added no calls and changed no stage checksums, event payloads, results or telemetry. The completed Phase 1.6 resume also added no inference. All 187 earlier artifacts and 138 Phase 1.6 files match their initial hashes. A full byte archive of the latter is retained in start/phase16-artifacts.zip.

The first integrity attempt stopped because SQLite removed its empty WAL and shared-memory cache on closing the Phase 1.6 resume. The database and scientific outputs were unchanged. The two transient files were restored from extant byte-identical sidecars and then protected in the full archive; the repeated check restores only missing transient sidecars from exact archived bytes. Recovery hashes and both failed/successful logs remain available. No changed database or scientific result was silently replaced.

All 200 new LLM calls passed before/after full-GPU placement and token-budget checks. All 234 MiniCheck-T5 pairs used CUDA parameters/buffers and CUDA tensor scoring. Maximum sampled device use was 4.173 GiB on the verified 6 GiB RTX 3050 Laptop GPU. Dependency versions match the checkpoint and pip check passed. Local hardware was rediscovered at closeout and matched the previous GPU UUID. Source archives and SHA inventories capture the final dirty working tree; Git checkpoint alone is insufficient to reproduce it. Clean-host installation and stochastic replication were not executed.

The final deliverable is a negative bounded development study, with E8 retained provisionally and E9 retained as a competing control. Model qualification, independent fixture review, genuine claim/fidelity/answer adjudication, summary annotation interpretation and reliable joint preservation/mitigation remain scientific blockers. No pilot, final or laboratory experiment has started. No further inference is scheduled.

Evidence: phase17/final-tests-v2.xml; dashboard-validation-v3.json; dashboard-historical-validation.json; validation/validation.json; validation/source-sha256.json; execution-progress.json. Read PHASE1_7_VALIDATION_REPORT.md first, then the dedicated failure, summarization, evaluator, feasibility and selective-correction reports.
