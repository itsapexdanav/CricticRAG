# CriticRAG

CriticRAG is an exploratory research project on evidence-grounded, atomic claim verification for hallucination mitigation. It studies a practical trade-off: removing unsupported content can reduce residual errors, but overly cautious verification can also remove supported information. We therefore report mitigation and information preservation together.

The final exploratory evaluation compares a frozen ordinary verifier (E8), a structured verifier (E9), and an adapted MiniCheck-Flan-T5-Large grounding baseline. It uses original RAGTruth responses for detection, localization, and correction experiments, and supplied claims from LLM-AggreFact for direct verification. No new answers are generated in the correction evaluation, and no external retrieval is added. This work does not claim a new RAG architecture or superiority over published methods.

> **Research status:** exploratory results only. Scientific readiness was not established, a pilot is not recommended, and new independent human adjudication is still pending. Automated correction-reference metrics below are diagnostics, not human-validated factual-correction scores.

## Main findings

- On the 100-response RAGTruth held-out sample, E9 retained more claims marked supported by the automated reference than E8 (94.06% vs. 87.50%) and had higher evaluable removal F1 (47.62% vs. 37.16%). E9 also had higher original-human character F1 (33.71% vs. 27.07%). These are distinct measures and do not establish that E9 is universally better.
- On the sampled LLM-AggreFact test set, MiniCheck had 78.67% full accuracy, compared with 55.67% for E8 and 51.33% for E9. The verifier methods abstained or returned invalid outputs on some items; full accuracy counts those as unsuccessful.
- Preservation remains a central limitation. E8’s held-out supported retention was 87.50%; E9’s was 94.06%. The evaluated correction references are automated and have known reliability concerns.
- New project-reviewer annotations and adjudications: **0**. Original RAGTruth human spans are used only to assess detection/localization on original responses, not to judge normalized claims or corrected text.

## Method at a glance

For RAGTruth, the pipeline takes the original response and its complete source, extracts propositions while preserving qualifiers, associates propositions with exact source text, applies a frozen verifier, records correction decisions, and evaluates the resulting answer representation. Existing RAGTruth spans remain attached only to the original response. No human labels are supplied to extraction, verification, or correction.

E8 uses ordinary Qwen3-4B-Instruct-2507 Q4_K_M verification. E9 uses the same model with structured component alignment. Both use SUPPORTED, UNSUPPORTED, CONTRADICTED, UNCERTAIN, and INVALID verdicts. The correction policy retains SUPPORTED propositions and removes or withholds other propositions; an answer with no retained proposition is explicitly abstained. MiniCheck-Flan-T5-Large is an adapted binary grounding baseline, not a reproduction of its published headline evaluation.

For LLM-AggreFact, each supplied document and claim is classified directly against the official supported/non-supported label. No claim extraction or answer correction is performed for this task. The evaluation sample is balanced and sampled; it is not the complete official leaderboard.

## Results

### RAGTruth correction estimates

Correction metrics compare the final representation against an **unvalidated automated reference**. `TP/FP/FN/TN` count removed unsupported, removed supported, retained unsupported, and retained supported propositions respectively. Retention is `TN / (TN + FP)`. Evaluable removal precision, recall, and F1 exclude unresolved reference labels; residual/original uses the fixed population denominator. These numbers are exploratory estimates, not human truth.

| Population | Method | Responses | TP / FP / FN / TN | Supported retention | Removal precision | Removal recall | Removal F1 | Residual / original |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pilot | E8 | 15 | 9 / 7 / 7 / 97 | 93.27% | 56.25% | 56.25% | 56.25% | 5.83% |
| Pilot | E9 | 15 | 9 / 4 / 7 / 100 | 96.15% | 69.23% | 56.25% | 62.07% | 5.83% |
| Pilot | MiniCheck | 15 | 10 / 25 / 6 / 79 | 75.96% | 28.57% | 62.50% | 39.22% | 5.00% |
| Held-out | E8 | 100 | 34 / 101 / 14 / 707 | 87.50% | 25.19% | 70.83% | 37.16% | 1.64% |
| Held-out | E9 | 100 | 30 / 48 / 18 / 760 | 94.06% | 38.46% | 62.50% | 47.62% | 2.10% |
| Held-out | MiniCheck | 100 | 38 / 220 / 10 / 588 | 72.77% | 14.73% | 79.17% | 24.84% | 1.17% |

Held-out automated-reference coverage was 856/862 propositions; six reference labels remain unknown. E8 used a disclosed extraction fallback on 7/100 responses. The pilot had no fallback responses. Human answer completeness, factual consistency, semantic task compliance, and supported-information preservation remain unadjudicated.

### Original-human RAGTruth detection and localization

These metrics evaluate predictions against original RAGTruth human spans. Detection marks only UNSUPPORTED or CONTRADICTED propositions. Human spans are not transferred to corrected text.

| Method | Response precision | Response recall | Response F1 | Character precision | Character recall | Exact-span F1 | IoU 0.5 F1 | Clean-response false-positive rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| E8 | 62.50% | 52.63% | 57.14% | 22.22% | 34.64% | 0.00% | 8.55% | 19.35% |
| E9 | 66.67% | 42.11% | 51.61% | 37.19% | 30.83% | 0.00% | 10.20% | 12.90% |
| MiniCheck | 56.14% | 84.21% | 67.37% | 8.98% | 66.88% | 0.00% | 5.57% | 40.32% |

### LLM-AggreFact sampled verification

Full accuracy divides successful correct classifications by every sampled claim; abstentions and invalid outputs count as unsuccessful. Answered-case F1 is shown with coverage because it excludes those cases.

| Population | Method | Full accuracy | Full balanced accuracy | Answered precision | Answered recall | Answered F1 | Coverage | Abstention | Invalid |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Development (50 claims) | E8 | 52.00% | 52.00% | 75.00% | 37.50% | 50.00% | 76.00% | 24.00% | 0.00% |
| Development (50 claims) | E9 | 46.00% | 46.00% | 55.56% | 35.71% | 43.48% | 72.00% | 28.00% | 0.00% |
| Development (50 claims) | MiniCheck | 80.00% | 80.00% | 85.71% | 72.00% | 78.26% | 100.00% | 0.00% | 0.00% |
| Test (300 claims) | E8 | 55.67% | 55.67% | 81.03% | 49.47% | 61.44% | 75.33% | 22.33% | 2.33% |
| Test (300 claims) | E9 | 51.33% | 51.33% | 80.00% | 29.17% | 42.75% | 76.33% | 21.33% | 2.33% |
| Test (300 claims) | MiniCheck | 78.67% | 78.67% | 83.08% | 72.00% | 77.14% | 100.00% | 0.00% | 0.00% |

On the sampled test set, the paired full-accuracy difference was E9−E8 = −4.33 percentage points (descriptive 95% interval: −10.07 to 1.35); MiniCheck−E8 = +23.00 points (16.72 to 29.67). These intervals describe the sampled evaluation and do not demonstrate general superiority.

### Controlled development comparison

On 20 RAGTruth development source groups (186 propositions), both methods use the same unvalidated Gemma3 automated reference. E8 yielded TP/FP/FN/TN = 12/16/4/154, with 90.59% supported retention and 54.55% removal F1. E9 yielded 9/10/7/160, with 94.12% retention and 51.43% removal F1. This small inspected development set does not determine a universal winner.

## Scope, caveats, and reproducibility

### Run the project

Use Windows PowerShell with the project environment. The documented environment is Python 3.11.9 and a CUDA-capable PyTorch install; GPU inference is explicit and does not silently fall back to CPU.

```powershell
.\scripts\setup_environment.ps1
.\.venv\Scripts\python.exe -m pip install -r requirements-v2.lock.txt
.\.venv\Scripts\python.exe -m pip check
```

Prepare the pinned dataset and inspect the sampling manifest using the project scripts:

```powershell
.\.venv\Scripts\python.exe scripts/prepare_datasets.py --revision c103204b9ce28d6bbad859304bf30de72b8ed8fe
.\.venv\Scripts\python.exe -m experiments.sampling
```

Run a paired engineering smoke with a new output directory, or open the saved-results dashboard:

```powershell
.\.venv\Scripts\python.exe -u -m experiments.run_paired --config configs/smoke-v2.yaml --run-dir results/smoke/paired/my-new-run
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

The smoke is engineering validation, not a substitute for the frozen evaluation summarized above. Dashboard navigation reads saved artifacts and does not start inference. See `docs/REPRODUCIBILITY.md` for model and dataset preparation, and `docs/FINAL_REPRODUCIBILITY.md` in the research branch for exact final evaluation provenance.

- RAGTruth used 20 reused development responses, 15 pilot responses, and 100 held-out responses. Source groups were disjoint across populations. The official dataset revision was pinned for the evaluation.
- LLM-AggreFact used 50 development claims and 300 sampled test claims, balanced between supported and non-supported labels. Results are not complete leaderboard results.
- The held-out evaluation recorded 3,780 LLM calls; all 3,780 passed full-GPU placement checks before and after inference on the tested RTX 3050 Laptop GPU (6 GiB VRAM). This is local execution evidence, not a hardware benchmark.
- Descriptive intervals use 2,000 grouped bootstrap replicates with seed 20261207. Small samples, one device, adapted baseline behavior, context invalids, and possible model/dataset contamination limit generalization.
- The automated correction reference has demonstrated polarity and rationale concerns; extraction can omit content or distort qualifiers. No method passed the project’s scientific readiness bar. The results do not justify laboratory deployment or confirmatory effectiveness claims.

For deeper method definitions, per-population breakdowns, provenance, and failure analyses, see the project’s final method and metrics report, reproducibility record, and Phase 1.7 validation report in the research branch. Dataset references: [RAGTruth](https://aclanthology.org/2024.acl-long.585/) and [LLM-AggreFact](https://huggingface.co/datasets/lytang/LLM-AggreFact). Method references: [FActScore](https://aclanthology.org/2023.emnlp-main.741/), [RARR](https://aclanthology.org/2023.acl-long.910/), and [MiniCheck](https://aclanthology.org/2024.emnlp-main.499/).
