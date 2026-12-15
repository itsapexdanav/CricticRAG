# Verifier capability benchmark — Phase 1.6

The benchmark is fixed before RAGTruth policy outcomes. There are32 prompt-development and32 qualification items,16categories, with16minimal pairs per split. Categories cover negation, entity binding, numerical quantities, units, percentages, time, quantifiers, conditionals, modality, irrelevant evidence, missing evidence, explicit contradiction, multi-passage relations, conflicting sources, structured null data and attributed summarization. Qualification uses different names/numbers/dates; shared templates limit independence. The fixed gate is accuracy≥95%, zero critical errors and zero INVALID outputs. Passing would still not establish natural-domain validity.

A v1 authored ownership label incorrectly assumed exclusivity. During the initial development baseline, this was corrected from CONTRADICTED to UNSUPPORTED in version2, without changing source/claim text or verification prompts. Original fixtures, outputs and logs remain preserved; the old Llama outputs are rescored against v2 rather than rerun. This is a reference erratum, not a favorable-model relabeling. No qualification prompt tuning followed.

## Bounded model choices

Qwen3-4B-Instruct-2507 Q4_K_M addresses limitations in the older Qwen/Llama roles with a non-thinking instruction contract and manageable local size. Gemma3-4B-it Q4_K_M supplies a separate evaluator family. Neither was selected by RAGTruth scores. Existing Llama3-8B Q4_0 is the same-fixture ordinary baseline; the earlier Gemma2/Phi qualification and failed Llama3.2 remain historical evidence. Phi3.5 remains the provisional extraction baseline, compared with Qwen3 separately. A third instruction-model sweep is not justified after the fixed bounded comparison without a specific new mechanism.

Official documentation reviewed: [Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) (Apache2), [Gemma3-4B-it](https://huggingface.co/google/gemma-3-4b-it) (Gemma usage terms), [Phi4-mini-instruct](https://huggingface.co/microsoft/Phi-4-mini-instruct) (alternative reviewed, not acquired/benchmarked), and [MiniCheck-DeBERTa-v3-Large](https://huggingface.co/lytang/MiniCheck-DeBERTa-v3-Large) (MIT). Context advertised upstream does not imply feasible full-GPU context here. Larger/newer models are not assumed better or feasible. This is a bounded local candidate study, not an exhaustive current-model survey.

Qwen artifact digest: `0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0`; Gemma artifact digest: `68ceab7e468a31c988b44d5a4984a0e21f58c4f7158c6ce29c1804babac38df7`. MiniCheck revision: `2f2d01a54fa022a7ffadb76260e1ea8bc88c82bb`. Complete templates, licenses, parameters and backend identities are in configs/model_candidates/phase16-*.json. Chat inference overrides temperature0, seed17, top_p1 and explicit8192context/1024output; actual request settings and backend counts are persisted.

The installed Transformers GGUF reader lacks Qwen3 architecture conversion. The new metadata-only tokenizer adapter reads vocabulary/merges from the exact pinned GGUF using its compatible tokenizer converter; it does not convert weights or approximate tokenization. Qwen3 has151936vocabulary entries, Gemma3262144. Every actual call checks backend prompt counts against the reserved token bound and rejects cropping/truncation. Initial failed startup and sandbox download failures remain in logs. Only tokenizer processing, orchestration and bookkeeping use CPU.

## Observed qualification results, v2 labels

| Model | Contract | Correct | Critical failures | INVALID | Qualified |
|---|---|---|---|---|---|
| Llama3 8B | ordinary |21/32|6|0|No|
| Qwen3 4B | ordinary |25/32|3|0|No|
| Qwen3 4B | structured |20/32|5|0|No|
| Gemma3 4B | ordinary |25/32|2|0|No|
| Gemma3 4B | structured |21/32|6|0|No|

Structured alignment is worse in this suite for both models. No prompt was tuned to recover these qualification scores. No tested new contract is cleared as a reliable verifier/evaluator; subsequent development executions are explicitly diagnostic. Ordinary Qwen3 remains the provisional primary trial and Gemma3 the separate diagnostic evaluator, not established human truth. Exact quote attribution checks establish provenance only; semantic attribution accuracy still requires review.

`results/development/phase16/capability-summary-v2.json` includes per-category confusion, critical cases, minimal-pair success, retries, all judgments and cost/placement. Prompt-development results remain separate from qualification. The published MiniCheck baseline is binary support/non-support and cannot be ranked on four-state accuracy; its separate binary qualification and RAGTruth adaptation are reported in final results. No published superiority claim is made.

Critical unresolved failures are a research blocker. Development scores, even if favorable, cannot override this gate. Human adjudication of42unstable original claims, expanded extraction review, task-specific reliability and independently fixed pilot protocols are required before scaling.

## Error behavior and uncertainty

Exact-state accuracy counts an uncertain answer to a determinable fixture as unresolved, not as a factual assertion. Structured Qwen often defers to UNCERTAIN, reducing coverage; that differs from confidently asserting a false fact. It still fails the fixed gate, and a supported-only correction can turn that uncertainty into harmful withholding. Confusion matrices retain this distinction.

| Model/contract | Qualification UNCERTAIN | Qualification SUPPORTED |
|---|---|---|
| gemma3-v2/ordinary | 0 | 18 |
| gemma3-v2/structured | 0 | 22 |
| llama3-baseline/ordinary | 0 | 19 |
| qwen3-v2/ordinary | 2 | 17 |
| qwen3-v2/structured | 11 | 15 |

Both new ordinary models incorrectly support the null-parking absence claim. Gemma also confuses a5percentage-point change with a5percent relative change and turns may into certainty. Ordinary Qwen incorrectly calls absent alternative ownership explicit contradiction and mishandles conflicting sources. These demonstrate why different model families or matching verdicts are not human truth.

Post-qualification existential-ownership label sensitivity is preserved separately in authored-reference-sensitivity.json. It changes no prompts, critical counts or inference. All models still fail qualification; fixed-v2 scores above are not quietly replaced.

Natural-response evaluation exceeded the conservative8192-token budget on a long summary. Controlled-v2 reuses65successful record stages and559events and qualifies fullGPU residency at12288context for the remaining evaluator calls; no evidence truncation or repeated successful inference. This is a hardware/context recovery, not renewed semantic qualification. The original five evaluator records retain8192context; all per-call settings are preserved.
