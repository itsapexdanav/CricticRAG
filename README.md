<!-- final-submission -->
# Final exploratory submission

The final authorized evaluation and consolidation are complete. Open [the simple methodology/metrics PDF](docs/FINAL_METHOD_AND_METRICS.pdf), [reproducibility record](docs/FINAL_REPRODUCIBILITY.md), or the clean project at [submission/CriticRAG](submission/CriticRAG/README.md). The submission ZIP is submission_dist/CriticRAG_Submission.zip; recovery/historical archives remain outside it. Frozen E8 is primary, E9 competing; scientific readiness remains unmet and genuine new human adjudication is pending. Laboratory deployment remains unauthorized.

The phase reports and older authorization statements below are historical; the final submission request authorized the completed exploratory pilot/held-out evaluations.
<!-- /final-submission -->

<!-- phase17 -->
Active research: **Phase1.7 completed development; scientific readiness unmet.** [Consolidated report](docs/PHASE1_7_VALIDATION_REPORT.md), [methodology](docs/METHODOLOGY_V4.md), [research plan](docs/PHASE1_7_RESEARCH_PLAN.md). E8provisional/E9competing controls; no pilot/final/laboratory execution. Saved dashboard: `.venv\Scripts\python.exe -m streamlit run dashboard/app.py`, select phase17-comparison-v1. Genuine human review remains pending.
<!-- /phase17 -->

> Active research: Phase1.6, RAGTruth-only. See docs/RAGTRUTH_EXPERIMENTAL_PROTOCOL.md. Pilot/final experiments are not authorized. Earlier FiQA plans below are historical.

﻿# CriticRAG 2.0

Research software for paired post-generation verification, selective correction, information preservation and evidence attribution. Phase 1 implements the revised pipeline; the ten-record smoke is engineering validation, not proof of research effectiveness. Pilot/final experiments remain approval-gated.

Start with [Phase 1 report](docs/PHASE1_IMPLEMENTATION_REPORT.md), [smoke report](docs/SMOKE_TEST_REPORT.md), [reproduction commands](docs/REPRODUCIBILITY.md), [methodology](docs/METHODOLOGY.md) and the [19-issue resolution matrix](docs/ISSUE_RESOLUTION_MATRIX.md). Reports distinguish actual results from pending validation.

## Environment

Validated: Windows/Python 3.11.9, RTX 3050 Laptop 6 GiB, project torch 2.7.1+cu128. Global Python is not the research environment.

```powershell
.\scripts\setup_environment.ps1
.\.venv\Scripts\python.exe -m pip install -r requirements-v2.lock.txt
.\.venv\Scripts\python.exe -m pip check
.\scripts\check_gpu.ps1 -Output results/infrastructure/my-host.json
```

This does not install drivers, alter firewall settings or expose services. Tokenization, storage and small bookkeeping remain on CPU; all model inference and heavy retrieval use explicit CUDA, with no silent CPU fallback/offload.

## Data and model preparation

Follow [REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md) for official pinned dataset/model acquisition and qualification. FiQA uses the full corpus and qrels for retrieval only. RAGTruth uses original responses/context and original annotated spans, never newly generated answers against old labels.

Current roles: Qwen 3B generation, Phi 3.5 extraction, Llama 3 8B criticism and Gemma 2 independent evaluation. Exact artifacts are recorded under `configs/model_artifacts/`. Larger/secondary candidates are not automatically downloaded. Runtime token budgeting reads the actual GGUF vocabulary; model tensors are never evaluated on CPU.

```powershell
.\.venv\Scripts\python.exe scripts/prepare_datasets.py --revision c103204b9ce28d6bbad859304bf30de72b8ed8fe
.\.venv\Scripts\python.exe -m experiments.sampling
```

The final human-review subset is 50 FiQA plus 50 RAGTruth records, preselected in the manifest. Actual additional human judgments are pending.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
$env:CRITICRAG_TEST_GPU = '1'
.\.venv\Scripts\python.exe -m pytest tests/test_gpu_retrieval.py -q
```

Default collection does not start live LLM inference. Real model qualification is an explicit separate command; failed qualification attempts remain saved.

## Paired experiments

```powershell
.\.venv\Scripts\python.exe -u -m experiments.run_paired --config configs/smoke-v2.yaml --run-dir results/smoke/paired/my-new-run
.\.venv\Scripts\python.exe -u -m experiments.run_paired --config configs/smoke-v2.yaml --run-dir results/smoke/paired/my-new-run --resume
```

Choose a new run path. Each run stores its configuration, models, source archive/hashes, dataset manifest, environment, raw model events, immutable drafts, all original claims, correction decisions, evaluation, failures and GPU evidence. Resume rejects incompatible code/configuration/dependencies/backend changes. Compatible existing drafts can be reused explicitly with `--reuse-run PATH --reuse-drafts-only`; verification is rebuilt without generating new answers.

E1 and E5 share one draft and initial evidence. Final rates are accompanied by fixed-denominator residuals, supported-information retention, abstention, technical failures and coverage. Independent evaluation cannot change saved correction decisions. Additional retrieval is a separate E6 executor. Human annotations, correctness references and final statistical claims are never invented.

`experiments.run_rag` and `experiments.run_critic` route to the paired runner. The old unpaired command requires explicit `run_rag --historical ...` and is not the current primary experiment. `configs/models.yaml` and the old registry preserve historical settings; v2 uses the smoke configuration and artifact metadata.

## Dashboard

```powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

Open http://127.0.0.1:8501. Eleven views cover overview, queries, evidence, claims, citations, models, ablations, errors, GPU telemetry, human evaluation and export. It reads saved results only; unavailable data is N/A. Historical results and interrupted runs remain explorable. Navigation does not trigger inference.

## Research status

See [EXPERIMENT_LOG.md](docs/EXPERIMENT_LOG.md), [ERROR_ANALYSIS.md](docs/ERROR_ANALYSIS.md) and [RESEARCH_LOG.md](docs/RESEARCH_LOG.md). Implementation success is separate from scientific effectiveness. NLI thresholds and automated judges require calibration/human validation; withheld claims count as information loss. No automatic pilot, final experiment or lab GPU deployment is authorized.

The original [project guide](docs/project_guide.md) and [PDF](docs/CriticRAG_Project_Guide.pdf) are preserved historical documentation from October 2026. Their old commands/status descriptions do not define the v2 protocol.

## Phase 1.5 review

Development investigation completed on the same ten smoke records. **Pilot is not started and is not recommended yet.** E4 (critic-only, no mandatory NLI) is the provisional simpler candidate; human validation and verifier reliability remain unresolved.

- [Final numerical results, candidate decision and limitations](docs/PHASE1_5_VALIDATION_REPORT.md)
- [Root causes](docs/SCIENTIFIC_ROOT_CAUSE_ANALYSIS.md), [methodology](docs/METHODOLOGY_V2.md), [model qualification and GPU costs](docs/MODEL_AND_VERIFICATION_VALIDATION.md)
- [Experiment ledger](docs/EXPERIMENT_LEDGER.md), [metric definitions](docs/METRIC_DEFINITIONS_AND_VALIDATION.md), [human protocol](docs/HUMAN_ANNOTATION_PROTOCOL.md), [research log](docs/RESEARCH_LOG.md)
- Saved comparison: `results/development/phase15/comparison-v2/`; reproducibility evidence/source archive: `results/development/phase15/validation/`.

The dashboard now includes14saved-data views and both frozen/revised automated references. Select `comparison-v2` for the final version; prior runs remain available. No dashboard navigation launches inference. All historical smoke evidence remains unchanged.

## Phase 1.6 — active RAGTruth-only research

Working title: **CriticRAG: Evidence-Grounded Atomic Claim Verification for Information-Preserving Hallucination Mitigation**. FiQA remains historical. No retrieval-improvement or cross-dataset contribution is claimed.

Twenty fixed RAGTruth source groups were used for controlled development across QA/Data2txt/Summary. Candidate:E8, provisional. **Pilot is not started; critical verifier qualification and real human validation remain unresolved.**

- [Consolidated Phase1.6 results, comparisons and readiness](docs/PHASE1_6_VALIDATION_REPORT.md)
- [RAGTruth protocol](docs/RAGTRUTH_EXPERIMENTAL_PROTOCOL.md), [capability benchmark](docs/VERIFIER_CAPABILITY_BENCHMARK.md), [localization](docs/HALLUCINATION_LOCALIZATION_ANALYSIS.md), [methodologyV3](docs/METHODOLOGY_V3.md)
- Artifacts:`results/development/phase16/comparison-v1/`; progress:`results/development/phase16/progress.json` and`execution-progress.json`; exact source/test/resume evidence:`results/development/phase16/validation/`.
- Run dashboard:`.venv\Scripts\python.exe -m streamlit run dashboard/app.py`; select`phase16-comparison-v1`. Historical FiQA/RAGTruth remain accessible; navigation never runs inference.
- Human action: two independent reviewers complete blank claim/answer/fidelity forms, then adjudicate disagreements using evidence; see[annotation protocol](docs/HUMAN_ANNOTATION_PROTOCOL.md). No artificial human labels are present.

To recover an interruption, run`scripts/phase16_progress.py` and inspect current logs before resuming`scripts/phase16_execute.py`. Successful steps and immutable per-call checkpoints are reused. Do not rerun directory-creating sampling/report aggregation scripts over existing immutable artifacts. The metadata reservations for50pilot/300finalresponses do not authorize inference.
