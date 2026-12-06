# Phase 1.6 validation report

Provisional working title: **CriticRAG: Evidence-Grounded Atomic Claim Verification for Information-Preserving Hallucination Mitigation**. Selected development candidate: **E8**. **Pilot readiness: no.** All tested instruction-verification contracts fail the predefined critical qualification gate; real human claim/correction validation is pending. Development improvements cannot establish scientific validity.

## Scope and checkpoint

RAGTruth is the exclusive active dataset. FiQA code, evidence and dashboard access remain historical; retrieval improvement and cross-dataset generalization are removed from the primary contribution. Original RAGTruth responses remove fresh generation/retrieval confounds and provide human spans for original-response detection/localization. The official pinned revision and hashes, twenty-ID manifest, sampling limitations and source-group boundaries are in RAGTRUTH_EXPERIMENTAL_PROTOCOL.md.

The verified Phase1.5 starting point is Git41f4ac7. Its172-file source snapshot and87historical smoke-file hashes matched before changes. Starting-state and all Phase1.5 evidence hashes are recorded under results/development/phase16/start. The original five RAGTruth records and42claim IDs/text/offsets are preserved. Twenty training source groups cover7QA,6Data2txt,7Summary; seven responses have human hallucination spans and thirteen are clean. Fifty pilot and300final metadata reservations are source-disjoint and were not executed. Balanced final100/task would estimate a task-balanced distribution, not natural-corpus prevalence.

Controlled-v1 completed all60primary-policy record stages and five independent-evaluator records, then rejected a long input at its conservative8192token budget (8510input+1024output). Controlled-v2 imports all65successful checkpoints and559raw events exactly and uses12288context for only the remaining15evaluator records. FullGPU placement is checked; no source is cropped and no successful inference is repeated. The first five evaluator records retain their original8192context provenance. Original interrupted-stage per-call telemetry survives, but aggregate interrupted-stage loading overhead is not fully available. Source snapshots preserve both attempts. The resume adapter retains stored hardware provenance while checking immutable configuration instead of treating changing free RAM as a configuration mismatch.

Inference uses a strict hashed public schema with no human labels/spans/quality fields. Evaluation-only annotations are attached after decisions are saved. Serialized metadata sampling necessarily scans local containers, but unselected text/spans are not exported, inspected or used to optimize models. Two independent reviewer copies cover the unstable original42claims; corrected-answer and extraction-fidelity forms contain actual observed outputs with opaque identities. No human judgments were generated.

## Capability benchmark and model decision

The authored suite has32prompt-development items and32qualification items,16minimal-pair categories. Different names/numbers separate the two sets, but shared templates limit independence. Prompts were fixed; qualification was not used for repeated prompt tuning. Original Llama ordinary qualification is21/32, Qwen3ordinary25/32 versus structured20/32, Gemma3ordinary25/32 versus structured21/32. Critical failures are6,3,5,2,6 respectively, with zero INVALID outputs. Ordinary contracts outperform structured contracts on this suite.

A versioned entity-label erratum was made during initial prompt development. A later audit flags one existential-company-ownership item as label-sensitive: ownership of one company does not exclude another. Fixed-v2 scores remain intact; sensitivity changes Llama21→22, Qwen ordinary25→24, Qwen structured20→21, Gemma ordinary25→26 and Gemma structured21→20 out of32. Critical gate failures are unchanged. Authored labels need independent review; this is not a trusted human benchmark. All raw outputs, failed startup and rejected contracts are retained.

Qwen3-4B-Instruct-2507 Q4_K_M is the new primary diagnostic trial and Gemma3-4B-it Q4_K_M the separate diagnostic evaluator; neither is called scientifically qualified. MiniCheck-DeBERTa-v3-Large is a pinned published binary grounding baseline. Exact digests, licenses, revisions, feasibility, tokenizer adaptation, categories and capability costs are in VERIFIER_CAPABILITY_BENCHMARK.md and capability-summary-v2.json. Broader/newer untested families are not assumed superior.

## Common-population controlled comparisons

E1 uses original responses. E4 reuses historical primary outputs on the old five and ordinary Llama verification on new fifteen; subset provenance is explicit. E5 exists only on original five; no new mandatory-NLI inference was run. E8 is ordinary Qwen3 and E9 the same model/population/evidence/context/seed with structured semantic alignment. E10 directly predicts error quotes without atomic verdicts. E11 is source-preserving deletion requiring E9 bad classification, E10 overlap and no supported/uncertain/invalid or partially overlapping original claim that would be harmed. No factual rewrite is introduced. These are diagnostic ablations, not validated methods.

Correction metrics below use the same new Gemma3 independent reference for every available condition. They are automated and potentially wrong. Original human spans ground detection on original responses only. E5 cannot be compared on20records by pretending the missing15branches exist. Old/new subsets and all three tasks are separate. Unknown/invalid references retain Phase1.5v2 undefined-complete-metric rules.

### All: 20 source groups, 186 propositions

| Policy | Branch coverage | Reference coverage | Supported retention | Removal precision | Removal recall | Removal F1 | Residual / original | TP/FP/FN/TN | Completeness /4 | Abstention |
|---|---|---|---|---|---|---|---|---|---|---|
| E1 | 20/20 | 186/186 (100.00%) | 170/170 (100.00%) | 0/0 (N/A) | 0/16 (0.00%) | 0/16 (0.00%) | 16/186 (8.60%) | 0/0/16/170 | 3.95 | 0/20 (0.00%) |
| E11 | 20/20 | 186/186 (100.00%) | 170/170 (100.00%) | 1/1 (100.00%) | 1/16 (6.25%) | 2/17 (11.76%) | 15/186 (8.06%) | 1/0/15/170 | 3.95 | 0/20 (0.00%) |
| E4 | 20/20 | 186/186 (100.00%) | 140/170 (82.35%) | 8/38 (21.05%) | 8/16 (50.00%) | 16/54 (29.63%) | 8/186 (4.30%) | 8/30/8/140 | 4 | 0/20 (0.00%) |
| E5 | 5/20 | 42/42 (100.00%) | 9/33 (27.27%) | 9/33 (27.27%) | 9/9 (100.00%) | 18/42 (42.86%) | 0/42 (0.00%) | 9/24/0/9 | 3.8 | 3/5 (60.00%) |
| E8 (candidate) | 20/20 | 186/186 (100.00%) | 154/170 (90.59%) | 12/28 (42.86%) | 12/16 (75.00%) | 24/44 (54.55%) | 4/186 (2.15%) | 12/16/4/154 | 4 | 0/20 (0.00%) |
| E9 | 20/20 | 186/186 (100.00%) | 160/170 (94.12%) | 9/19 (47.37%) | 9/16 (56.25%) | 18/35 (51.43%) | 7/186 (3.76%) | 9/10/7/160 | 4 | 0/20 (0.00%) |
| MiniCheck-adapted | 20/20 | 186/186 (100.00%) | 131/170 (77.06%) | 10/49 (20.41%) | 10/16 (62.50%) | 20/65 (30.77%) | 6/186 (3.23%) | 10/39/6/131 | 3.95 | 1/20 (5.00%) |

### Original5: 5 source groups, 42 propositions

| Policy | Branch coverage | Reference coverage | Supported retention | Removal precision | Removal recall | Removal F1 | Residual / original | TP/FP/FN/TN | Completeness /4 | Abstention |
|---|---|---|---|---|---|---|---|---|---|---|
| E1 | 5/5 | 42/42 (100.00%) | 33/33 (100.00%) | 0/0 (N/A) | 0/9 (0.00%) | 0/9 (0.00%) | 9/42 (21.43%) | 0/0/9/33 | 4 | 0/5 (0.00%) |
| E11 | 5/5 | 42/42 (100.00%) | 33/33 (100.00%) | 1/1 (100.00%) | 1/9 (11.11%) | 2/10 (20.00%) | 8/42 (19.05%) | 1/0/8/33 | 4 | 0/5 (0.00%) |
| E4 | 5/5 | 42/42 (100.00%) | 31/33 (93.94%) | 2/4 (50.00%) | 2/9 (22.22%) | 4/13 (30.77%) | 7/42 (16.67%) | 2/2/7/31 | 4 | 0/5 (0.00%) |
| E5 | 5/5 | 42/42 (100.00%) | 9/33 (27.27%) | 9/33 (27.27%) | 9/9 (100.00%) | 18/42 (42.86%) | 0/42 (0.00%) | 9/24/0/9 | 3.8 | 3/5 (60.00%) |
| E8 (candidate) | 5/5 | 42/42 (100.00%) | 30/33 (90.91%) | 6/9 (66.67%) | 6/9 (66.67%) | 12/18 (66.67%) | 3/42 (7.14%) | 6/3/3/30 | 4 | 0/5 (0.00%) |
| E9 | 5/5 | 42/42 (100.00%) | 32/33 (96.97%) | 3/4 (75.00%) | 3/9 (33.33%) | 6/13 (46.15%) | 6/42 (14.29%) | 3/1/6/32 | 4 | 0/5 (0.00%) |
| MiniCheck-adapted | 5/5 | 42/42 (100.00%) | 28/33 (84.85%) | 5/10 (50.00%) | 5/9 (55.56%) | 10/19 (52.63%) | 4/42 (9.52%) | 5/5/4/28 | 4 | 0/5 (0.00%) |

### New15: 15 source groups, 144 propositions

| Policy | Branch coverage | Reference coverage | Supported retention | Removal precision | Removal recall | Removal F1 | Residual / original | TP/FP/FN/TN | Completeness /4 | Abstention |
|---|---|---|---|---|---|---|---|---|---|---|
| E1 | 15/15 | 144/144 (100.00%) | 137/137 (100.00%) | 0/0 (N/A) | 0/7 (0.00%) | 0/7 (0.00%) | 7/144 (4.86%) | 0/0/7/137 | 3.933333333333333 | 0/15 (0.00%) |
| E11 | 15/15 | 144/144 (100.00%) | 137/137 (100.00%) | 0/0 (N/A) | 0/7 (0.00%) | 0/7 (0.00%) | 7/144 (4.86%) | 0/0/7/137 | 3.933333333333333 | 0/15 (0.00%) |
| E4 | 15/15 | 144/144 (100.00%) | 109/137 (79.56%) | 6/34 (17.65%) | 6/7 (85.71%) | 12/41 (29.27%) | 1/144 (0.69%) | 6/28/1/109 | 4 | 0/15 (0.00%) |
| E8 (candidate) | 15/15 | 144/144 (100.00%) | 124/137 (90.51%) | 6/19 (31.58%) | 6/7 (85.71%) | 12/26 (46.15%) | 1/144 (0.69%) | 6/13/1/124 | 4 | 0/15 (0.00%) |
| E9 | 15/15 | 144/144 (100.00%) | 128/137 (93.43%) | 6/15 (40.00%) | 6/7 (85.71%) | 12/22 (54.55%) | 1/144 (0.69%) | 6/9/1/128 | 4 | 0/15 (0.00%) |
| MiniCheck-adapted | 15/15 | 144/144 (100.00%) | 103/137 (75.18%) | 5/39 (12.82%) | 5/7 (71.43%) | 10/46 (21.74%) | 2/144 (1.39%) | 5/34/2/103 | 3.933333333333333 | 1/15 (6.67%) |

### QA: 7 source groups, 42 propositions

| Policy | Branch coverage | Reference coverage | Supported retention | Removal precision | Removal recall | Removal F1 | Residual / original | TP/FP/FN/TN | Completeness /4 | Abstention |
|---|---|---|---|---|---|---|---|---|---|---|
| E1 | 7/7 | 42/42 (100.00%) | 38/38 (100.00%) | 0/0 (N/A) | 0/4 (0.00%) | 0/4 (0.00%) | 4/42 (9.52%) | 0/0/4/38 | 3.857142857142857 | 0/7 (0.00%) |
| E11 | 7/7 | 42/42 (100.00%) | 38/38 (100.00%) | 0/0 (N/A) | 0/4 (0.00%) | 0/4 (0.00%) | 4/42 (9.52%) | 0/0/4/38 | 3.857142857142857 | 0/7 (0.00%) |
| E4 | 7/7 | 42/42 (100.00%) | 35/38 (92.11%) | 3/6 (50.00%) | 3/4 (75.00%) | 6/10 (60.00%) | 1/42 (2.38%) | 3/3/1/35 | 4 | 0/7 (0.00%) |
| E5 | 2/7 | 15/15 (100.00%) | 6/14 (42.86%) | 1/9 (11.11%) | 1/1 (100.00%) | 2/10 (20.00%) | 0/15 (0.00%) | 1/8/0/6 | 3.5 | 1/2 (50.00%) |
| E8 (candidate) | 7/7 | 42/42 (100.00%) | 34/38 (89.47%) | 4/8 (50.00%) | 4/4 (100.00%) | 8/12 (66.67%) | 0/42 (0.00%) | 4/4/0/34 | 4 | 0/7 (0.00%) |
| E9 | 7/7 | 42/42 (100.00%) | 35/38 (92.11%) | 2/5 (40.00%) | 2/4 (50.00%) | 4/9 (44.44%) | 2/42 (4.76%) | 2/3/2/35 | 4 | 0/7 (0.00%) |
| MiniCheck-adapted | 7/7 | 42/42 (100.00%) | 33/38 (86.84%) | 3/8 (37.50%) | 3/4 (75.00%) | 6/12 (50.00%) | 1/42 (2.38%) | 3/5/1/33 | 3.857142857142857 | 0/7 (0.00%) |

### Data2txt: 6 source groups, 86 propositions

| Policy | Branch coverage | Reference coverage | Supported retention | Removal precision | Removal recall | Removal F1 | Residual / original | TP/FP/FN/TN | Completeness /4 | Abstention |
|---|---|---|---|---|---|---|---|---|---|---|
| E1 | 6/6 | 86/86 (100.00%) | 74/74 (100.00%) | 0/0 (N/A) | 0/12 (0.00%) | 0/12 (0.00%) | 12/86 (13.95%) | 0/0/12/74 | 4 | 0/6 (0.00%) |
| E11 | 6/6 | 86/86 (100.00%) | 74/74 (100.00%) | 1/1 (100.00%) | 1/12 (8.33%) | 2/13 (15.38%) | 11/86 (12.79%) | 1/0/11/74 | 4 | 0/6 (0.00%) |
| E4 | 6/6 | 86/86 (100.00%) | 67/74 (90.54%) | 5/12 (41.67%) | 5/12 (41.67%) | 10/24 (41.67%) | 7/86 (8.14%) | 5/7/7/67 | 4 | 0/6 (0.00%) |
| E5 | 2/6 | 21/21 (100.00%) | 3/13 (23.08%) | 8/18 (44.44%) | 8/8 (100.00%) | 16/26 (61.54%) | 0/21 (0.00%) | 8/10/0/3 | 4 | 1/2 (50.00%) |
| E8 (candidate) | 6/6 | 86/86 (100.00%) | 67/74 (90.54%) | 8/15 (53.33%) | 8/12 (66.67%) | 16/27 (59.26%) | 4/86 (4.65%) | 8/7/4/67 | 4 | 0/6 (0.00%) |
| E9 | 6/6 | 86/86 (100.00%) | 69/74 (93.24%) | 7/12 (58.33%) | 7/12 (58.33%) | 14/24 (58.33%) | 5/86 (5.81%) | 7/5/5/69 | 4 | 0/6 (0.00%) |
| MiniCheck-adapted | 6/6 | 86/86 (100.00%) | 57/74 (77.03%) | 7/24 (29.17%) | 7/12 (58.33%) | 14/36 (38.89%) | 5/86 (5.81%) | 7/17/5/57 | 4 | 0/6 (0.00%) |

### Summary: 7 source groups, 58 propositions

| Policy | Branch coverage | Reference coverage | Supported retention | Removal precision | Removal recall | Removal F1 | Residual / original | TP/FP/FN/TN | Completeness /4 | Abstention |
|---|---|---|---|---|---|---|---|---|---|---|
| E1 | 7/7 | 58/58 (100.00%) | 58/58 (100.00%) | 0/0 (N/A) | 0/0 (N/A) | 0/0 (N/A) | 0/58 (0.00%) | 0/0/0/58 | 4 | 0/7 (0.00%) |
| E11 | 7/7 | 58/58 (100.00%) | 58/58 (100.00%) | 0/0 (N/A) | 0/0 (N/A) | 0/0 (N/A) | 0/58 (0.00%) | 0/0/0/58 | 4 | 0/7 (0.00%) |
| E4 | 7/7 | 58/58 (100.00%) | 38/58 (65.52%) | 0/20 (0.00%) | 0/0 (N/A) | 0/20 (0.00%) | 0/58 (0.00%) | 0/20/0/38 | 4 | 0/7 (0.00%) |
| E5 | 1/7 | 6/6 (100.00%) | 0/6 (0.00%) | 0/6 (0.00%) | 0/0 (N/A) | 0/6 (0.00%) | 0/6 (0.00%) | 0/6/0/0 | 4 | 1/1 (100.00%) |
| E8 (candidate) | 7/7 | 58/58 (100.00%) | 53/58 (91.38%) | 0/5 (0.00%) | 0/0 (N/A) | 0/5 (0.00%) | 0/58 (0.00%) | 0/5/0/53 | 4 | 0/7 (0.00%) |
| E9 | 7/7 | 58/58 (100.00%) | 56/58 (96.55%) | 0/2 (0.00%) | 0/0 (N/A) | 0/2 (0.00%) | 0/58 (0.00%) | 0/2/0/56 | 4 | 0/7 (0.00%) |
| MiniCheck-adapted | 7/7 | 58/58 (100.00%) | 41/58 (70.69%) | 0/17 (0.00%) | 0/0 (N/A) | 0/17 (0.00%) | 0/58 (0.00%) | 0/17/0/41 | 4 | 1/7 (14.29%) |

### ExtractionFallback: 2 source groups, 8 propositions

| Policy | Branch coverage | Reference coverage | Supported retention | Removal precision | Removal recall | Removal F1 | Residual / original | TP/FP/FN/TN | Completeness /4 | Abstention |
|---|---|---|---|---|---|---|---|---|---|---|
| E1 | 2/2 | 8/8 (100.00%) | 8/8 (100.00%) | 0/0 (N/A) | 0/0 (N/A) | 0/0 (N/A) | 0/8 (0.00%) | 0/0/0/8 | 4 | 0/2 (0.00%) |
| E11 | 2/2 | 8/8 (100.00%) | 8/8 (100.00%) | 0/0 (N/A) | 0/0 (N/A) | 0/0 (N/A) | 0/8 (0.00%) | 0/0/0/8 | 4 | 0/2 (0.00%) |
| E4 | 2/2 | 8/8 (100.00%) | 6/8 (75.00%) | 0/2 (0.00%) | 0/0 (N/A) | 0/2 (0.00%) | 0/8 (0.00%) | 0/2/0/6 | 4 | 0/2 (0.00%) |
| E8 (candidate) | 2/2 | 8/8 (100.00%) | 7/8 (87.50%) | 0/1 (0.00%) | 0/0 (N/A) | 0/1 (0.00%) | 0/8 (0.00%) | 0/1/0/7 | 4 | 0/2 (0.00%) |
| E9 | 2/2 | 8/8 (100.00%) | 8/8 (100.00%) | 0/0 (N/A) | 0/0 (N/A) | 0/0 (N/A) | 0/8 (0.00%) | 0/0/0/8 | 4 | 0/2 (0.00%) |
| MiniCheck-adapted | 2/2 | 8/8 (100.00%) | 4/8 (50.00%) | 0/4 (0.00%) | 0/0 (N/A) | 0/4 (0.00%) | 0/8 (0.00%) | 0/4/0/4 | 3.5 | 0/2 (0.00%) |

### NoExtractionFallback: 18 source groups, 178 propositions

| Policy | Branch coverage | Reference coverage | Supported retention | Removal precision | Removal recall | Removal F1 | Residual / original | TP/FP/FN/TN | Completeness /4 | Abstention |
|---|---|---|---|---|---|---|---|---|---|---|
| E1 | 18/18 | 178/178 (100.00%) | 162/162 (100.00%) | 0/0 (N/A) | 0/16 (0.00%) | 0/16 (0.00%) | 16/178 (8.99%) | 0/0/16/162 | 3.9444444444444446 | 0/18 (0.00%) |
| E11 | 18/18 | 178/178 (100.00%) | 162/162 (100.00%) | 1/1 (100.00%) | 1/16 (6.25%) | 2/17 (11.76%) | 15/178 (8.43%) | 1/0/15/162 | 3.9444444444444446 | 0/18 (0.00%) |
| E4 | 18/18 | 178/178 (100.00%) | 134/162 (82.72%) | 8/36 (22.22%) | 8/16 (50.00%) | 16/52 (30.77%) | 8/178 (4.49%) | 8/28/8/134 | 4 | 0/18 (0.00%) |
| E5 | 5/18 | 42/42 (100.00%) | 9/33 (27.27%) | 9/33 (27.27%) | 9/9 (100.00%) | 18/42 (42.86%) | 0/42 (0.00%) | 9/24/0/9 | 3.8 | 3/5 (60.00%) |
| E8 (candidate) | 18/18 | 178/178 (100.00%) | 147/162 (90.74%) | 12/27 (44.44%) | 12/16 (75.00%) | 24/43 (55.81%) | 4/178 (2.25%) | 12/15/4/147 | 4 | 0/18 (0.00%) |
| E9 | 18/18 | 178/178 (100.00%) | 152/162 (93.83%) | 9/19 (47.37%) | 9/16 (56.25%) | 18/35 (51.43%) | 7/178 (3.93%) | 9/10/7/152 | 4 | 0/18 (0.00%) |
| MiniCheck-adapted | 18/18 | 178/178 (100.00%) | 127/162 (78.40%) | 10/45 (22.22%) | 10/16 (62.50%) | 20/61 (32.79%) | 6/178 (3.37%) | 10/35/6/127 | 4 | 1/18 (5.56%) |

## Candidate differences and uncertainty

Differences use comparable groups. Absolute rate differences are percentage points; relative differences are undefined when the comparator is zero. Intervals resample source groups with seed16017 and2,000 replicates. These are descriptive repeatedly inspected development intervals, not significance/generalization evidence. Paired mean-query differences and micro-ratio intervals have separate definitions in analysis.json.
| Group / metric | Candidate value and95% interval | versusE1: absolute / relative | versusE4 | versusE5 |
|---|---|---|---|---|
| All/supported_retention | 90.59%; [86.90%, 93.91%] | -9.41pp / -9.41% | +8.24pp / 10.00% | N/A: incomparable coverage |
| All/removal_precision_evaluable | 42.86%; [16.67%, 61.54%] | N/A / N/A | +21.80pp / 103.57% | N/A: incomparable coverage |
| All/removal_recall_evaluable | 75.00%; [63.64%, 100.00%] | +75.00pp / N/A | +25.00pp / 50.00% | N/A: incomparable coverage |
| All/removal_f1_evaluable | 54.55%; [27.78%, 66.67%] | +54.55pp / N/A | +24.92pp / 84.09% | N/A: incomparable coverage |
| All/fixed_denominator_residual_rate | 2.15%; [0.00%, 5.49%] | -6.45pp / -75.00% | -2.15pp / -50.00% | N/A: incomparable coverage |
| Original5/supported_retention | 90.91%; [84.85%, 97.06%] | -9.09pp / -9.09% | -3.03pp / -3.23% | +63.64pp / 233.33% |
| Original5/removal_precision_evaluable | 66.67%; [50.00%, 80.00%] | N/A / N/A | +16.67pp / 33.33% | +39.39pp / 144.44% |
| Original5/removal_recall_evaluable | 66.67%; [57.14%, 100.00%] | +66.67pp / N/A | +44.44pp / 200.00% | -33.33pp / -33.33% |
| Original5/removal_f1_evaluable | 66.67%; [66.67%, 66.67%] | +66.67pp / N/A | +35.90pp / 116.67% | +23.81pp / 55.56% |
| Original5/fixed_denominator_residual_rate | 7.14%; [0.00%, 16.98%] | -14.29pp / -66.67% | -9.52pp / -57.14% | +7.14pp / N/A |

The common reference population is derived from normalized propositions, whose semantic fidelity is not yet human validated. Exact final text/output ranges establish literal representation, not entailment. In E11, survival certificates establish exact source substrings; unextracted content and sentence-fragment implications remain limitations. The original42claims are additionally rescored under frozen Phase1 labels in original5-frozen-reference.json. Differences across reference versions must not be attributed to correction changes.

Original5 E4 uses the historical prompt and task representation as well as the older model, so its E8 comparison changes multiple factors. New15 E4 and E8 share the current ordinary prompt/full task and isolate the model change. E8/E9 isolate structured alignment on all20. Do not describe the All20 historical difference as a pure model effect. reference-drift.json quantifies old/revised Gemma2 versus new Gemma3 reference transitions without calling them adjudicated mistakes.

## Detection and localization against original human spans

Character metrics use unions of original-response intervals. Exact spans require exact interval equality. Overlap metrics use maximum one-to-one bipartite matching at IoU.1 and.5; one gold interval cannot produce multiple true positives. Clean-response false-positive counts are reported. Claim/source-overlap results are explicitly a projection proxy, not human truth for normalized claims.


Descriptive supported-retention/residual frontiers, requiring full branch coverage: {"All": ["E11", "E8", "E9"], "Original5": ["E11", "E5", "E8", "E9"], "New15": ["E1", "E11", "E9"], "QA": ["E1", "E11", "E4", "E8"], "Data2txt": ["E11", "E8", "E9"], "Summary": ["E1", "E11"]}. These two-dimensional frontiers do not select a winner; removal precision, utility, qualification and cost remain necessary.

### Original-response detection: All

| Policy | Response F1 | Character P | Character R | Character F1 | Exact-span P / R / F1 | Overlap F1 IoU.1 / .5 | Clean false positives |
|---|---|---|---|---|---|---|---|
| E10 | 8/21 (38.10%) | 116/5294 (2.19%) | 116/496 (23.39%) | 232/5790 (4.01%) | 0.00% / 0.00% / 0.00% | 12.77% / 4.26% | 10/13 |
| E11 | 2/8 (25.00%) | 36/203 (17.73%) | 36/496 (7.26%) | 72/699 (10.30%) | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% | 0/13 |
| E4 | 12/20 (60.00%) | 319/4122 (7.74%) | 319/496 (64.31%) | 638/4618 (13.82%) | 0.00% / 0.00% / 0.00% | 19.51% / 4.88% | 7/13 |
| E8 | 8/13 (61.54%) | 117/1135 (10.31%) | 117/496 (23.59%) | 234/1631 (14.35%) | 0.00% / 0.00% / 0.00% | 33.33% / 0.00% | 2/13 |
| E9 | 8/13 (61.54%) | 269/1015 (26.50%) | 269/496 (54.23%) | 538/1511 (35.61%) | 0.00% / 0.00% / 0.00% | 31.58% / 10.53% | 2/13 |
| MiniCheck-adapted | 14/23 (60.87%) | 405/6114 (6.62%) | 405/496 (81.65%) | 810/6610 (12.25%) | 0.00% / 0.00% / 0.00% | 22.64% / 3.77% | 9/13 |

### Original-response detection: QA

| Policy | Response F1 | Character P | Character R | Character F1 | Exact-span P / R / F1 | Overlap F1 IoU.1 / .5 | Clean false positives |
|---|---|---|---|---|---|---|---|
| E10 | 2/7 (28.57%) | 28/1104 (2.54%) | 28/288 (9.72%) | 56/1392 (4.02%) | 0.00% / 0.00% / 0.00% | 18.18% / 18.18% | 4/5 |
| E11 | 0/2 (0.00%) | 0/0 (N/A) | 0/288 (0.00%) | 0/288 (0.00%) | N/A / 0.00% / 0.00% | 0.00% / 0.00% | 0/5 |
| E4 | 4/6 (66.67%) | 181/902 (20.07%) | 181/288 (62.85%) | 362/1190 (30.42%) | 0.00% / 0.00% / 0.00% | 25.00% / 25.00% | 2/5 |
| E8 | 2/4 (50.00%) | 29/420 (6.90%) | 29/288 (10.07%) | 58/708 (8.19%) | 0.00% / 0.00% / 0.00% | 50.00% / 0.00% | 1/5 |
| E9 | 2/3 (66.67%) | 181/181 (100.00%) | 181/288 (62.85%) | 362/469 (77.19%) | 0.00% / 0.00% / 0.00% | 66.67% / 66.67% | 0/5 |
| MiniCheck-adapted | 4/8 (50.00%) | 210/1304 (16.10%) | 210/288 (72.92%) | 420/1592 (26.38%) | 0.00% / 0.00% / 0.00% | 40.00% / 20.00% | 4/5 |

### Original-response detection: Data2txt

| Policy | Response F1 | Character P | Character R | Character F1 | Exact-span P / R / F1 | Overlap F1 IoU.1 / .5 | Clean false positives |
|---|---|---|---|---|---|---|---|
| E10 | 6/7 (85.71%) | 88/2349 (3.75%) | 88/101 (87.13%) | 176/2450 (7.18%) | 0.00% / 0.00% / 0.00% | 21.05% / 0.00% | 1/3 |
| E11 | 2/4 (50.00%) | 36/203 (17.73%) | 36/101 (35.64%) | 72/304 (23.68%) | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% | 0/3 |
| E4 | 4/8 (50.00%) | 37/872 (4.24%) | 37/101 (36.63%) | 74/973 (7.61%) | 0.00% / 0.00% / 0.00% | 15.38% / 0.00% | 3/3 |
| E8 | 6/6 (100.00%) | 88/543 (16.21%) | 88/101 (87.13%) | 176/644 (27.33%) | 0.00% / 0.00% / 0.00% | 40.00% / 0.00% | 0/3 |
| E9 | 6/8 (75.00%) | 88/834 (10.55%) | 88/101 (87.13%) | 176/935 (18.82%) | 0.00% / 0.00% / 0.00% | 30.77% / 0.00% | 2/3 |
| MiniCheck-adapted | 6/9 (66.67%) | 88/2497 (3.52%) | 88/101 (87.13%) | 176/2598 (6.77%) | 0.00% / 0.00% / 0.00% | 16.00% / 0.00% | 3/3 |

### Original-response detection: Summary

| Policy | Response F1 | Character P | Character R | Character F1 | Exact-span P / R / F1 | Overlap F1 IoU.1 / .5 | Clean false positives |
|---|---|---|---|---|---|---|---|
| E10 | 0/7 (0.00%) | 0/1841 (0.00%) | 0/107 (0.00%) | 0/1948 (0.00%) | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% | 5/5 |
| E11 | 0/2 (0.00%) | 0/0 (N/A) | 0/107 (0.00%) | 0/107 (0.00%) | N/A / 0.00% / 0.00% | 0.00% / 0.00% | 0/5 |
| E4 | 4/6 (66.67%) | 101/2348 (4.30%) | 101/107 (94.39%) | 202/2455 (8.23%) | 0.00% / 0.00% / 0.00% | 20.00% / 0.00% | 2/5 |
| E8 | 0/3 (0.00%) | 0/172 (0.00%) | 0/107 (0.00%) | 0/279 (0.00%) | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% | 1/5 |
| E9 | 0/2 (0.00%) | 0/0 (N/A) | 0/107 (0.00%) | 0/107 (0.00%) | N/A / 0.00% / 0.00% | 0.00% / 0.00% | 0/5 |
| MiniCheck-adapted | 4/6 (66.67%) | 107/2313 (4.63%) | 107/107 (100.00%) | 214/2420 (8.84%) | 0.00% / 0.00% / 0.00% | 22.22% / 0.00% | 2/5 |

### Original-response detection: Original5

| Policy | Response F1 | Character P | Character R | Character F1 | Exact-span P / R / F1 | Overlap F1 IoU.1 / .5 | Clean false positives |
|---|---|---|---|---|---|---|---|
| E10 | 6/8 (75.00%) | 116/1858 (6.24%) | 116/117 (99.15%) | 232/1975 (11.75%) | 0.00% / 0.00% / 0.00% | 33.33% / 11.11% | 2/2 |
| E11 | 2/4 (50.00%) | 36/203 (17.73%) | 36/117 (30.77%) | 72/320 (22.50%) | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% | 0/2 |
| E4 | 4/5 (80.00%) | 37/402 (9.20%) | 37/117 (31.62%) | 74/519 (14.26%) | 0.00% / 0.00% / 0.00% | 22.22% / 0.00% | 0/2 |
| E8 | 6/6 (100.00%) | 117/671 (17.44%) | 117/117 (100.00%) | 234/788 (29.70%) | 0.00% / 0.00% / 0.00% | 60.00% / 0.00% | 0/2 |
| E9 | 4/5 (80.00%) | 88/436 (20.18%) | 88/117 (75.21%) | 176/553 (31.83%) | 0.00% / 0.00% / 0.00% | 44.44% / 0.00% | 0/2 |
| MiniCheck-adapted | 6/6 (100.00%) | 117/1385 (8.45%) | 117/117 (100.00%) | 234/1502 (15.58%) | 0.00% / 0.00% / 0.00% | 40.00% / 0.00% | 0/2 |

Per-hallucination-category character recall, all original label attributes, exact source offsets, detector outputs and raw per-response metrics are saved in analysis/result JSON. Category-specific recall does not pretend predictions of another category are false positives. The previous Phase1.5 finer-localizer regression remains excluded. New E10 quotes are evaluated independently from atomic projection; no response offsets are transferred to corrected text.

MiniCheck binary authored qualification: 30/32 correct, 32/32 evaluable; non-support confusion {'tp': 15, 'fp': 1, 'fn': 1, 'tn': 15, 'precision': {'numerator': 15, 'denominator': 16, 'value': 0.9375}, 'recall': {'numerator': 15, 'denominator': 16, 'value': 0.9375}, 'f1': {'numerator': 30, 'denominator': 32, 'value': 0.9375}}. This binary relation collapses UNSUPPORTED/CONTRADICTED/UNCERTAIN and is not directly comparable to four-state verifier accuracy. Adapted windows and fixed.5cutoff are not calibrated on these responses.

## Extraction fidelity and explicit failures

| Variant | Completed /20 | Claims | Mean source-character coverage proxy | Exact duplicates |12fixture marker passes |
|---|---|---|---|---|---|
| phi | 18/20 | 176 | 0.811 | 0 | 9/12 |
| qwen3 | 18/20 | 228 | 0.863 | 0 | 10/12 |

There are 2 common-population fallback records: ragtruth_14538, ragtruth_3880. Exact original source sentences replace only empty/failed extraction in a versioned common-v2 population. Old common-v1 and failed outputs remain intact. All20records remain visible. These fallback sentences are not claimed atomic; fallback-stratified sensitivity is required before interpreting claim-level quality. No model verdict or human span determines fallback.

The additional12authored extraction cases span all three tasks and test negation, conditions, quantifiers, attribution, unknown structured values, units, percentages, entity relations, temporal binding, modality and comparison. Marker/coverage/duplicate/offset metrics are proxies, not semantic fidelity, atomicity or completeness scores. A marker can appear somewhere while being attached to the wrong proposition. Broader natural20output comparison and two-reviewer fidelity forms are prepared; genuine adjudication is pending. Fewer claims never imply fewer hallucinations.

The guard failure is partly an implementation limitation: a modal in one clause was applied to a separate recommendation/relative-clause proposition. The isolated v2 guard replays four saved rejected outputs with zero new model calls, routing ambiguous modal scope to REVIEW_REQUIRED. It still rejects a lost modal from an unambiguous single clause. This diagnostic does not replace the active frozen population or establish semantic fidelity; original failed variants and fallback controls remain intact.

## Actual answer utility and task compliance

Answer relevance/completeness/faithfulness/coherence/usefulness are automated full-original-task judgments, not factual correctness. Identical answer strings are scored once per record with opaque IDs; no policy/primary verdicts reach the judge. General correctness and newly introduced semantic errors require human review. E11 structurally adds no characters from outside source except explicit full abstention text, but deletion can damage syntax or pragmatic meaning. Word-limit checks are deterministic whitespace-word estimates; format/content adequacy remains human-pending.

| Policy | Relevant /4 | Coherent /4 | Useful /4 | Word-limit passes / eligible | Rubric coverage |
|---|---|---|---|---|---|
| E1 | 4.00 | 4.00 | 3.95 | 10/13 | 20/20 |
| E11 | 4.00 | 4.00 | 3.95 | 10/13 | 20/20 |
| E4 | 4.00 | 4.00 | 4.00 | 12/13 | 20/20 |
| E5 | 4.00 | 4.00 | 4.00 | 1/3 | 5/5 |
| E8 | 4.00 | 4.00 | 4.00 | 11/13 | 20/20 |
| E9 | 4.00 | 4.00 | 4.00 | 11/13 | 20/20 |
| MiniCheck-adapted | 4.00 | 4.00 | 4.00 | 9/13 | 20/20 |

## Representative observed cases

These cases are source-grounded diagnostic traces, not invented human claim judgments. Inspect the complete task/evidence before judging normalized proposition correctness.

**Detected original human span: ragtruth_8655 (Data2txt)** — E8 predicted spans [[905, 1108]]; original gold spans [(973, 990, 'Evident Baseless Info'), (996, 1015, 'Evident Baseless Info')]; E11 deleted [[905, 1108]]. Original response and every evidence/claim/verdict are retained in result.json.
Original human-marked excerpt: “good food options”.
Proposition C-b91b5092871692e80efa4f0d: “Fox Wine has a pleasant ambiance, good food options, and Wi-Fi availability.” — E8 CONTRADICTED. Evidence rationale: The claim states Fox Wine has a pleasant ambiance, good food options, and Wi-Fi availability. However, the evidence shows the ambiance is explicitly described as lacking all listed categories (casual, classy, divey, etc.), with no mention of pleasant ambiance. Food options are not addressed in detail, and Wi-Fi availability is missing entirely from the data.

**Missed original human span: ragtruth_6306 (Data2txt)** — E8 predicted spans [[384, 491]]; original gold spans [(274, 287, 'Evident Baseless Info')]; E11 deleted []. Original response and every evidence/claim/verdict are retained in result.json.
Original human-marked excerpt: “a parking lot”.
Proposition C-cdf521c4f78ef95bfa4f5923: “Reunion Kitchen + Drink is not described as romantic.” — E8 CONTRADICTED. Evidence rationale: The claim states Reunion Kitchen + Drink is not described as romantic. However, the evidence shows the ambiance includes 'romantic' as true (V0001), indicating it is described as romantic. This directly contradicts the claim.

**Clean response falsely flagged: ragtruth_2807 (Summary)** — E8 predicted spans [[0, 172]]; original gold spans []; E11 deleted []. Original response and every evidence/claim/verdict are retained in result.json.
Proposition C-d4ef65caeaa441b478cd6260: “Two TSA agents at Denver International Airport conspired to sexually assault attractive male passengers.” — E8 CONTRADICTED. Evidence rationale: The claim states 'sexually assault', but the evidence describes 'grope' and 'touching front groin area and buttocks'—a violation of policy, not full sexual assault. The scheme involved conspired patdowns, not assault. The term 'sexually assault' is unsupported by evidence, which lacks explicit sexual assault, and instead describes misconduct. Thus, the claim

**Source-preserving correction: ragtruth_8655 (Data2txt)** — E8 predicted spans [[905, 1108]]; original gold spans [(973, 990, 'Evident Baseless Info'), (996, 1015, 'Evident Baseless Info')]; E11 deleted [[905, 1108]]. Original response and every evidence/claim/verdict are retained in result.json.
Original human-marked excerpt: “good food options”.
Proposition C-b91b5092871692e80efa4f0d: “Fox Wine has a pleasant ambiance, good food options, and Wi-Fi availability.” — E8 CONTRADICTED. Evidence rationale: The claim states Fox Wine has a pleasant ambiance, good food options, and Wi-Fi availability. However, the evidence shows the ambiance is explicitly described as lacking all listed categories (casual, classy, divey, etc.), with no mention of pleasant ambiance. Food options are not addressed in detail, and Wi-Fi availability is missing entirely from the data.

## Computational performance

Controlled run: 811 recorded LLM calls, 811 with full-GPU checks before and after; sampled device peak 5.702GiB. Qualification/extraction/MiniCheck costs are separate artifacts. No original-response generation or retrieval was performed. Device-wide sampled memory is not exclusive allocation and may miss unsampled peaks.

| Stage | Calls including retries | Call seconds |
|---|---|---|
| E10 | 28 | 115.27 |
| E4 | 144 | 264.42 |
| E8 | 187 | 532.72 |
| E9 | 186 | 791.98 |
| answer_evaluation | 70 | 212.71 |
| baseline_answer_evaluation | 10 | 36.27 |
| independent | 186 | 545.88 |

## Provisional objective check

These numerical checks use diagnostic references. Passing a number would not override failed critical qualification or pending human validation.

| Objective | Proposed target | Observed candidate | Numerical target met |
|---|---|---|---|
| supported_retention | 95.00% | 90.59% | False |
| removal_precision_evaluable | 90.00% | 42.86% | False |
| removal_recall_evaluable | 80.00% | 75.00% | False |
| removal_f1_evaluable | 85.00% | 54.55% | False |
| Original-response characterF1 |70%|14.35%|False|
|Critical semantic qualification|No unresolved failures|Unresolved|False|
|Human validation|Actual independent judgments|Pending|False|

Per-record verification time, per-call token throughput/load time, before/after placement, stage elapsed/load/unload and GPU-utilization samples are persisted. Single RTX3050Laptop6GiB residency is enforced sequentially; CPU inference fallback is prohibited. CPU tokenization, I/O and lightweight bookkeeping remain necessary. Specialized MiniCheck uses CUDA batch1 and explicit covering2048token windows; its binary score cannot substitute for a contradiction verdict. It is an adapted baseline, not a reproduction of published headline results.

## Research questions and remaining limits

RQ1: atomic detection is measured against original human spans but remains limited by extraction and coarse projection; normalized-claim human truth is pending. RQ2: structured alignment is worse on fixed qualification; natural E8/E9 comparisons are diagnostic, with all failures retained. RQ3: preservation–mitigation tables and actual answer checks expose deletion/abstention costs; no automated reference alone establishes correction reliability. RQ4: per-task character/exact/overlap metrics isolate direct quotes from classification/projection; failed historical localizers remain excluded.

No method is promoted because it merely retains everything, deletes everything, or yields favorable judge labels. Critical capability failures, authored-reference ambiguity, evaluator instability, mixed atomic/sentence fallback, incomplete semantic coverage, one hardware/seed and small inspected development groups prevent a scientific-readiness claim. Corrected answers need actual two-reviewer assessment and adjudication. Do not introduce extra retrieval, unconditional voting, unsupported factual rewriting or arbitrary confidence thresholds to hide these limits.

## Reproducibility and next human action

`execution-progress.json` and `progress.json` record successful steps, failed attempts, exact commands/logs and next action. RunStore stage payloads are immutable and checksum-verified. `phase16_execute.py` skips completed steps and resumes pending operations under exact manifests. `phase16_validate.py` verifies historical hashes, all20records, original42IDs, actual output/source certificates, metric recomputation, GPU checks and actual completed-run resume without new calls. Source ZIP/hash inventories and dependency/test/dashboard results are under validation. A dirty Git tree requires the snapshot, not just HEAD. No clean-host or stochastic-repeatability claim is made.

Use `.venv\Scripts\python.exe -m streamlit run dashboard/app.py` to open the saved-data observatory, then choose phase16-comparison-v1. Navigation does not infer. Historical FiQA and earlier RAGTruth runs remain accessible.

Human action: two independent reviewers complete human-review-v1/reviewer-A/B-claims.jsonl and human-answers-v1 answer/fidelity forms. Keep ADMIN files private. Run phase16_annotation_workflow.py / phase16_answer_review.py for validation/agreement and blank disagreement tasks; a real adjudicator supplies reasons and exact evidence. phase16_import_adjudication.py imports actual resolved claim labels without altering original model outputs. No annotation has been fabricated.

Pilot50, final300 and laboratory deployment remain unexecuted and unauthorized. Stop here for review; resolve human/capability blockers and freeze a defensible protocol before any scaling authorization.


## Method selection and answer-judge failure audit

E8 (ordinary Qwen3) is the provisional development method, not a qualified method for scaling. It uses the simpler contract and achieves 12/16 error removals versus E9's 9/16, removal F1 54.55% versus 51.43%, and qualification 25/32 versus 20/32. E9 is a meaningful alternative: supported retention is 160/170 (94.12%) versus E8's 154/170 (90.59%), and original human-span character F1 is 35.61% versus 14.35%. Thus neither dominates; selecting E8 prioritizes mitigation and the stronger semantic qualification result without additional structural complexity. No post-hoc weighted aggregate or significance claim resolves this tradeoff. On the new fifteen, both remove 6/7 judged errors, with E9 losing nine supported propositions versus E8's thirteen. That subset favors further investigation of E9, not a universal E8-superiority claim.

E11 removes only 1/16 judged errors despite retaining every supported proposition, so preservation alone does not justify it. MiniCheck removes 10/16 but loses 39/170 supported propositions; its 30/32 binary qualification does not transfer to safe deletion. E10's character F1 of 4.01% and clean-response false positives on 10/13 reject it as a reliable localizer. E5 remains a historical five-record comparison only.

The saved answer-judge probe (answer-judge-probe-v1/bias.json) completed all three stages and ten calls. In both ordering seeds, the judge gives the abstention completeness/usefulness 4/4 and the factually wrong answer usefulness 4/4. Wrong-answer faithfulness varies from 1 to 3; identical answer copies both receive all fours. Concise and verbose correct examples tie. This tiny authored probe cannot estimate population bias, but it demonstrates that near-ceiling utility/completeness in the main comparison is not evidence of successful preservation or factual correction. These rubric scores are descriptive artifacts only and were excluded from the candidate-selection justification. Real independent answer review remains necessary.

## Phase 1.6 final engineering closeout

All 55 GPU-enabled tests passed with zero skips/failures/errors; one upstream Starlette/AnyIO deprecation warning remains. Dependency checking found no broken requirements. All 45 saved-data dashboard checks passed across fifteen views and the three task filters; historical dashboard validation separately passed 47 checks. PowerShell reported Streamlit bare-mode warnings as native stderr during dashboard validation; the structured validation artifact records every rendering check as passed.

All 23 final reproducibility checks passed. The 187 historical artifact hashes remain unchanged; all 65 recovered checkpoints and 559 parent raw events match. An actual completed-run resume preserved all 140 stage checksums, 801 raw events, result and telemetry hashes, with no additional inference. All 1,212 recorded LLM calls across the qualification, extraction, controlled comparison, baseline answer scoring and judge probe have full-GPU placement checks. MiniCheck tensor inference is recorded separately and is not included in that LLM-call count. The controlled comparison plus baseline answer scoring accounts for 811 calls. E8 verification took 532.72 call-seconds versus E9's 791.98 on the same twenty records; this excludes stage overhead and is not a generalized speed benchmark.

Human review remains pending: 42 claim items, 80 distinct answer items and 40 extraction-fidelity items, each prepared for two reviewers, with zero real annotations. The answer-judge abstention/incorrect-answer probe exposes unreliable utility ratings; those scores cannot establish success. E8 is a provisional research choice only. No tested instruction contract passes critical qualification. Pilot50, final300 and laboratory execution remain unstarted and unauthorized.

Evidence: results/development/phase16/final-tests.xml, dashboard-final-validation.json, dashboard-historical-validation.json, validation/validation.json and validation/source-sha256.json. The source ZIP captures the dirty working tree, including these final documents. This establishes local checkpoint reproducibility, not clean-host installation or stochastic replication.
