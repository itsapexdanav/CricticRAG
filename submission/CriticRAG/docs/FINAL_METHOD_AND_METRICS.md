# CriticRAG: Evidence-Grounded Atomic Claim Verification for Information-Preserving Hallucination Mitigation

## Abstract

This exploratory study examines whether atomic verification can reduce unsupported response content while preserving supported information. The frozen E8 ordinary Qwen3 verifier is compared with E9 structured verification and a pinned MiniCheck T5 grounding baseline. RAGTruth evaluates original-response detection, localization and correction; LLM-AggreFact evaluates supplied claims directly against official support labels. The design separates original-human annotation metrics from unvalidated automated-reference correction estimates. All results come from saved transactional checkpoints. Failed semantic qualification and pending genuine human adjudication limit the conclusions.

Keywords: hallucination mitigation; atomic verification; information preservation; factual grounding; selective prediction.

## 1. Research problem and related work

Removing every uncertain assertion can reduce unsupported content while also deleting useful supported information. Conversely, retaining everything preserves information but provides no mitigation. The evaluation therefore reports preservation and residual error together. FActScore [1] motivates atomic factual analysis, while RARR [2] studies evidence-based revision with preservation. RAGTruth [3] supports word-level response evaluation. MiniCheck [4] provides a specialized grounding comparison. This work does not claim novelty from combining existing components or superiority over published methods from adapted, sampled experiments.

## 2. Frozen methodology

RAGTruth original response and complete original source -> qualifier-preserving atomic extraction -> exact original source anchors -> frozen E8/E9 verification -> correction ledger -> actual final answer representation -> separate evaluation. No new answer is generated and no external retrieval is used. Human hallucination annotations and reference labels are never sent to extraction, verification or correction.

The existing Phi3.5 extractor uses its unchanged audited atomic contract. Schema/qualifier failure produces a disclosed exact source-sentence fallback, rather than deleting the record or inventing repaired claims. Fallback sentences are not claimed to be atomic. Every compared method shares the same extracted population for each response. Exact offsets prove literal source association, not semantic fidelity.

E8 uses ordinary Qwen3-4B-Instruct-2507 Q4_K_M verification. E9 uses the same model with structured component alignment. Each proposition receives SUPPORTED, UNSUPPORTED, CONTRADICTED, UNCERTAIN or INVALID. Support/conflict quotations must reference supplied evidence. The frozen correction retains SUPPORTED propositions, removes or withholds the remainder, and emits an explicit abstention when no supported proposition remains. UNCERTAIN is not relabelled as factual contradiction. Withholding still counts as information loss when the reference supports the original proposition.

The specialized baseline is the existing MiniCheck-Flan-T5-Large revision 96eafd01cee2d16cf81aaa2fb226b14f422a37b3. It uses CUDA bfloat16, batch 1, an uncalibrated support threshold above 0.5, the official predict-prefix/document/EOS/claim convention and explicit 2048-token covering windows. This is an adapted baseline, not a reproduction of published headline scores. Non-support does not imply an explicit contradiction.

No optional improvement was adopted. Prior selective policies improved retention at an unacceptable recall cost; evidence reordering increased summary span overlap while adding false positives; exact-token alignment did not improve union localization. E8 was selected before held-out outcomes for the strongest overall development removal F1 and simpler contract. E9 remains a competing preservation/localization method, especially on the newer development subset.

## 3. Data and frozen experimental protocol

RAGTruth uses official revision c103204b9ce28d6bbad859304bf30de72b8ed8fe. The original 20 development responses and 186 common propositions are preserved and reused. New exploratory evaluation uses 15 reserved pilot responses (5 per task) and 100 held-out responses (34 QA, 33 data-to-text, 33 summarization). The pilot uses the official train split; all 100 held-out responses use the official test split. Source groups are disjoint across development, pilot and held-out populations. Original benchmark responses and annotation offsets remain unchanged. These bounded sizes were fixed before examining new outcomes; the larger 300-response reservation was not executed.

LLM-AggreFact is pinned at revision 981dfd0bd8e58e7238a9ab92b2e6ea44bce918e4. Authenticated access and evaluation-only conditions were verified; its card lists CC BY-ND 4.0. The sample contains 50 separate development claims and 300 test claims, each balanced between supported and non-supported labels. The test sample contains 30 claims per eligible constituent across 10 datasets. RAGTruth is excluded; duplicate document/claim pairs and development documents appearing in the official test pool are excluded. The same frozen population is used for all compared methods. This balanced sampled evaluation is not the complete official leaderboard.

AggreFact inference is document plus supplied claim -> same verifier -> mapped prediction -> official label evaluation. There is no atomic extraction, response generation, external retrieval or replacement Gemma reference. SUPPORTED maps to supported; UNSUPPORTED/CONTRADICTED map to non-supported; UNCERTAIN is abstention; INVALID is a technical invalid prediction. No forced binary uncertainty mapping is used.

Models load sequentially on the verified RTX 3050 Laptop GPU with 6 GiB VRAM. E8/E9 use 8192 context and 1024 output tokens; the separate diagnostic Gemma3 RAGTruth reference uses 12288 context. Exact tokenizer budgeting rejects oversized evidence rather than cropping it. Context overflow remains INVALID and contributes to incomplete coverage/unsuccessful full accuracy. CPU is used for tokenization, I/O, orchestration and metric bookkeeping, with model inference and tensor scoring on CUDA.

## 4. Metric definitions

For correction, let C be fixed original propositions; S the evaluable supported set; B the evaluable unsupported/contradicted set; and P the propositions actually represented in the final output. TP=|B minus P|; FP=|S minus P|; FN=|B intersect P|; TN=|S intersect P|. Both removal and withholding count as absent representation. Ledger intentions alone are insufficient: final answer strings/source ranges are checked.

Supported retention=TN/(TN+FP); supported loss=FP/(TN+FP). Removal precision=TP/(TP+FP); recall=TP/(TP+FN); F1=2TP/(2TP+FP+FN). Original bad rate=(TP+FN)/|S union B|. Fixed-denominator residual=FN/|S union B|; final bad rate=FN/(TN+FN). The fixed denominator prevents an apparent improvement from merely shrinking the answer. Unresolved original references remain unknown: complete-population F1 is undefined if any original reference is unknown. Undefined denominators are reported asN/A.

Original-human detection uses any annotated span as response-level positive. Character precision/recall/F1 use unions of original Python-character intervals. Exact-span evaluation requires equal interval boundaries. Overlap evaluation uses maximum one-to-one matching at IoU 0.1 and 0.5. Clean-response false positives and QA/data-to-text/summary results are separate. Human original-response spans do not label normalized claims and are never transferred onto corrected text. Detection projects bad labels only, whereas frozen correction also withholds uncertainty; these are distinct estimands.

For AggreFact, the positive class is non-supported (official label 0). Full accuracy is the number of successful correct classifications divided by every sampled claim: abstentions and invalid predictions are unsuccessful. Full balanced accuracy is (TP/all reference-positive + TN/all reference-negative)/2. Answered-case precision, recall, F1, specificity and accuracy use answered cases only, with coverage displayed. Classification coverage=answered/all; abstention and invalid rates remain separate. Binary labels cannot evaluate unsupported-versus-contradicted distinctions or validate complete answer correction.

Micro metrics sum raw numerators/denominators; macro metrics average defined per-record or constituent scores with eligibility. Descriptive 95% intervals use 2,000 source/document-group bootstrap replicates with seed 20261207. Paired comparisons use matched records. The small, inspected development population and sampled exploratory test do not establish statistically general superiority.

## 5. Development findings and ablations

On the unchanged 186-proposition development population under the unvalidated Gemma3 reference, E8 has TP 12/FP 16/FN 4/TN 154: retention 90.59%, precision 42.86%, recall 75.00%, F1 54.55%. E9 has TP 9/FP 10/FN 7/TN 160: retention 94.12%, precision 47.37%, recall 56.25%, F1 51.43%. On the new 15-record subset, E9 has better removal F1 than E8, so no universal dominance is asserted.

Prior E12 selective removal raised retention to 97.65% but lowered recall to 18.75%. E13 evidence ordering improved summary annotation overlap but increased supported losses and clean false positives. E16 MiniCheck T5 raised recall to 81.25% but lost 30 supported propositions. These completed ablations are preserved, not repeated as new held-out baselines. The failed semantic gate and evaluator polarity/rationale errors remain unresolved.

## Exploratory results: RAGTruth pilot

Actual coverage: 15 responses, 121 common propositions, 15 source groups. Evaluable automated references: 120/121; unknown references remain unknown. Correction P/R/F1 below are evaluable-subset estimates, not complete-population human truth. Original-human annotation metrics remain distinct.

|Method|TP/FP/FN/TN|Retention|Evaluable precision|Evaluable recall|Evaluable F1|Residual/original|Human character F1|
|---|---|---|---|---|---|---|---|
|E1|0/0/16/104|100.00%|N/A|0.00%|0.00%|13.33%|N/A|
|E8|9/7/7/97|93.27%|56.25%|56.25%|56.25%|5.83%|2.92%|
|E9|9/4/7/100|96.15%|69.23%|56.25%|62.07%|5.83%|3.11%|
|MiniCheck|10/25/6/79|75.96%|28.57%|62.50%|39.22%|5.00%|29.30%|

Fallback responses: 0/15. Human answer completeness, factual consistency, semantic task compliance and genuine supported-information preservation remain pending. Deterministic word-limit checks and automated-reference estimates are available in the source tables, without pretending to be human judgments.

## Exploratory results: RAGTruth final

Actual coverage: 100 responses, 862 common propositions, 100 source groups. Evaluable automated references: 856/862; unknown references remain unknown. Correction P/R/F1 below are evaluable-subset estimates, not complete-population human truth. Original-human annotation metrics remain distinct.

|Method|TP/FP/FN/TN|Retention|Evaluable precision|Evaluable recall|Evaluable F1|Residual/original|Human character F1|
|---|---|---|---|---|---|---|---|
|E1|0/0/48/808|100.00%|N/A|0.00%|0.00%|5.61%|N/A|
|E8|34/101/14/707|87.50%|25.19%|70.83%|37.16%|1.64%|27.07%|
|E9|30/48/18/760|94.06%|38.46%|62.50%|47.62%|2.10%|33.71%|
|MiniCheck|38/220/10/588|72.77%|14.73%|79.17%|24.84%|1.17%|15.83%|

Fallback responses: 7/100. Human answer completeness, factual consistency, semantic task compliance and genuine supported-information preservation remain pending. Deterministic word-limit checks and automated-reference estimates are available in the source tables, without pretending to be human judgments.

Original-human benchmark metrics (detection marks only UNSUPPORTED/CONTRADICTED claims; unresolved predictions do not become confirmed hallucinations):

|Method|Response P|Response R|Response F1|Character P|Character R|Exact span F1|IoU 0.5 F1|Clean FP rate|
|---|---|---|---|---|---|---|---|---|
|E8|62.50%|52.63%|57.14%|22.22%|34.64%|0.00%|8.55%|19.35%|
|E9|66.67%|42.11%|51.61%|37.19%|30.83%|0.00%|10.20%|12.90%|
|MiniCheck|56.14%|84.21%|67.37%|8.98%|66.88%|0.00%|5.57%|40.32%|

Descriptive 95% source-group bootstrap intervals:

|Method|Retention 95% interval|Evaluable removal F1 95% interval|Human character F1 95% interval|
|---|---|---|---|
|E8|84.55% to 90.30%|27.78% to 45.75%|16.34% to 37.62%|
|E9|91.96% to 95.94%|35.66% to 58.27%|20.63% to 45.99%|
|MiniCheck|67.48% to 78.42%|18.72% to 31.10%|10.09% to 22.74%|

## Exploratory results: LLM-AggreFact development

|Method|Full accuracy|Full balanced accuracy|Answered precision|Answered recall|Answered F1|Coverage|Abstention|Invalid|
|---|---|---|---|---|---|---|---|---|
|E8|52.00%|52.00%|75.00%|37.50%|50.00%|76.00%|24.00%|0.00%|
|E9|46.00%|46.00%|55.56%|35.71%|43.48%|72.00%|28.00%|0.00%|
|MiniCheck|80.00%|80.00%|85.71%|72.00%|78.26%|100.00%|0.00%|0.00%|

Per-constituent, micro/macro, answered confusion counts, unclassified reference counts, paired accuracy differences and document-group intervals are retained in the JSON/CSV artifacts. High answered-case performance cannot be interpreted without its coverage.

## Exploratory results: LLM-AggreFact test

|Method|Full accuracy|Full balanced accuracy|Answered precision|Answered recall|Answered F1|Coverage|Abstention|Invalid|
|---|---|---|---|---|---|---|---|---|
|E8|55.67%|55.67%|81.03%|49.47%|61.44%|75.33%|22.33%|2.33%|
|E9|51.33%|51.33%|80.00%|29.17%|42.75%|76.33%|21.33%|2.33%|
|MiniCheck|78.67%|78.67%|83.08%|72.00%|77.14%|100.00%|0.00%|0.00%|

Per-constituent, micro/macro, answered confusion counts, unclassified reference counts, paired accuracy differences and document-group intervals are retained in the JSON/CSV artifacts. High answered-case performance cannot be interpreted without its coverage.

|Method|Full accuracy 95% interval|Macro full balanced accuracy|Answered specificity|
|---|---|---|---|
|E8|49.68% to 61.46%|55.67%|91.60%|
|E9|45.97% to 57.00%|51.33%|94.74%|
|MiniCheck|73.97% to 83.22%|78.67%|85.33%|

E9-E8 paired full-accuracy difference: -4.33 percentage points; descriptive 95% interval -10.07 to 1.35 percentage points.

MiniCheck-E8 paired full-accuracy difference: +23.00 percentage points; descriptive 95% interval 16.72 to 29.67 percentage points.

## Comparative analysis

On the same held-out RAGTruth responses, E9 minus E8 changes automated-reference supported retention by +6.56 percentage points, evaluable removal F1 by +10.46 percentage points, and original-human character F1 by +6.64 percentage points. These are different estimands; a benefit in one does not establish better overall correction.

On the same sampled AggreFact test, E9 minus E8 full accuracy differs by -4.33 percentage points; MiniCheck minus E8 differs by +23.00 percentage points. These paired comparisons retain every sampled claim, including unsuccessful invalid/abstained classifications. The methods remain frozen; no final-outcome tuning or re-selection is performed.

## Computational analysis and reproducibility

New saved execution records 3780 LLM calls, with 3780 passing full-GPU checks before and after inference. MiniCheck pair/window counts and CUDA placement are reported separately. Context failures, schema retries, token counts, stage loading/unloading and device-wide sampled VRAM are preserved. Sampled memory is not exclusive process allocation and can miss unsampled peaks. SQLite checkpoints preserve raw attempts before parsing; completed-run resume is tested without repeating successful inference.

The complete original working repository has a separately verified recoverable archive, including uncommitted research and the local runtime. A smaller clean submission export preserves active shared implementations, selected benchmark artifacts, exact model/data provenance and the six-page saved-only dashboard. Historical failed experiments and human review materials remain available. Clean-host installation and stochastic replication have not been established.

Execution encountered an NVIDIA NVML telemetry error, Windows checkpoint-export locks and a transient local Ollama residency-check connection timeout. It resumed from committed claim checkpoints after health and integrity checks. Only the bounded checkpoint file-replacement retry window was extended; scientific contracts remained frozen. Original failure logs, telemetry errors and I/O recovery tests are retained. Saved elapsed times may include host pauses or interruption effects; they are observed local runtime rather than controlled hardware benchmark estimates. Recorded-call totals exclude attempts that failed before a complete audited response could be saved. Previously saved stages and raw events were checked for unchanged checksums before continuing.

## Limitations, discussion and conclusion

This study is exploratory. New independent project-reviewer annotations remain zero; this does not deny the existing original benchmark human annotations. The prepared 186 claim and 101 answer materials have not been adjudicated. The separate Gemma correction reference exhibits demonstrated support/polarity and rationale concerns. Extraction can omit content or distort qualifiers, exact anchors can be broad, and several original summary annotations have interpretation conflicts (including implicit unit conversions and rhetorical source support). These limitations are not solved by an additional binary verification benchmark.

MiniCheck uses an adapted input/windowing implementation and uncalibrated scores. Its documented training uses ANLI and synthetic examples; exact pretraining overlap for any model is unknown. Excluding the RAGTruth constituent reduces direct cross-benchmark overlap but does not prove contamination-free evaluation. Balanced samples, one device, one seed, context-dependent invalid coverage and pending human preservation assessment limit generalization.

The defensible outcome is the measured preservation–mitigation trade-off, not an arbitrary 90–95% target or novelty claim based on component combination. E8 remains the frozen primary method and E9 the structured comparison; the final numerical tables, rather than favorable judge ratings, support the discussion. Future work requires genuine adjudication, independently reviewed semantic qualification, improved extraction/source alignment and new controlled evidence before stronger claims or laboratory deployment.

## References

[1] S. Min et al. FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation. EMNLP 2023, pp. 12076–12100. https://aclanthology.org/2023.emnlp-main.741/

[2] L. Gao et al. RARR: Researching and Revising What Language Models Say, Using Language Models. ACL 2023, pp. 16477–16508. https://aclanthology.org/2023.acl-long.910/

[3] C. Niu et al. RAGTruth: A Hallucination Corpus for Developing Trustworthy Retrieval-Augmented Language Models. ACL 2024. https://aclanthology.org/2024.acl-long.585/

[4] L. Tang, P. Laban and G. Durrett. MiniCheck: Efficient Fact-Checking of LLMs on Grounding Documents. EMNLP 2024, pp. 8818–8847. https://aclanthology.org/2024.emnlp-main.499/

[5] Official LLM-AggreFact dataset card, pinned dataset revision in manifests. https://huggingface.co/datasets/lytang/LLM-AggreFact
