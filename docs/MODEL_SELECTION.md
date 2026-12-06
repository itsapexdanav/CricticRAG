# Progressive model qualification

Date: 2026-12-06. Qualification artifacts are under `results/qualification/`; every failed attempt is preserved. They are deterministic engineering fixtures, not human-validated finance-domain accuracy measurements.

| Role | Selected artifact | Reason / status |
|---|---|---|
| Generator | `qwen2.5:3b-instruct-q4_K_M` | Compact full-GPU generation; supported-year/citation fixture passed; real draft citation/completeness quality still needs review |
| Atomic extraction | `phi3.5:3.8b-mini-instruct-q4_K_M` | Three-proposition decomposition/numeric/offset fixture passed; real source-copy and citation-field failures motivated constrained source IDs and deterministic literal citation inheritance |
| Primary critic | `llama3:8b-instruct-q4_0` | Already-installed 8B weights reused; compact Llama 3.2 candidate failed elementary relation checks; 8B passed current three-way fixture with full-GPU placement |
| Independent evaluator | `gemma2:2b-instruct-q4_K_M` | Separate family, blinded input; current basic judgment fixture passed; automated labels remain unvalidated against humans |
| Secondary evaluator | Mistral 7B candidate | Interface/configuration supported, not downloaded or qualified for this smoke run |
| Embedding / reranker | `BAAI/bge-base-en-v1.5` / `BAAI/bge-reranker-base` | Immutable HF revisions; actual CUDA encoding/search and reranking fixtures passed; embedding inference FP16, cache/search FP32 |
| NLI | `cross-encoder/nli-deberta-v3-base` | Pinned DeBERTa checkpoint; actual CUDA entailment/neutral/contradiction fixtures passed; threshold remains uncalibrated |

Full digests, quantization, template, model metadata and licenses are in `configs/model_artifacts/*.json`; historical compact critic metadata remains under `history/`. Do not use old `latest` tags for current experiments. Generator/extractor/critic/evaluator families are Qwen/Phi/Llama/Gemma. Family separation reduces direct self-evaluation dependence but does not establish independent errors.

Measured 8B qualification at context 8192 recorded full residency with approximately 5.49 GiB device-wide sampled peak and warmed fixture calls around 1.8–2.0 seconds in one run. Exact values vary by attempt and are retained in JSON. Phi's context was subsequently qualified at 6656 after the initial 4096 budget proved insufficient. All role settings must match the current qualification protocol hash before execution.

The first engineering protocol asked models to reproduce evidence/source quotes and suffered paraphrases, invalid schema fields and uncertainty/contradiction errors. The current contract references precomputed exact source/evidence spans instead. Semantic decomposition and evidence judgments remain model tasks; valid span IDs alone do not prove support. Citation IDs are read from original source markup and assessed semantically against cited passages; inherited sentence scope can be ambiguous and requires human validation.

Model-card license observations: Qwen 3B uses Qwen research terms, Phi MIT, Llama/Gemma custom terms, DeBERTa NLI Apache-2.0; exact downloaded HF metadata/license fields are preserved. Availability and license records do not establish task suitability or rights for underlying dataset source text. No larger generator, Mistral model or fleet deployment was silently introduced to force desired scores.

Sources: [Ollama model library](https://ollama.com/library), [Llama 3 tags](https://ollama.com/library/llama3/tags), [Qwen model card](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct), [Phi model card](https://huggingface.co/microsoft/Phi-3.5-mini-instruct), [Gemma model card](https://huggingface.co/google/gemma-2-2b-it), [NLI model card](https://huggingface.co/cross-encoder/nli-deberta-v3-base).
