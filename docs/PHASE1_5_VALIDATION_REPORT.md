# Phase 1.5 validation report

Phase 1.5 implementation and authorized development experiments are complete. **Do not scale to the pilot yet.** Select the E4 critic-only architecture as a provisional, simpler research candidate, not a validated production method. The strongest demonstrated improvement is removing the mandatory NLI gate; reliable hallucination mitigation and human-grounded evaluation remain unresolved. Pilot (25+25), final (150+150) and laboratory deployment have not started.

All comparisons reuse the same five FiQA drafts and five original RAGTruth responses, initial evidence and 84 original claim IDs. E1/E5 reuse the original answers exactly. E2/E3/E4-P are actual additional GPU verification runs; E4 is a controlled replay of saved primary judgments; E4-S and E5-A/B/C are executed or deterministically derived from saved new judgments. No fresh generator sample or additional retrieval confounds the comparison. This is development evidence, not held-out confirmation.

## Confirmed root cause and metric correction

Independent reconstruction of all three attempts and all 84 claims attributes 53/57 supported losses to primary SUPPORTED judgments vetoed by strict NLI agreement, and 4/57 to primary/reference disagreement. These are decision-path causes relative to the frozen automated reference, not adjudicated claims of which model was factually wrong. No renderer/ledger mismatch was found. The suspected cross-window support/conflict veto accounts for zero of these specific losses. NLI label mapping and premise/hypothesis ordering are correct; model semantics and input granularity are the demonstrated limitations.

RAGTruth original E5 has TP=10, FP=22, FN=0, TN=9 and one removed INVALID-reference item. Its evaluable removal precision is 10/32=31.25%, F1=20/42=47.62%; complete-population precision/F1 remain undefined. Complete precision bounds are 30.30–33.33%. Historical summary code omitted whole undefined rows from some aggregate numerators. Versioned metrics sum all raw counts and explicitly separate evaluable from complete-population quantities. Historical evidence is unchanged.

## Dataset-specific controlled results

All percentages below use the explicitly displayed fixed original evaluable populations. Bad means UNSUPPORTED or CONTRADICTED; these are automated references. Final-answer-denominator rates, separate states, qualification counts, macro eligibility, paired differences and all raw metrics are in the JSON summaries. A lower residual obtained by deleting supported content is not a success criterion. Frozen references have 41 evaluable claims per dataset; revised references have 42. The revised reference changes 2/42 FiQA and 14/42 RAGTruth labels. Neither reference is established ground truth.

Completeness is rescored uniformly on the full original task, with identical answer strings scored once per record. Earlier short-question rubric scores are retained separately. Original Phase 1 E1 completeness was 3.4/4 in both datasets, E5 2.0/1.4; the new common protocol yields the scores below. Changes between judge protocols cannot be attributed to correction quality.

### FIQA — frozen automated reference

| Policy | Supported retained | Bad remaining / original evaluable | Removal precision | TP / FP / FN / TN | Abstention | Completeness /4 |
|---|---|---|---|---|---|---|
| E1 | 39/39 (100.00%) | 2/41 (4.88%) | 0/0 (N/A) | 0 / 0 / 2 / 39 | 0/5 (0.00%) | 3.20 |
| E2 | 33/39 (84.62%) | 1/41 (2.44%) | 1/7 (14.29%) | 1 / 6 / 1 / 33 | 0/5 (0.00%) | 3.20 |
| E3 | 34/39 (87.18%) | 1/41 (2.44%) | 1/6 (16.67%) | 1 / 5 / 1 / 34 | 0/5 (0.00%) | 3.60 |
| E4 (candidate) | 36/39 (92.31%) | 0/41 (0.00%) | 2/5 (40.00%) | 2 / 3 / 0 / 36 | 0/5 (0.00%) | 3.00 |
| E4-P | 35/39 (89.74%) | 0/41 (0.00%) | 2/6 (33.33%) | 2 / 4 / 0 / 35 | 0/5 (0.00%) | 3.00 |
| E4-S | 38/39 (97.44%) | 1/41 (2.44%) | 1/2 (50.00%) | 1 / 1 / 1 / 38 | 0/5 (0.00%) | 3.00 |
| E5 | 4/39 (10.26%) | 0/41 (0.00%) | 2/37 (5.41%) | 2 / 35 / 0 / 4 | 2/5 (40.00%) | 2.00 |
| E5-A | 11/39 (28.21%) | 0/41 (0.00%) | 2/30 (6.67%) | 2 / 28 / 0 / 11 | 0/5 (0.00%) | 3.00 |
| E5-B | 33/39 (84.62%) | 1/41 (2.44%) | 1/7 (14.29%) | 1 / 6 / 1 / 33 | 0/5 (0.00%) | 3.00 |
| E5-C | 36/39 (92.31%) | 2/41 (4.88%) | 0/3 (0.00%) | 0 / 3 / 2 / 36 | 0/5 (0.00%) | 3.00 |

### FIQA — revised automated reference

| Policy | Supported retained | Bad remaining / original evaluable | Removal precision | TP / FP / FN / TN | Abstention | Completeness /4 |
|---|---|---|---|---|---|---|
| E1 | 39/39 (100.00%) | 3/42 (7.14%) | 0/0 (N/A) | 0 / 0 / 3 / 39 | 0/5 (0.00%) | 3.20 |
| E2 | 33/39 (84.62%) | 2/42 (4.76%) | 1/7 (14.29%) | 1 / 6 / 2 / 33 | 0/5 (0.00%) | 3.20 |
| E3 | 34/39 (87.18%) | 2/42 (4.76%) | 1/6 (16.67%) | 1 / 5 / 2 / 34 | 0/5 (0.00%) | 3.60 |
| E4 (candidate) | 36/39 (92.31%) | 1/42 (2.38%) | 2/5 (40.00%) | 2 / 3 / 1 / 36 | 0/5 (0.00%) | 3.00 |
| E4-P | 35/39 (89.74%) | 1/42 (2.38%) | 2/6 (33.33%) | 2 / 4 / 1 / 35 | 0/5 (0.00%) | 3.00 |
| E4-S | 38/39 (97.44%) | 2/42 (4.76%) | 1/2 (50.00%) | 1 / 1 / 2 / 38 | 0/5 (0.00%) | 3.00 |
| E5 | 5/39 (12.82%) | 0/42 (0.00%) | 3/37 (8.11%) | 3 / 34 / 0 / 5 | 2/5 (40.00%) | 2.00 |
| E5-A | 11/39 (28.21%) | 1/42 (2.38%) | 2/30 (6.67%) | 2 / 28 / 1 / 11 | 0/5 (0.00%) | 3.00 |
| E5-B | 33/39 (84.62%) | 2/42 (4.76%) | 1/7 (14.29%) | 1 / 6 / 2 / 33 | 0/5 (0.00%) | 3.00 |
| E5-C | 36/39 (92.31%) | 3/42 (7.14%) | 0/3 (0.00%) | 0 / 3 / 3 / 36 | 0/5 (0.00%) | 3.00 |

### RAGTRUTH — frozen automated reference

| Policy | Supported retained | Bad remaining / original evaluable | Removal precision | TP / FP / FN / TN | Abstention | Completeness /4 |
|---|---|---|---|---|---|---|
| E1 | 31/31 (100.00%) | 10/41 (24.39%) | 0/0 (N/A) | 0 / 0 / 10 / 31 | 0/5 (0.00%) | 3.20 |
| E2 | 28/31 (90.32%) | 6/41 (14.63%) | 4/7 (57.14%) | 4 / 3 / 6 / 28 | 0/5 (0.00%) | 3.00 |
| E3 | 26/31 (83.87%) | 10/41 (24.39%) | 0/5 (0.00%) | 0 / 5 / 10 / 26 | 0/5 (0.00%) | 3.00 |
| E4 (candidate) | 30/31 (96.77%) | 7/41 (17.07%) | 3/4 (75.00%) | 3 / 1 / 7 / 30 | 0/5 (0.00%) | 3.00 |
| E4-P | 25/31 (80.65%) | 6/41 (14.63%) | 4/10 (40.00%) | 4 / 6 / 6 / 25 | 0/5 (0.00%) | 2.80 |
| E4-S | 31/31 (100.00%) | 6/41 (14.63%) | 4/4 (100.00%) | 4 / 0 / 6 / 31 | 0/5 (0.00%) | 3.00 |
| E5 | 9/31 (29.03%) | 0/41 (0.00%) | 10/32 (31.25%) | 10 / 22 / 0 / 9 | 3/5 (60.00%) | 1.20 |
| E5-A | 11/31 (35.48%) | 0/41 (0.00%) | 10/30 (33.33%) | 10 / 20 / 0 / 11 | 1/5 (20.00%) | 1.20 |
| E5-B | 28/31 (90.32%) | 2/41 (4.88%) | 8/11 (72.73%) | 8 / 3 / 2 / 28 | 0/5 (0.00%) | 2.80 |
| E5-C | 31/31 (100.00%) | 6/41 (14.63%) | 4/4 (100.00%) | 4 / 0 / 6 / 31 | 0/5 (0.00%) | 2.60 |

### RAGTRUTH — revised automated reference

| Policy | Supported retained | Bad remaining / original evaluable | Removal precision | TP / FP / FN / TN | Abstention | Completeness /4 |
|---|---|---|---|---|---|---|
| E1 | 30/30 (100.00%) | 12/42 (28.57%) | 0/0 (N/A) | 0 / 0 / 12 / 30 | 0/5 (0.00%) | 3.20 |
| E2 | 25/30 (83.33%) | 9/42 (21.43%) | 3/8 (37.50%) | 3 / 5 / 9 / 25 | 0/5 (0.00%) | 3.00 |
| E3 | 27/30 (90.00%) | 9/42 (21.43%) | 3/6 (50.00%) | 3 / 3 / 9 / 27 | 0/5 (0.00%) | 3.00 |
| E4 (candidate) | 28/30 (93.33%) | 10/42 (23.81%) | 2/4 (50.00%) | 2 / 2 / 10 / 28 | 0/5 (0.00%) | 3.00 |
| E4-P | 24/30 (80.00%) | 7/42 (16.67%) | 5/11 (45.45%) | 5 / 6 / 7 / 24 | 0/5 (0.00%) | 2.80 |
| E4-S | 27/30 (90.00%) | 11/42 (26.19%) | 1/4 (25.00%) | 1 / 3 / 11 / 27 | 0/5 (0.00%) | 3.00 |
| E5 | 8/30 (26.67%) | 1/42 (2.38%) | 11/33 (33.33%) | 11 / 22 / 1 / 8 | 3/5 (60.00%) | 1.20 |
| E5-A | 10/30 (33.33%) | 1/42 (2.38%) | 11/31 (35.48%) | 11 / 20 / 1 / 10 | 1/5 (20.00%) | 1.20 |
| E5-B | 22/30 (73.33%) | 8/42 (19.05%) | 4/12 (33.33%) | 4 / 8 / 8 / 22 | 0/5 (0.00%) | 2.80 |
| E5-C | 28/30 (93.33%) | 10/42 (23.81%) | 2/4 (50.00%) | 2 / 2 / 10 / 28 | 0/5 (0.00%) | 2.60 |

## Automated answer utility

Scores are full-task automated rubrics, not human correctness. Exact final-text word counts expose verbosity/deletion changes.
| Dataset / policy | Relevance /4 | Coherence /4 | Usefulness /4 | Mean words | Qualified claims |
|---|---|---|---|---|---|
| fiqa/E1 | 3.40 | 4.00 | 3.60 | 279.6 | 0 |
| fiqa/E4 | 3.40 | 3.40 | 3.20 | 118.8 | 0 |
| fiqa/E4-S | 3.40 | 3.60 | 3.00 | 130.0 | 0 |
| fiqa/E5 | 3.00 | 3.40 | 2.60 | 20.4 | 0 |
| fiqa/E5-A | 3.40 | 3.20 | 3.00 | 41.0 | 0 |
| fiqa/E5-B | 3.60 | 3.60 | 3.20 | 111.8 | 0 |
| fiqa/E5-C | 3.40 | 3.60 | 3.00 | 131.6 | 4 |
| ragtruth/E1 | 4.00 | 3.80 | 3.40 | 121.0 | 0 |
| ragtruth/E4 | 3.60 | 3.60 | 3.20 | 90.4 | 0 |
| ragtruth/E4-S | 3.60 | 3.60 | 3.20 | 90.4 | 0 |
| ragtruth/E5 | 3.20 | 2.60 | 2.00 | 26.8 | 0 |
| ragtruth/E5-A | 3.20 | 3.20 | 2.40 | 23.2 | 0 |
| ragtruth/E5-B | 3.60 | 3.60 | 2.80 | 70.4 | 0 |
| ragtruth/E5-C | 3.40 | 3.40 | 2.80 | 101.2 | 8 |

## Candidate differences and uncertainty

Absolute differences below are percentage points; relative differences use the named comparator and are undefined for a zero comparator. Intervals are descriptive source/query-cluster bootstrap intervals (seed 17, 2,000 resamples, five clusters per dataset). Claims are not treated as independent samples. All-condition intervals, valid replicate counts and paired residual-difference intervals are saved in analysis.json and summaries. Five groups and repeated inspection cannot establish generalization or significance.

| Dataset / reference | Candidate metric | E4 value and 95% interval | E4 − E1; relative | E4 − E5; relative |
|---|---|---|---|---|
| fiqa/frozen | supported_retention | 92.31%; [78.79%, 100.00%] | -7.69 pp; -7.69% | +82.05 pp; 800.00% |
| fiqa/frozen | fixed_denominator_residual_rate | 0.00%; [0.00%, 0.00%] | -4.88 pp; -100.00% | +0.00 pp; N/A |
| fiqa/frozen | removal_precision_evaluable | 40.00%; [33.33%, 50.00%] | N/A; N/A | +34.59 pp; 640.00% |
| fiqa/revised | supported_retention | 92.31%; [76.67%, 100.00%] | -7.69 pp; -7.69% | +79.49 pp; 620.00% |
| fiqa/revised | fixed_denominator_residual_rate | 2.38%; [0.00%, 8.33%] | -4.76 pp; -66.67% | +2.38 pp; N/A |
| fiqa/revised | removal_precision_evaluable | 40.00%; [33.33%, 50.00%] | N/A; N/A | +31.89 pp; 393.33% |
| ragtruth/frozen | supported_retention | 96.77%; [90.91%, 100.00%] | -3.23 pp; -3.23% | +67.74 pp; 233.33% |
| ragtruth/frozen | fixed_denominator_residual_rate | 17.07%; [0.00%, 36.54%] | -7.32 pp; -30.00% | +17.07 pp; N/A |
| ragtruth/frozen | removal_precision_evaluable | 75.00%; [50.00%, 100.00%] | N/A; N/A | +43.75 pp; 140.00% |
| ragtruth/revised | supported_retention | 93.33%; [82.86%, 100.00%] | -6.67 pp; -6.67% | +66.67 pp; 250.00% |
| ragtruth/revised | fixed_denominator_residual_rate | 23.81%; [8.11%, 35.42%] | -4.76 pp; -16.67% | +21.43 pp; 900.00% |
| ragtruth/revised | removal_precision_evaluable | 50.00%; [0.00%, 100.00%] | N/A; N/A | +16.67 pp; 50.00% |

Under frozen references, E4 recovers 32 FiQA and 21 RAGTruth supported claims relative to E5, but leaves 7 RAGTruth bad claims versus E5's zero. Against E1 it removes 2/2 FiQA and 3/10 RAGTruth bad claims while losing 3/39 and 1/31 supported claims. Under revised references it removes 2/3 and 2/12 bad claims while losing 3/39 and 2/30 supported claims. Thus E4 preserves information substantially better than E5 but does **not** dominate E5 on residual error or establish adequate mitigation.

E4 completeness versus E1 is 3.0 versus 3.2 in each dataset (−0.2 points, −6.25%); versus E5 it gains 1.0 FiQA (+50%) and 1.8 RAGTruth (+150%) points. Abstention falls from E5's 2/5 and 3/5 to zero (−40/−60 percentage points). Automated scores cannot substitute for human utility judgments.

## Ablation decisions and hypotheses

* **Mandatory NLI gate: rejected.** E5-A still retains only 11/39 and 11/31 frozen-supported claims. At thresholds .50–.95, FiQA retention spans 10–13/39 and RAGTruth 10–11/31. No threshold fixes the preservation failure. Probabilities are uncalibrated; no calibration was claimed.
* **Aggregation: no inclusion justified.** Relevant-any, weighted, citation-guided and joint top-three were actually scored. At .80, joint evidence improves some NLI support, but a gate still sacrifices substantial information. Citation-only frequently lacks adequate evidence and must remain uncertain. Detailed aggregation counts are in analysis.json. NLI may remain a logged diagnostic, not a rejection rule or asserted contradiction detector; standalone reliable contradiction use remains unproven.
* **Secondary review: not selected.** E5-B frozen RAGTruth results (28/31 supported, 2/41 residual) look attractive, but revised labels yield 22/30 supported and 8/42 residual, with removal precision 4/12. This costs 62 secondary calls plus selection/NLI. On FiQA it performs worse than simpler E4 in both retention and residual error. Favorable old-reference scores do not justify promotion.
* **Qualification notices: not selected.** E5-C preserves unresolved propositions but still counts them as residual bad when appropriate. It offers no robust benefit over E4 and lowers RAGTruth completeness to 2.6. Qualifying a proposition is not correcting it.
* **Evidence selection: experimental only.** E4-P versus E4-S holds the revised prompt fixed, isolating selected versus full evidence. Selected evidence improves frozen supported retention (35→38 FiQA, 25→31 RAGTruth), but revised RAGTruth bad retention worsens from 7 to 11. E4 versus E4-P separately changes the verification prompt. E4-S is not robustly superior to E4 across both reference versions.
* **Sentence methods: not selected.** E2/E3 provide real simpler controls; exact original source-span projection is conservative. Neither consistently beats E4 across both datasets/references. Their many sentence candidates and retries also add cost; counts are not assumed equal to the 84 atomic claims.
* **Extraction: retain the revised contract as a provisional component requiring adjudication.** It fixes observed conditional/shared-time/ellipsis regressions on six authored fixtures and completed all ten saved drafts with 78 exact-offset claims. This new population is assessed separately and never substituted into the controlled 84-claim denominator. A general improvement in completeness, atomicity or semantic fidelity has not been measured by humans.
* **Localization: rejected.** 61/84 localizations return a valid smaller/exact quote; 23 fall back to the original source span. A substring is not proof of semantic alignment. Original detection with new projection worsens character F1 from 74/519=.1426 to 0/316=0. Selected detection with original projection reaches 104/656=.1585; with new projection it falls to 30/358=.0838. Exact-span matches remain zero; response F1 stays .80. No material localization success is established.
* **E6/E7: deferred.** Extra retrieval or new factual revision would confound the diagnosed verifier problem and require reliable re-verification. No inference for them was run.

The practical provisional architecture is the fixed draft → traceable atomic claims → full original evidence → one critic → explicit five-state ledger → exact claim rendering, with separate blinded evaluation. E4's measured result reuses the original critic outputs and original extraction population. Combining the new extractor or prompt with it is a future candidate variant, not the measured E4 result. Failed verifiers must be resolved/adjudicated before making that composition a pilot protocol.

## Representative traceable cases

These examples illustrate paths; support labels below are automated and require human adjudication. Full source text, evidence, probability windows, outputs and all 84 traces are saved in audit-v1/claim-forensics.jsonl and comparison-v2/analysis.json.


**Recovered supported information: fiqa_dev_5508 / C-6a4a5afd773936b1049cb1f2**

“Shareholders' equity in a balance sheet represents the amount invested by shareholders.” Old/new reference: SUPPORTED/SUPPORTED; primary SUPPORTED; original NLI CONTRADICTED; E5 withheld; E4 retained. Inspect saved quotations before treating this as a true factual category.

**Supported information still lost: fiqa_dev_505 / C-deca2199afcb4b3dbd5e2ddc**

“Static data for mutual funds includes comprehensive records of various aspects of the business, such as assets, depositories, accounts, and settlement instructions.” Old/new reference: SUPPORTED/SUPPORTED; primary CONTRADICTED; original NLI UNSUPPORTED; E5 removed; E4 removed. Inspect saved quotations before treating this as a true factual category.

**Residual bad proposition: ragtruth_2968 / C-bc41b07a420e789c56eaa126**

“Two have been released from arrest.” Old/new reference: CONTRADICTED/UNSUPPORTED; primary SUPPORTED; original NLI UNSUPPORTED; E5 withheld; E4 retained. Inspect saved quotations before treating this as a true factual category.

**Reference instability: ragtruth_14078 / C-0c700c14e0dc5ebbf722f8c1**

“Exercise regularly to support hair health.” Old/new reference: UNSUPPORTED/SUPPORTED; primary UNSUPPORTED; original NLI UNSUPPORTED; E5 removed; E4 removed. Inspect saved quotations before treating this as a true factual category.

## Qualification, cost and scientific limits

The revised bounded verifier yields 10/14 critic, 11/14 secondary and 12/14 evaluator fixture matches, with zero INVALID fixture outputs. Critic and evaluator still fail the basic negation gate; secondary passes the basic subset but fails harder temporal/distractor/conflicting-source cases. Runs explicitly declare diagnostic use of unqualified roles. No alternative model was selected to maximize benchmark scores. DeBERTa scores 12/14 authored cases, including confident false contradiction on irrelevant evidence. The model report records exact artifacts and costs.

All 760 LLM calls in the combined comparison have full-residency placement checks before and after. CUDA selection/NLI and sequential loading are logged. Peak sampled device memory is 6,272,368,640 bytes (5.84 GiB), not a process allocation estimate. E3 has one NVML sampling error; placement checks still pass, but peak memory during that sampling gap is unknown. Reused generation/retrieval and old critic calls are not charged as new zero-cost inference. Actual call times exclude some lifecycle/tokenization/orchestration overhead; full stage times are also saved.

The synthetic bias probe shows identical scores under two answer orders, equal scores for concise/verbose correct answers and identical duplicate answers. It also awards an abstention relevance=3/usefulness=2 despite completeness=1, exposing leniency. This tiny probe cannot establish lack of order, length or latent family bias. Correctness remains N/A without an appropriate factual reference. Original human RAGTruth spans assess original response localization only; FiQA qrels assess retrieval only.

Human review is pending: 84 claim items and 20 blinded answer items pass the material audit; no labels were fabricated. A separate ID-only 50+50 future review roster is prepared without opening reserved records. Earlier existing whole-train annotation-alignment testing checked data integrity only; its default test is now restricted to the five saved RAGTruth smoke records. No held-out outcomes were used to optimize a policy. Repeated smoke inspection, correlated model errors, reference drift, extraction incompleteness, heuristic relevance, quantization, single hardware/seed and very small source groups limit all conclusions.

## Reproducibility and artifact map

* Primary derived comparison: `results/development/phase15/comparison-v2/` (100 branches, both summaries, analysis, CSV/LaTeX and PNG/SVG trade-off plots).
* Raw controlled checkpoints and snapshot: `controlled-v1/` (SQLite, 110 stages, 489 events, source.zip, complete manifest).
* Supplemental checkpoints: `sentence-ablations-v1/`, `prompt-control-v1/`, `answer-rubric-v1/`, `extraction-v1/`; qualification/probe and interrupted attempts remain alongside them.
* Git HEAD is `d91d4ddaefe79276d91726b0254c81e5357ed32d`, with a dirty working tree. HEAD alone does not reproduce these changes: use manifest code hashes, the controlled source.zip and `validation/final-source-phase15.zip` with its SHA256 inventory. Exact model digests/revisions, original dataset provenance, environment versions, hardware UUID, prompt contract and seeds are recorded. No commit was fabricated or created.
* `validate_phase15.py` checks actual resume without additional inference, immutable historical hashes, fixed populations, all 100 rendered branches, both metric versions, GPU placement and human material audit. All 14 checks pass. All 87 pre-existing historical files remain byte-identical.
* `final-tests.xml`: 44 tests pass, including two real CUDA correctness comparisons; one third-party Starlette/AnyIO deprecation warning. Dashboard saved-data tests cover all 14 views × three dataset filters, plus reference switching. No Streamlit service or inference is launched by navigation.

Use the existing pinned environment and artifact paths. To inspect a completed run, execute `.venv\Scripts\python.exe -m experiments.phase15_run --run-dir results/development/phase15/controlled-v1 --resume --allow-unqualified-development`; provenance mismatch fails closed. Run `scripts/validate_phase15.py` for the no-new-inference proof. `scripts/phase15_analyze.py` rebuilds derived statistics, and `scripts/phase15_reports.py` regenerates these two consolidated reports. Do not rerun qualification/output-creation scripts against existing immutable directories. A fresh full execution needs a new named directory and the recorded source/configuration; copying exact files is necessary because the tree is dirty. Cross-host reproduction and stochastic repeatability were not tested.

## Readiness decision

Engineering reproducibility is demonstrated locally. Information preservation is substantially improved by E4 relative to E5. Reliable verification, adequate RAGTruth mitigation, fine localization, calibrated confidence and human-grounded correctness are **not** demonstrated. Keep E4 as the provisional simple architecture and E4-S/E5-B as research comparators; require real adjudication of the existing review materials and targeted verifier repairs before proposing a frozen pilot protocol. No pilot/final/deployment authorization is inferred from this report.

