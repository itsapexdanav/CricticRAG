# Metric definitions and applicability

All rates retain numerator, denominator and null for undefined values. Independent automated labels remain estimates until human validation. Failed/partial records and eligible coverage are reported separately; a missing label is not zero error.

Let N be original claims independently labeled SUPPORTED/UNSUPPORTED/CONTRADICTED, S supported draft claims, B unsupported or contradicted draft claims, K retained IDs, and R original IDs not retained. Withholding belongs to R for information-loss/removal evaluation even though its decision category remains separate.

| Metric | Definition |
|---|---|
| Draft unsupported rate | B / N |
| Final unsupported rate | retained B / independently evaluable retained claims |
| Fixed-denominator residual | retained B / N |
| Supported retention / loss | retained S / S; removed-or-withheld S / S |
| Removal precision | removed-or-withheld B / all removed-or-withheld claims; undefined if removed claims lack reference labels |
| Removal recall / F1 | removed B / B; 2TP / (2TP + FP + FN) |
| Evaluation coverage | independently evaluable original claims / all extracted original claims |
| Citation precision | supported claim-citation pairs / all explicit claim-citation pairs |
| Citation completeness | claims with sufficient joint supporting citations / claims assessed as requiring citations |
| Invalid citation rate | invalid explicit references / all explicit references |
| Citation coverage | claims with explicit citations / assessed claims |

Semantic citation support currently uses cited-only NLI with exact stored passages and separate joint windows. It is an automated estimate, not human citation ground truth. The historical citation metric remains explicitly an ID-overlap proxy. FiQA is the primary citation evaluation task; RAGTruth responses may contain no explicit citations and do not constitute a standardized citation-generation benchmark.

Retrieval metrics for FiQA include precision/recall/hit/nDCG at 3/5/10 and MRR over saved rankings. A depth below k is ineligible, not a zero. At least ten documents are stored independently of generator context depth. RAGTruth retrieval metrics are inapplicable.

RAGTruth reports response-level binary detection and original-character interval-union precision/recall/F1, alongside exact-span matches. Claim-to-human-span overlap is not automatically a gold claim truth label. Predicted bad spans derive from critic UNSUPPORTED/CONTRADICTED states, not from whether a claim was withheld.

Answer rubric scores relevance, completeness, evidence faithfulness, coherence and usefulness on 0–4 using a blinded independent model. General factual answer correctness remains null when no independent reference exists. Abstention never earns completeness automatically. Empty answers, explicit abstentions, technical failures, unsupported residuals and incorrectly removed supported facts are distinct outcomes.

Performance separates per-record task latency, model-stage loading/switching and offline evaluation. NVML peak memory is sampled device-wide and is not exclusive process allocation; sampling can miss brief peaks. Backend placement and parameter/input devices provide additional evidence. Large tensor work uses CUDA; lightweight scalar metrics/statistics, serialization, tokenization, hashing and presentation remain justified CPU operations.
