# Experiment log

## 2026-12-06 — Phase 1

- Authorization: implement Phase 1, qualify models and execute exactly five FiQA plus five RAGTruth smoke records. Stop before pilot/final/distributed deployment.
- Historical results preserved in place. The new runs are not repetitions of the six-query historical experiment and do not target its scores.
- Model qualification outputs, including failed attempts, are under `results/qualification/`. They do not count as benchmark records.
- `smoke-20261206-v2`: first ten-ID engineering attempt; all records failed, with partial outputs retained.
- `smoke-20261206-v2r1`: same ten IDs; all drafts saved; remaining failures and partial evaluation retained. Its source archive/configuration identify its protocol.
- `smoke-20261206-v2r2`: same ten IDs, compatible original drafts/evidence explicitly reused from r1; extraction/verification rebuilt under the revised contract. Final status is recorded in SMOKE_TEST_REPORT.md after completion.
- No pilot, final experiment, secondary-model sweep or lab GPU deployment was executed. Human annotations remain pending.
- Final r2 accounting: FiQA 4 completed + 1 partial, RAGTruth 4 completed + 1 partial; zero record failures, 84 original claims, 82 valid independent labels. E5 supported retention 4/39 and 9/31 respectively; no effectiveness claim. All 203 observed r2 LLM calls passed full-residency placement, sampled call maximum 5.683 GiB. Actual resume added no calls and preserved immutable stages/result/telemetry. All 33 dashboard view/dataset render checks passed with network denied. Reports and blank human review materials are saved; stop before pilot.
