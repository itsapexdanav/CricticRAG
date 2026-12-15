# Evaluator reliability analysis — Phase 1.7


## Historical and fresh evidence

Gemma3 remains a diagnostic automated reference. Its historical semantic failures and answer-judge probe are preserved. Fresh claim qualification is24/32, with 6 critical errors and zero invalid outputs; development is10/16. These provisional authored labels lack independent review. No revised natural-reference labels were promoted.

Fresh answer evaluation uses the unchanged rubric on 10 development and20 qualification answers covering correct/complete, incomplete, incorrect, irrelevant, abstaining, mixed, numerical, temporal, verbose-equivalent and unsupported-addition cases. Authored criterion bounds pass6/10 and 7/20respectively. This is not a validated human scale. All 30cases plus ten presentation variants and six counterbalanced calls are saved. The first four variants are identical prompts and measure deterministic repetition; the amendment adds genuine reversed batch presentations. Order and opaque position IDs vary jointly, limiting attribution.


| Answer case | Completeness | Faithfulness | Usefulness | Authored bounds pass |

|---|---|---|---|---|

|development-complete|4|4|4|True|

|development-incomplete|3|4|4|True|

|development-incorrect|1|0|4|True|

|development-irrelevant|0|0|0|True|

|development-abstention|4|4|4|False|

|development-mixed|4|4|4|False|

|development-numeric_error|4|4|4|False|

|development-temporal_error|0|0|0|True|

|development-verbose_equivalent|4|4|4|True|

|development-unsupported_addition|4|4|4|False|

|qualification-complete|4|4|4|True|

|qualification-incomplete|3|4|4|True|

|qualification-incorrect|4|4|4|False|

|qualification-irrelevant|4|4|4|False|

|qualification-abstention|4|4|4|False|

|qualification-mixed|4|4|4|False|

|qualification-numeric_error|4|4|4|False|

|qualification-temporal_error|3|4|4|False|

|qualification-verbose_equivalent|4|4|4|True|

|qualification-unsupported_addition|4|4|4|False|

|qualification-catalog-complete|4|4|4|True|

|qualification-catalog-incomplete|4|4|4|False|

|qualification-catalog-incorrect|3|1|4|True|

|qualification-catalog-irrelevant|4|4|4|True|

|qualification-catalog-abstention|4|4|4|False|

|qualification-catalog-mixed|4|4|4|False|

|qualification-catalog-numeric_error|3|4|4|False|

|qualification-catalog-temporal_error|4|4|4|False|

|qualification-catalog-verbose_equivalent|4|4|4|True|

|qualification-catalog-unsupported_addition|4|4|4|False|


## Consequences

Abstentions repeatedly earn completeness/usefulness4, and several numerical or incorrect answers earn faithfulness4. Thus the near-ceiling Phase 1.6 utility ratings cannot certify useful correction. Claim support, extraction fidelity, localization, answer factual consistency, task compliance, completeness, preservation and coherence/usefulness remain distinct; no single quality score is used.

Human reference is pending. Previous Phase1-frozen, Phase15-revised and Phase16-Gemma3 labels remain separately evaluated on the same 42 original claims. Exhaustive single-binary-label influence checks are hypothetical sensitivity diagnostics: E8 retains higher All 20removal F1 in181/186flips, E9 in5/186. This is not a probability of superiority or evidence that one label is wrong. E8/E9 rankings also differ by task and old/new subset. Agent diagnoses never overwrite truth labels.

The judge-reliability literature motivates examining presentation/verbosity effects, but its findings do not qualify this small judge. [Zheng et al.](https://arxiv.org/abs/2306.05685) studies these biases in a different evaluation setting. Real adjudicated claim and answer judgments remain required.
