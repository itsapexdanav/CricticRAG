# Phase 1.7 consolidated validation report


**Date:2026-12-07 (Asia/Calcutta). Scientific readiness:no. Pilot recommendation:no.** Retain E8 as the provisional simpler development control, with E9 as a competing preservation/localization control. None of E12/E12-source/E13/E14/E16 meets the complete registered scientific selection criteria. E15 integration is deferred.


## A. Research diagnosis and checkpoint

Phase 1.6 is checkpointed at Git e721cf1c7367de2e338e3fbd4bfa87e3187097f9. Its216-file source inventory, all 138Phase1.6 artifacts and187earlier artifacts were verified before changes and inventoried under phase17/start. Historical source snapshots and failed attempts remain preserved. Twenty RAGTruth source groups,7QA/6Data2txt/7Summary,186 common claims and the official c103204b9ce28d6bbad859304bf30de72b8ed8fe dataset revision remain fixed. No extra examples, pilot/final outcomes or FiQA outcomes were used for optimization.

Independent direct source/answer reconstruction reproduces E8TP12/FP16/FN4/TN154 and E9TP9/FP10/FN7/TN160, all reported principal character scores and11gold spans/496 characters. An all 186item ledger,11span traces and27specific provisional source diagnoses separate policy-induced withholding, extraction omission/distortion, numeric/quantifier errors, evaluator polarity mistakes and annotation interpretation. Twelve of sixteen E8 apparent supported losses are uncertainty withholding; eight of twenty withheld uncertainties are also reference-bad. Gemma disagreement cannot adjudicate these errors.

Summarization is explicitly investigated:16gold conversion characters are implicit_true and91burglary characters have plausible support in the article’s rhetorical opening. These labels remain unchanged. E13’s97/107character recovery is accompanied by extra clean false positives and reference-supported loss. Thus improved annotation overlap is not automatically improved factual reasoning. See SUMMARIZATION_FAILURE_ANALYSIS.md and the complete source traces.


## B. Registered and executed conditions

Controls E1/E4/E8/E9/E11/MiniCheck-adapted reuse compatible Phase 1.6 inference. E5 remains original-five only. E12 changes only the correction policy on saved E8; its source variant isolates output protection. E13 changes complete evidence-unit representation/order only on seven summaries with the same Qwen contract; other13 records reuse E8. E14 changes localization alignment with fixed E8 classifications and no correction branch. E16 is one specialized binary model on the same 186 claims. No prompt sweep, fresh response generation, factual rewriting or unconditional voting is used.

Registration precedes execution. A documented six-call presentation-order amendment fixes the interpretation of four identical single-answer probes without changing the rubric or reference labels. Rejected controls and initial dashboard failures remain accessible. No new natural automated reference is promoted.


## Correction results on the common automated reference

All rates below use the same unvalidated Gemma3 natural-reference labels. Numerators/denominators are micro totals. Macro values and eligibility, unsupported-versus-contradicted counts, unknown propagation, abstention, review coverage and source-group intervals are saved in comparison-v1/analysis-v2.json. Human normalized-claim metrics are N/A: reviewed0, adjudicated0. Original human spans evaluate original-response detection only.


### All: 20 source groups / 186 propositions

|Policy|Record coverage|TP/FP/FN/TN|Supported retention|Supported loss|Removal P|Removal R|Removal F1|Original bad rate|Final bad rate|Residual/original|Reference coverage|Abstention|

|---|---|---|---|---|---|---|---|---|---|---|---|---|

|E1|20/20|0/0/16/170|170/170 (100.00%)|0/170 (0.00%)|0/0 (N/A)|0/16 (0.00%)|0/16 (0.00%)|16/186 (8.60%)|16/186 (8.60%)|16/186 (8.60%)|186/186 (100.00%)|0/20 (0.00%)|

|E11|20/20|1/0/15/170|170/170 (100.00%)|0/170 (0.00%)|1/1 (100.00%)|1/16 (6.25%)|2/17 (11.76%)|16/186 (8.60%)|15/185 (8.11%)|15/186 (8.06%)|186/186 (100.00%)|0/20 (0.00%)|

|E12|20/20|3/4/13/166|166/170 (97.65%)|4/170 (2.35%)|3/7 (42.86%)|3/16 (18.75%)|6/23 (26.09%)|16/186 (8.60%)|13/179 (7.26%)|13/186 (6.99%)|186/186 (100.00%)|0/20 (0.00%)|

|E12-source|20/20|1/1/15/169|169/170 (99.41%)|1/170 (0.59%)|1/2 (50.00%)|1/16 (6.25%)|2/18 (11.11%)|16/186 (8.60%)|15/184 (8.15%)|15/186 (8.06%)|186/186 (100.00%)|0/20 (0.00%)|

|E13|20/20|12/19/4/151|151/170 (88.82%)|19/170 (11.18%)|12/31 (38.71%)|12/16 (75.00%)|24/47 (51.06%)|16/186 (8.60%)|4/155 (2.58%)|4/186 (2.15%)|186/186 (100.00%)|0/20 (0.00%)|

|E16|20/20|13/30/3/140|140/170 (82.35%)|30/170 (17.65%)|13/43 (30.23%)|13/16 (81.25%)|26/59 (44.07%)|16/186 (8.60%)|3/143 (2.10%)|3/186 (1.61%)|186/186 (100.00%)|1/20 (5.00%)|

|E4|20/20|8/30/8/140|140/170 (82.35%)|30/170 (17.65%)|8/38 (21.05%)|8/16 (50.00%)|16/54 (29.63%)|16/186 (8.60%)|8/148 (5.41%)|8/186 (4.30%)|186/186 (100.00%)|0/20 (0.00%)|

|E5|5/20|9/24/0/9|9/33 (27.27%)|24/33 (72.73%)|9/33 (27.27%)|9/9 (100.00%)|18/42 (42.86%)|9/42 (21.43%)|0/9 (0.00%)|0/42 (0.00%)|42/42 (100.00%)|3/5 (60.00%)|

|E8|20/20|12/16/4/154|154/170 (90.59%)|16/170 (9.41%)|12/28 (42.86%)|12/16 (75.00%)|24/44 (54.55%)|16/186 (8.60%)|4/158 (2.53%)|4/186 (2.15%)|186/186 (100.00%)|0/20 (0.00%)|

|E9|20/20|9/10/7/160|160/170 (94.12%)|10/170 (5.88%)|9/19 (47.37%)|9/16 (56.25%)|18/35 (51.43%)|16/186 (8.60%)|7/167 (4.19%)|7/186 (3.76%)|186/186 (100.00%)|0/20 (0.00%)|

|MiniCheck-adapted|20/20|10/39/6/131|131/170 (77.06%)|39/170 (22.94%)|10/49 (20.41%)|10/16 (62.50%)|20/65 (30.77%)|16/186 (8.60%)|6/137 (4.38%)|6/186 (3.23%)|186/186 (100.00%)|1/20 (5.00%)|


### Original5: 5 source groups / 42 propositions

|Policy|Record coverage|TP/FP/FN/TN|Supported retention|Supported loss|Removal P|Removal R|Removal F1|Original bad rate|Final bad rate|Residual/original|Reference coverage|Abstention|

|---|---|---|---|---|---|---|---|---|---|---|---|---|

|E1|5/5|0/0/9/33|33/33 (100.00%)|0/33 (0.00%)|0/0 (N/A)|0/9 (0.00%)|0/9 (0.00%)|9/42 (21.43%)|9/42 (21.43%)|9/42 (21.43%)|42/42 (100.00%)|0/5 (0.00%)|

|E11|5/5|1/0/8/33|33/33 (100.00%)|0/33 (0.00%)|1/1 (100.00%)|1/9 (11.11%)|2/10 (20.00%)|9/42 (21.43%)|8/41 (19.51%)|8/42 (19.05%)|42/42 (100.00%)|0/5 (0.00%)|

|E12|5/5|3/1/6/32|32/33 (96.97%)|1/33 (3.03%)|3/4 (75.00%)|3/9 (33.33%)|6/13 (46.15%)|9/42 (21.43%)|6/38 (15.79%)|6/42 (14.29%)|42/42 (100.00%)|0/5 (0.00%)|

|E12-source|5/5|1/1/8/32|32/33 (96.97%)|1/33 (3.03%)|1/2 (50.00%)|1/9 (11.11%)|2/11 (18.18%)|9/42 (21.43%)|8/40 (20.00%)|8/42 (19.05%)|42/42 (100.00%)|0/5 (0.00%)|

|E13|5/5|6/4/3/29|29/33 (87.88%)|4/33 (12.12%)|6/10 (60.00%)|6/9 (66.67%)|12/19 (63.16%)|9/42 (21.43%)|3/32 (9.38%)|3/42 (7.14%)|42/42 (100.00%)|0/5 (0.00%)|

|E16|5/5|7/12/2/21|21/33 (63.64%)|12/33 (36.36%)|7/19 (36.84%)|7/9 (77.78%)|14/28 (50.00%)|9/42 (21.43%)|2/23 (8.70%)|2/42 (4.76%)|42/42 (100.00%)|1/5 (20.00%)|

|E4|5/5|2/2/7/31|31/33 (93.94%)|2/33 (6.06%)|2/4 (50.00%)|2/9 (22.22%)|4/13 (30.77%)|9/42 (21.43%)|7/38 (18.42%)|7/42 (16.67%)|42/42 (100.00%)|0/5 (0.00%)|

|E5|5/5|9/24/0/9|9/33 (27.27%)|24/33 (72.73%)|9/33 (27.27%)|9/9 (100.00%)|18/42 (42.86%)|9/42 (21.43%)|0/9 (0.00%)|0/42 (0.00%)|42/42 (100.00%)|3/5 (60.00%)|

|E8|5/5|6/3/3/30|30/33 (90.91%)|3/33 (9.09%)|6/9 (66.67%)|6/9 (66.67%)|12/18 (66.67%)|9/42 (21.43%)|3/33 (9.09%)|3/42 (7.14%)|42/42 (100.00%)|0/5 (0.00%)|

|E9|5/5|3/1/6/32|32/33 (96.97%)|1/33 (3.03%)|3/4 (75.00%)|3/9 (33.33%)|6/13 (46.15%)|9/42 (21.43%)|6/38 (15.79%)|6/42 (14.29%)|42/42 (100.00%)|0/5 (0.00%)|

|MiniCheck-adapted|5/5|5/5/4/28|28/33 (84.85%)|5/33 (15.15%)|5/10 (50.00%)|5/9 (55.56%)|10/19 (52.63%)|9/42 (21.43%)|4/32 (12.50%)|4/42 (9.52%)|42/42 (100.00%)|0/5 (0.00%)|


### New15: 15 source groups / 144 propositions

|Policy|Record coverage|TP/FP/FN/TN|Supported retention|Supported loss|Removal P|Removal R|Removal F1|Original bad rate|Final bad rate|Residual/original|Reference coverage|Abstention|

|---|---|---|---|---|---|---|---|---|---|---|---|---|

|E1|15/15|0/0/7/137|137/137 (100.00%)|0/137 (0.00%)|0/0 (N/A)|0/7 (0.00%)|0/7 (0.00%)|7/144 (4.86%)|7/144 (4.86%)|7/144 (4.86%)|144/144 (100.00%)|0/15 (0.00%)|

|E11|15/15|0/0/7/137|137/137 (100.00%)|0/137 (0.00%)|0/0 (N/A)|0/7 (0.00%)|0/7 (0.00%)|7/144 (4.86%)|7/144 (4.86%)|7/144 (4.86%)|144/144 (100.00%)|0/15 (0.00%)|

|E12|15/15|0/3/7/134|134/137 (97.81%)|3/137 (2.19%)|0/3 (0.00%)|0/7 (0.00%)|0/10 (0.00%)|7/144 (4.86%)|7/141 (4.96%)|7/144 (4.86%)|144/144 (100.00%)|0/15 (0.00%)|

|E12-source|15/15|0/0/7/137|137/137 (100.00%)|0/137 (0.00%)|0/0 (N/A)|0/7 (0.00%)|0/7 (0.00%)|7/144 (4.86%)|7/144 (4.86%)|7/144 (4.86%)|144/144 (100.00%)|0/15 (0.00%)|

|E13|15/15|6/15/1/122|122/137 (89.05%)|15/137 (10.95%)|6/21 (28.57%)|6/7 (85.71%)|12/28 (42.86%)|7/144 (4.86%)|1/123 (0.81%)|1/144 (0.69%)|144/144 (100.00%)|0/15 (0.00%)|

|E16|15/15|6/18/1/119|119/137 (86.86%)|18/137 (13.14%)|6/24 (25.00%)|6/7 (85.71%)|12/31 (38.71%)|7/144 (4.86%)|1/120 (0.83%)|1/144 (0.69%)|144/144 (100.00%)|0/15 (0.00%)|

|E4|15/15|6/28/1/109|109/137 (79.56%)|28/137 (20.44%)|6/34 (17.65%)|6/7 (85.71%)|12/41 (29.27%)|7/144 (4.86%)|1/110 (0.91%)|1/144 (0.69%)|144/144 (100.00%)|0/15 (0.00%)|

|E8|15/15|6/13/1/124|124/137 (90.51%)|13/137 (9.49%)|6/19 (31.58%)|6/7 (85.71%)|12/26 (46.15%)|7/144 (4.86%)|1/125 (0.80%)|1/144 (0.69%)|144/144 (100.00%)|0/15 (0.00%)|

|E9|15/15|6/9/1/128|128/137 (93.43%)|9/137 (6.57%)|6/15 (40.00%)|6/7 (85.71%)|12/22 (54.55%)|7/144 (4.86%)|1/129 (0.78%)|1/144 (0.69%)|144/144 (100.00%)|0/15 (0.00%)|

|MiniCheck-adapted|15/15|5/34/2/103|103/137 (75.18%)|34/137 (24.82%)|5/39 (12.82%)|5/7 (71.43%)|10/46 (21.74%)|7/144 (4.86%)|2/105 (1.90%)|2/144 (1.39%)|144/144 (100.00%)|1/15 (6.67%)|


### QA: 7 source groups / 42 propositions

|Policy|Record coverage|TP/FP/FN/TN|Supported retention|Supported loss|Removal P|Removal R|Removal F1|Original bad rate|Final bad rate|Residual/original|Reference coverage|Abstention|

|---|---|---|---|---|---|---|---|---|---|---|---|---|

|E1|7/7|0/0/4/38|38/38 (100.00%)|0/38 (0.00%)|0/0 (N/A)|0/4 (0.00%)|0/4 (0.00%)|4/42 (9.52%)|4/42 (9.52%)|4/42 (9.52%)|42/42 (100.00%)|0/7 (0.00%)|

|E11|7/7|0/0/4/38|38/38 (100.00%)|0/38 (0.00%)|0/0 (N/A)|0/4 (0.00%)|0/4 (0.00%)|4/42 (9.52%)|4/42 (9.52%)|4/42 (9.52%)|42/42 (100.00%)|0/7 (0.00%)|

|E12|7/7|0/2/4/36|36/38 (94.74%)|2/38 (5.26%)|0/2 (0.00%)|0/4 (0.00%)|0/6 (0.00%)|4/42 (9.52%)|4/40 (10.00%)|4/42 (9.52%)|42/42 (100.00%)|0/7 (0.00%)|

|E12-source|7/7|0/1/4/37|37/38 (97.37%)|1/38 (2.63%)|0/1 (0.00%)|0/4 (0.00%)|0/5 (0.00%)|4/42 (9.52%)|4/41 (9.76%)|4/42 (9.52%)|42/42 (100.00%)|0/7 (0.00%)|

|E13|7/7|4/4/0/34|34/38 (89.47%)|4/38 (10.53%)|4/8 (50.00%)|4/4 (100.00%)|8/12 (66.67%)|4/42 (9.52%)|0/34 (0.00%)|0/42 (0.00%)|42/42 (100.00%)|0/7 (0.00%)|

|E16|7/7|3/10/1/28|28/38 (73.68%)|10/38 (26.32%)|3/13 (23.08%)|3/4 (75.00%)|6/17 (35.29%)|4/42 (9.52%)|1/29 (3.45%)|1/42 (2.38%)|42/42 (100.00%)|1/7 (14.29%)|

|E4|7/7|3/3/1/35|35/38 (92.11%)|3/38 (7.89%)|3/6 (50.00%)|3/4 (75.00%)|6/10 (60.00%)|4/42 (9.52%)|1/36 (2.78%)|1/42 (2.38%)|42/42 (100.00%)|0/7 (0.00%)|

|E5|2/7|1/8/0/6|6/14 (42.86%)|8/14 (57.14%)|1/9 (11.11%)|1/1 (100.00%)|2/10 (20.00%)|1/15 (6.67%)|0/6 (0.00%)|0/15 (0.00%)|15/15 (100.00%)|1/2 (50.00%)|

|E8|7/7|4/4/0/34|34/38 (89.47%)|4/38 (10.53%)|4/8 (50.00%)|4/4 (100.00%)|8/12 (66.67%)|4/42 (9.52%)|0/34 (0.00%)|0/42 (0.00%)|42/42 (100.00%)|0/7 (0.00%)|

|E9|7/7|2/3/2/35|35/38 (92.11%)|3/38 (7.89%)|2/5 (40.00%)|2/4 (50.00%)|4/9 (44.44%)|4/42 (9.52%)|2/37 (5.41%)|2/42 (4.76%)|42/42 (100.00%)|0/7 (0.00%)|

|MiniCheck-adapted|7/7|3/5/1/33|33/38 (86.84%)|5/38 (13.16%)|3/8 (37.50%)|3/4 (75.00%)|6/12 (50.00%)|4/42 (9.52%)|1/34 (2.94%)|1/42 (2.38%)|42/42 (100.00%)|0/7 (0.00%)|


### Data2txt: 6 source groups / 86 propositions

|Policy|Record coverage|TP/FP/FN/TN|Supported retention|Supported loss|Removal P|Removal R|Removal F1|Original bad rate|Final bad rate|Residual/original|Reference coverage|Abstention|

|---|---|---|---|---|---|---|---|---|---|---|---|---|

|E1|6/6|0/0/12/74|74/74 (100.00%)|0/74 (0.00%)|0/0 (N/A)|0/12 (0.00%)|0/12 (0.00%)|12/86 (13.95%)|12/86 (13.95%)|12/86 (13.95%)|86/86 (100.00%)|0/6 (0.00%)|

|E11|6/6|1/0/11/74|74/74 (100.00%)|0/74 (0.00%)|1/1 (100.00%)|1/12 (8.33%)|2/13 (15.38%)|12/86 (13.95%)|11/85 (12.94%)|11/86 (12.79%)|86/86 (100.00%)|0/6 (0.00%)|

|E12|6/6|3/1/9/73|73/74 (98.65%)|1/74 (1.35%)|3/4 (75.00%)|3/12 (25.00%)|6/16 (37.50%)|12/86 (13.95%)|9/82 (10.98%)|9/86 (10.47%)|86/86 (100.00%)|0/6 (0.00%)|

|E12-source|6/6|1/0/11/74|74/74 (100.00%)|0/74 (0.00%)|1/1 (100.00%)|1/12 (8.33%)|2/13 (15.38%)|12/86 (13.95%)|11/85 (12.94%)|11/86 (12.79%)|86/86 (100.00%)|0/6 (0.00%)|

|E13|6/6|8/7/4/67|67/74 (90.54%)|7/74 (9.46%)|8/15 (53.33%)|8/12 (66.67%)|16/27 (59.26%)|12/86 (13.95%)|4/71 (5.63%)|4/86 (4.65%)|86/86 (100.00%)|0/6 (0.00%)|

|E16|6/6|10/19/2/55|55/74 (74.32%)|19/74 (25.68%)|10/29 (34.48%)|10/12 (83.33%)|20/41 (48.78%)|12/86 (13.95%)|2/57 (3.51%)|2/86 (2.33%)|86/86 (100.00%)|0/6 (0.00%)|

|E4|6/6|5/7/7/67|67/74 (90.54%)|7/74 (9.46%)|5/12 (41.67%)|5/12 (41.67%)|10/24 (41.67%)|12/86 (13.95%)|7/74 (9.46%)|7/86 (8.14%)|86/86 (100.00%)|0/6 (0.00%)|

|E5|2/6|8/10/0/3|3/13 (23.08%)|10/13 (76.92%)|8/18 (44.44%)|8/8 (100.00%)|16/26 (61.54%)|8/21 (38.10%)|0/3 (0.00%)|0/21 (0.00%)|21/21 (100.00%)|1/2 (50.00%)|

|E8|6/6|8/7/4/67|67/74 (90.54%)|7/74 (9.46%)|8/15 (53.33%)|8/12 (66.67%)|16/27 (59.26%)|12/86 (13.95%)|4/71 (5.63%)|4/86 (4.65%)|86/86 (100.00%)|0/6 (0.00%)|

|E9|6/6|7/5/5/69|69/74 (93.24%)|5/74 (6.76%)|7/12 (58.33%)|7/12 (58.33%)|14/24 (58.33%)|12/86 (13.95%)|5/74 (6.76%)|5/86 (5.81%)|86/86 (100.00%)|0/6 (0.00%)|

|MiniCheck-adapted|6/6|7/17/5/57|57/74 (77.03%)|17/74 (22.97%)|7/24 (29.17%)|7/12 (58.33%)|14/36 (38.89%)|12/86 (13.95%)|5/62 (8.06%)|5/86 (5.81%)|86/86 (100.00%)|0/6 (0.00%)|


### Summary: 7 source groups / 58 propositions

|Policy|Record coverage|TP/FP/FN/TN|Supported retention|Supported loss|Removal P|Removal R|Removal F1|Original bad rate|Final bad rate|Residual/original|Reference coverage|Abstention|

|---|---|---|---|---|---|---|---|---|---|---|---|---|

|E1|7/7|0/0/0/58|58/58 (100.00%)|0/58 (0.00%)|0/0 (N/A)|0/0 (N/A)|0/0 (N/A)|0/58 (0.00%)|0/58 (0.00%)|0/58 (0.00%)|58/58 (100.00%)|0/7 (0.00%)|

|E11|7/7|0/0/0/58|58/58 (100.00%)|0/58 (0.00%)|0/0 (N/A)|0/0 (N/A)|0/0 (N/A)|0/58 (0.00%)|0/58 (0.00%)|0/58 (0.00%)|58/58 (100.00%)|0/7 (0.00%)|

|E12|7/7|0/1/0/57|57/58 (98.28%)|1/58 (1.72%)|0/1 (0.00%)|0/0 (N/A)|0/1 (0.00%)|0/58 (0.00%)|0/57 (0.00%)|0/58 (0.00%)|58/58 (100.00%)|0/7 (0.00%)|

|E12-source|7/7|0/0/0/58|58/58 (100.00%)|0/58 (0.00%)|0/0 (N/A)|0/0 (N/A)|0/0 (N/A)|0/58 (0.00%)|0/58 (0.00%)|0/58 (0.00%)|58/58 (100.00%)|0/7 (0.00%)|

|E13|7/7|0/8/0/50|50/58 (86.21%)|8/58 (13.79%)|0/8 (0.00%)|0/0 (N/A)|0/8 (0.00%)|0/58 (0.00%)|0/50 (0.00%)|0/58 (0.00%)|58/58 (100.00%)|0/7 (0.00%)|

|E16|7/7|0/1/0/57|57/58 (98.28%)|1/58 (1.72%)|0/1 (0.00%)|0/0 (N/A)|0/1 (0.00%)|0/58 (0.00%)|0/57 (0.00%)|0/58 (0.00%)|58/58 (100.00%)|0/7 (0.00%)|

|E4|7/7|0/20/0/38|38/58 (65.52%)|20/58 (34.48%)|0/20 (0.00%)|0/0 (N/A)|0/20 (0.00%)|0/58 (0.00%)|0/38 (0.00%)|0/58 (0.00%)|58/58 (100.00%)|0/7 (0.00%)|

|E5|1/7|0/6/0/0|0/6 (0.00%)|6/6 (100.00%)|0/6 (0.00%)|0/0 (N/A)|0/6 (0.00%)|0/6 (0.00%)|0/0 (N/A)|0/6 (0.00%)|6/6 (100.00%)|1/1 (100.00%)|

|E8|7/7|0/5/0/53|53/58 (91.38%)|5/58 (8.62%)|0/5 (0.00%)|0/0 (N/A)|0/5 (0.00%)|0/58 (0.00%)|0/53 (0.00%)|0/58 (0.00%)|58/58 (100.00%)|0/7 (0.00%)|

|E9|7/7|0/2/0/56|56/58 (96.55%)|2/58 (3.45%)|0/2 (0.00%)|0/0 (N/A)|0/2 (0.00%)|0/58 (0.00%)|0/56 (0.00%)|0/58 (0.00%)|58/58 (100.00%)|0/7 (0.00%)|

|MiniCheck-adapted|7/7|0/17/0/41|41/58 (70.69%)|17/58 (29.31%)|0/17 (0.00%)|0/0 (N/A)|0/17 (0.00%)|0/58 (0.00%)|0/41 (0.00%)|0/58 (0.00%)|58/58 (100.00%)|1/7 (14.29%)|


### Clean: 13 source groups / 105 propositions

|Policy|Record coverage|TP/FP/FN/TN|Supported retention|Supported loss|Removal P|Removal R|Removal F1|Original bad rate|Final bad rate|Residual/original|Reference coverage|Abstention|

|---|---|---|---|---|---|---|---|---|---|---|---|---|

|E1|13/13|0/0/3/102|102/102 (100.00%)|0/102 (0.00%)|0/0 (N/A)|0/3 (0.00%)|0/3 (0.00%)|3/105 (2.86%)|3/105 (2.86%)|3/105 (2.86%)|105/105 (100.00%)|0/13 (0.00%)|

|E11|13/13|0/0/3/102|102/102 (100.00%)|0/102 (0.00%)|0/0 (N/A)|0/3 (0.00%)|0/3 (0.00%)|3/105 (2.86%)|3/105 (2.86%)|3/105 (2.86%)|105/105 (100.00%)|0/13 (0.00%)|

|E12|13/13|0/2/3/100|100/102 (98.04%)|2/102 (1.96%)|0/2 (0.00%)|0/3 (0.00%)|0/5 (0.00%)|3/105 (2.86%)|3/103 (2.91%)|3/105 (2.86%)|105/105 (100.00%)|0/13 (0.00%)|

|E12-source|13/13|0/0/3/102|102/102 (100.00%)|0/102 (0.00%)|0/0 (N/A)|0/3 (0.00%)|0/3 (0.00%)|3/105 (2.86%)|3/105 (2.86%)|3/105 (2.86%)|105/105 (100.00%)|0/13 (0.00%)|

|E13|13/13|3/8/0/94|94/102 (92.16%)|8/102 (7.84%)|3/11 (27.27%)|3/3 (100.00%)|6/14 (42.86%)|3/105 (2.86%)|0/94 (0.00%)|0/105 (0.00%)|105/105 (100.00%)|0/13 (0.00%)|

|E16|13/13|3/18/0/84|84/102 (82.35%)|18/102 (17.65%)|3/21 (14.29%)|3/3 (100.00%)|6/24 (25.00%)|3/105 (2.86%)|0/84 (0.00%)|0/105 (0.00%)|105/105 (100.00%)|1/13 (7.69%)|

|E4|13/13|2/10/1/92|92/102 (90.20%)|10/102 (9.80%)|2/12 (16.67%)|2/3 (66.67%)|4/15 (26.67%)|3/105 (2.86%)|1/93 (1.08%)|1/105 (0.95%)|105/105 (100.00%)|0/13 (0.00%)|

|E5|2/13|0/7/0/6|6/13 (46.15%)|7/13 (53.85%)|0/7 (0.00%)|0/0 (N/A)|0/7 (0.00%)|0/13 (0.00%)|0/6 (0.00%)|0/13 (0.00%)|13/13 (100.00%)|1/2 (50.00%)|

|E8|13/13|3/8/0/94|94/102 (92.16%)|8/102 (7.84%)|3/11 (27.27%)|3/3 (100.00%)|6/14 (42.86%)|3/105 (2.86%)|0/94 (0.00%)|0/105 (0.00%)|105/105 (100.00%)|0/13 (0.00%)|

|E9|13/13|2/5/1/97|97/102 (95.10%)|5/102 (4.90%)|2/7 (28.57%)|2/3 (66.67%)|4/10 (40.00%)|3/105 (2.86%)|1/98 (1.02%)|1/105 (0.95%)|105/105 (100.00%)|0/13 (0.00%)|

|MiniCheck-adapted|13/13|3/18/0/84|84/102 (82.35%)|18/102 (17.65%)|3/21 (14.29%)|3/3 (100.00%)|6/24 (25.00%)|3/105 (2.86%)|0/84 (0.00%)|0/105 (0.00%)|105/105 (100.00%)|1/13 (7.69%)|


### HumanAnnotatedBad: 7 source groups / 81 propositions

|Policy|Record coverage|TP/FP/FN/TN|Supported retention|Supported loss|Removal P|Removal R|Removal F1|Original bad rate|Final bad rate|Residual/original|Reference coverage|Abstention|

|---|---|---|---|---|---|---|---|---|---|---|---|---|

|E1|7/7|0/0/13/68|68/68 (100.00%)|0/68 (0.00%)|0/0 (N/A)|0/13 (0.00%)|0/13 (0.00%)|13/81 (16.05%)|13/81 (16.05%)|13/81 (16.05%)|81/81 (100.00%)|0/7 (0.00%)|

|E11|7/7|1/0/12/68|68/68 (100.00%)|0/68 (0.00%)|1/1 (100.00%)|1/13 (7.69%)|2/14 (14.29%)|13/81 (16.05%)|12/80 (15.00%)|12/81 (14.81%)|81/81 (100.00%)|0/7 (0.00%)|

|E12|7/7|3/2/10/66|66/68 (97.06%)|2/68 (2.94%)|3/5 (60.00%)|3/13 (23.08%)|6/18 (33.33%)|13/81 (16.05%)|10/76 (13.16%)|10/81 (12.35%)|81/81 (100.00%)|0/7 (0.00%)|

|E12-source|7/7|1/1/12/67|67/68 (98.53%)|1/68 (1.47%)|1/2 (50.00%)|1/13 (7.69%)|2/15 (13.33%)|13/81 (16.05%)|12/79 (15.19%)|12/81 (14.81%)|81/81 (100.00%)|0/7 (0.00%)|

|E13|7/7|9/11/4/57|57/68 (83.82%)|11/68 (16.18%)|9/20 (45.00%)|9/13 (69.23%)|18/33 (54.55%)|13/81 (16.05%)|4/61 (6.56%)|4/81 (4.94%)|81/81 (100.00%)|0/7 (0.00%)|

|E16|7/7|10/12/3/56|56/68 (82.35%)|12/68 (17.65%)|10/22 (45.45%)|10/13 (76.92%)|20/35 (57.14%)|13/81 (16.05%)|3/59 (5.08%)|3/81 (3.70%)|81/81 (100.00%)|0/7 (0.00%)|

|E4|7/7|6/20/7/48|48/68 (70.59%)|20/68 (29.41%)|6/26 (23.08%)|6/13 (46.15%)|12/39 (30.77%)|13/81 (16.05%)|7/55 (12.73%)|7/81 (8.64%)|81/81 (100.00%)|0/7 (0.00%)|

|E5|3/7|9/17/0/3|3/20 (15.00%)|17/20 (85.00%)|9/26 (34.62%)|9/9 (100.00%)|18/35 (51.43%)|9/29 (31.03%)|0/3 (0.00%)|0/29 (0.00%)|29/29 (100.00%)|2/3 (66.67%)|

|E8|7/7|9/8/4/60|60/68 (88.24%)|8/68 (11.76%)|9/17 (52.94%)|9/13 (69.23%)|18/30 (60.00%)|13/81 (16.05%)|4/64 (6.25%)|4/81 (4.94%)|81/81 (100.00%)|0/7 (0.00%)|

|E9|7/7|7/5/6/63|63/68 (92.65%)|5/68 (7.35%)|7/12 (58.33%)|7/13 (53.85%)|14/25 (56.00%)|13/81 (16.05%)|6/69 (8.70%)|6/81 (7.41%)|81/81 (100.00%)|0/7 (0.00%)|

|MiniCheck-adapted|7/7|7/21/6/47|47/68 (69.12%)|21/68 (30.88%)|7/28 (25.00%)|7/13 (53.85%)|14/41 (34.15%)|13/81 (16.05%)|6/53 (11.32%)|6/81 (7.41%)|81/81 (100.00%)|0/7 (0.00%)|


### ExtractionFallback: 2 source groups / 8 propositions

|Policy|Record coverage|TP/FP/FN/TN|Supported retention|Supported loss|Removal P|Removal R|Removal F1|Original bad rate|Final bad rate|Residual/original|Reference coverage|Abstention|

|---|---|---|---|---|---|---|---|---|---|---|---|---|

|E1|2/2|0/0/0/8|8/8 (100.00%)|0/8 (0.00%)|0/0 (N/A)|0/0 (N/A)|0/0 (N/A)|0/8 (0.00%)|0/8 (0.00%)|0/8 (0.00%)|8/8 (100.00%)|0/2 (0.00%)|

|E11|2/2|0/0/0/8|8/8 (100.00%)|0/8 (0.00%)|0/0 (N/A)|0/0 (N/A)|0/0 (N/A)|0/8 (0.00%)|0/8 (0.00%)|0/8 (0.00%)|8/8 (100.00%)|0/2 (0.00%)|

|E12|2/2|0/0/0/8|8/8 (100.00%)|0/8 (0.00%)|0/0 (N/A)|0/0 (N/A)|0/0 (N/A)|0/8 (0.00%)|0/8 (0.00%)|0/8 (0.00%)|8/8 (100.00%)|0/2 (0.00%)|

|E12-source|2/2|0/0/0/8|8/8 (100.00%)|0/8 (0.00%)|0/0 (N/A)|0/0 (N/A)|0/0 (N/A)|0/8 (0.00%)|0/8 (0.00%)|0/8 (0.00%)|8/8 (100.00%)|0/2 (0.00%)|

|E13|2/2|0/2/0/6|6/8 (75.00%)|2/8 (25.00%)|0/2 (0.00%)|0/0 (N/A)|0/2 (0.00%)|0/8 (0.00%)|0/6 (0.00%)|0/8 (0.00%)|8/8 (100.00%)|0/2 (0.00%)|

|E16|2/2|0/1/0/7|7/8 (87.50%)|1/8 (12.50%)|0/1 (0.00%)|0/0 (N/A)|0/1 (0.00%)|0/8 (0.00%)|0/7 (0.00%)|0/8 (0.00%)|8/8 (100.00%)|0/2 (0.00%)|

|E4|2/2|0/2/0/6|6/8 (75.00%)|2/8 (25.00%)|0/2 (0.00%)|0/0 (N/A)|0/2 (0.00%)|0/8 (0.00%)|0/6 (0.00%)|0/8 (0.00%)|8/8 (100.00%)|0/2 (0.00%)|

|E8|2/2|0/1/0/7|7/8 (87.50%)|1/8 (12.50%)|0/1 (0.00%)|0/0 (N/A)|0/1 (0.00%)|0/8 (0.00%)|0/7 (0.00%)|0/8 (0.00%)|8/8 (100.00%)|0/2 (0.00%)|

|E9|2/2|0/0/0/8|8/8 (100.00%)|0/8 (0.00%)|0/0 (N/A)|0/0 (N/A)|0/0 (N/A)|0/8 (0.00%)|0/8 (0.00%)|0/8 (0.00%)|8/8 (100.00%)|0/2 (0.00%)|

|MiniCheck-adapted|2/2|0/4/0/4|4/8 (50.00%)|4/8 (50.00%)|0/4 (0.00%)|0/0 (N/A)|0/4 (0.00%)|0/8 (0.00%)|0/4 (0.00%)|0/8 (0.00%)|8/8 (100.00%)|0/2 (0.00%)|


### NoExtractionFallback: 18 source groups / 178 propositions

|Policy|Record coverage|TP/FP/FN/TN|Supported retention|Supported loss|Removal P|Removal R|Removal F1|Original bad rate|Final bad rate|Residual/original|Reference coverage|Abstention|

|---|---|---|---|---|---|---|---|---|---|---|---|---|

|E1|18/18|0/0/16/162|162/162 (100.00%)|0/162 (0.00%)|0/0 (N/A)|0/16 (0.00%)|0/16 (0.00%)|16/178 (8.99%)|16/178 (8.99%)|16/178 (8.99%)|178/178 (100.00%)|0/18 (0.00%)|

|E11|18/18|1/0/15/162|162/162 (100.00%)|0/162 (0.00%)|1/1 (100.00%)|1/16 (6.25%)|2/17 (11.76%)|16/178 (8.99%)|15/177 (8.47%)|15/178 (8.43%)|178/178 (100.00%)|0/18 (0.00%)|

|E12|18/18|3/4/13/158|158/162 (97.53%)|4/162 (2.47%)|3/7 (42.86%)|3/16 (18.75%)|6/23 (26.09%)|16/178 (8.99%)|13/171 (7.60%)|13/178 (7.30%)|178/178 (100.00%)|0/18 (0.00%)|

|E12-source|18/18|1/1/15/161|161/162 (99.38%)|1/162 (0.62%)|1/2 (50.00%)|1/16 (6.25%)|2/18 (11.11%)|16/178 (8.99%)|15/176 (8.52%)|15/178 (8.43%)|178/178 (100.00%)|0/18 (0.00%)|

|E13|18/18|12/17/4/145|145/162 (89.51%)|17/162 (10.49%)|12/29 (41.38%)|12/16 (75.00%)|24/45 (53.33%)|16/178 (8.99%)|4/149 (2.68%)|4/178 (2.25%)|178/178 (100.00%)|0/18 (0.00%)|

|E16|18/18|13/29/3/133|133/162 (82.10%)|29/162 (17.90%)|13/42 (30.95%)|13/16 (81.25%)|26/58 (44.83%)|16/178 (8.99%)|3/136 (2.21%)|3/178 (1.69%)|178/178 (100.00%)|1/18 (5.56%)|

|E4|18/18|8/28/8/134|134/162 (82.72%)|28/162 (17.28%)|8/36 (22.22%)|8/16 (50.00%)|16/52 (30.77%)|16/178 (8.99%)|8/142 (5.63%)|8/178 (4.49%)|178/178 (100.00%)|0/18 (0.00%)|

|E5|5/18|9/24/0/9|9/33 (27.27%)|24/33 (72.73%)|9/33 (27.27%)|9/9 (100.00%)|18/42 (42.86%)|9/42 (21.43%)|0/9 (0.00%)|0/42 (0.00%)|42/42 (100.00%)|3/5 (60.00%)|

|E8|18/18|12/15/4/147|147/162 (90.74%)|15/162 (9.26%)|12/27 (44.44%)|12/16 (75.00%)|24/43 (55.81%)|16/178 (8.99%)|4/151 (2.65%)|4/178 (2.25%)|178/178 (100.00%)|0/18 (0.00%)|

|E9|18/18|9/10/7/152|152/162 (93.83%)|10/162 (6.17%)|9/19 (47.37%)|9/16 (56.25%)|18/35 (51.43%)|16/178 (8.99%)|7/159 (4.40%)|7/178 (3.93%)|178/178 (100.00%)|0/18 (0.00%)|

|MiniCheck-adapted|18/18|10/35/6/127|127/162 (78.40%)|35/162 (21.60%)|10/45 (22.22%)|10/16 (62.50%)|20/61 (32.79%)|16/178 (8.99%)|6/133 (4.51%)|6/178 (3.37%)|178/178 (100.00%)|1/18 (5.56%)|


## Descriptive uncertainty, differences and coverage

Source-group bootstrap uses2,000replicates/seed17017. Each record is a distinct source group; nested claims are not iid. Undefined replicate denominators are excluded with coverage. Paired mean-record-rate differences differ from micro-ratio differences. These repeatedly inspected development intervals do not establish significance or generalization.

|Condition/metric|Micro value|Descriptive95%interval|E8 absolute pp / relative|E9 absolute pp / relative|

|---|---|---|---|---|

|E12/supported_retention|97.65%|['95.24%', '99.44%']|+7.06 / 7.79%|+3.53 / 3.75%|

|E12/removal_precision_evaluable|42.86%|['0.00%', '81.82%']|+0.00 / 0.00%|-4.51 / -9.52%|

|E12/removal_recall_evaluable|18.75%|['0.00%', '38.10%']|-56.25 / -75.00%|-37.50 / -66.67%|

|E12/removal_f1_evaluable|26.09%|['0.00%', '47.62%']|-28.46 / -52.17%|-25.34 / -49.28%|

|E12/fixed_denominator_residual_rate|6.99%|['1.72%', '12.92%']|+4.84 / 225.00%|+3.23 / 85.71%|

|E12-source/supported_retention|99.41%|['98.00%', '100.00%']|+8.82 / 9.74%|+5.29 / 5.63%|

|E12-source/removal_precision_evaluable|50.00%|['0.00%', '100.00%']|+7.14 / 16.67%|+2.63 / 5.56%|

|E12-source/removal_recall_evaluable|6.25%|['0.00%', '33.33%']|-68.75 / -91.67%|-50.00 / -88.89%|

|E12-source/removal_f1_evaluable|11.11%|['0.00%', '50.00%']|-43.43 / -79.63%|-40.32 / -78.40%|

|E12-source/fixed_denominator_residual_rate|8.06%|['1.72%', '15.87%']|+5.91 / 275.00%|+4.30 / 114.29%|

|E13/supported_retention|88.82%|['84.81%', '92.68%']|-1.76 / -1.95%|-5.29 / -5.63%|

|E13/removal_precision_evaluable|38.71%|['15.62%', '58.33%']|-4.15 / -9.68%|-8.66 / -18.28%|

|E13/removal_recall_evaluable|75.00%|['63.16%', '100.00%']|+0.00 / 0.00%|+18.75 / 33.33%|

|E13/removal_f1_evaluable|51.06%|['27.03%', '64.52%']|-3.48 / -6.38%|-0.36 / -0.71%|

|E13/fixed_denominator_residual_rate|2.15%|['0.00%', '5.43%']|+0.00 / 0.00%|-1.61 / -42.86%|

|E16/supported_retention|82.35%|['71.72%', '91.30%']|-8.24 / -9.09%|-11.76 / -12.50%|

|E16/removal_precision_evaluable|30.23%|['9.09%', '48.94%']|-12.62 / -29.46%|-17.14 / -36.18%|

|E16/removal_recall_evaluable|81.25%|['57.14%', '100.00%']|+6.25 / 8.33%|+25.00 / 44.44%|

|E16/removal_f1_evaluable|44.07%|['16.00%', '61.90%']|-10.48 / -19.21%|-7.36 / -14.31%|

|E16/fixed_denominator_residual_rate|1.61%|['0.00%', '3.26%']|-0.54 / -25.00%|-2.15 / -57.14%|

Original5 comparisons against E1/E4/E5 and All 20 comparisons against E1/E4/E8/E9 are explicit in analysis-v2 absolute_relative_differences and paired fields. E5 is never a complete20-record experiment. E4 versus E8 on original5 includes historical prompt provenance; New15 isolates the older/newer ordinary model comparison. Extraction fallback is2/20responses and8/186 source sentences; extraction population was not changed.


## Original-response detection/localization


### All

|Detector|Response F1|Character P|Character R|Character F1|Exact P/R/F1|IoU.1/.5 F1|Clean false positives|

|---|---|---|---|---|---|---|---|

|E10|8/21 (38.10%)|116/5294 (2.19%)|116/496 (23.39%)|232/5790 (4.01%)|0.00%/0.00%/0.00%|12.77%/4.26%|10/13|

|E11|2/8 (25.00%)|36/203 (17.73%)|36/496 (7.26%)|72/699 (10.30%)|0.00%/0.00%/0.00%|0.00%/0.00%|0/13|

|E12|8/13 (61.54%)|117/1135 (10.31%)|117/496 (23.59%)|234/1631 (14.35%)|0.00%/0.00%/0.00%|33.33%/0.00%|2/13|

|E12-source|4/9 (44.44%)|65/438 (14.84%)|65/496 (13.10%)|130/934 (13.92%)|0.00%/0.00%/0.00%|15.38%/0.00%|0/13|

|E13|12/16 (75.00%)|214/1764 (12.13%)|214/496 (43.15%)|428/2260 (18.94%)|0.00%/0.00%/0.00%|38.10%/0.00%|3/13|

|E14|8/13 (61.54%)|117/1135 (10.31%)|117/496 (23.59%)|234/1631 (14.35%)|0.00%/0.00%/0.00%|33.33%/0.00%|2/13|

|E16|10/19 (52.63%)|107/3491 (3.07%)|107/496 (21.57%)|214/3987 (5.37%)|0.00%/0.00%/0.00%|13.95%/0.00%|7/13|

|E4|12/20 (60.00%)|319/4122 (7.74%)|319/496 (64.31%)|638/4618 (13.82%)|0.00%/0.00%/0.00%|19.51%/4.88%|7/13|

|E8|8/13 (61.54%)|117/1135 (10.31%)|117/496 (23.59%)|234/1631 (14.35%)|0.00%/0.00%/0.00%|33.33%/0.00%|2/13|

|E9|8/13 (61.54%)|269/1015 (26.50%)|269/496 (54.23%)|538/1511 (35.61%)|0.00%/0.00%/0.00%|31.58%/10.53%|2/13|

|MiniCheck-adapted|14/23 (60.87%)|405/6114 (6.62%)|405/496 (81.65%)|810/6610 (12.25%)|0.00%/0.00%/0.00%|22.64%/3.77%|9/13|


### QA

|Detector|Response F1|Character P|Character R|Character F1|Exact P/R/F1|IoU.1/.5 F1|Clean false positives|

|---|---|---|---|---|---|---|---|

|E10|2/7 (28.57%)|28/1104 (2.54%)|28/288 (9.72%)|56/1392 (4.02%)|0.00%/0.00%/0.00%|18.18%/18.18%|4/5|

|E11|0/2 (0.00%)|0/0 (N/A)|0/288 (0.00%)|0/288 (0.00%)|N/A/0.00%/0.00%|0.00%/0.00%|0/5|

|E12|2/4 (50.00%)|29/420 (6.90%)|29/288 (10.07%)|58/708 (8.19%)|0.00%/0.00%/0.00%|50.00%/0.00%|1/5|

|E12-source|2/3 (66.67%)|29/235 (12.34%)|29/288 (10.07%)|58/523 (11.09%)|0.00%/0.00%/0.00%|66.67%/0.00%|0/5|

|E13|2/4 (50.00%)|29/420 (6.90%)|29/288 (10.07%)|58/708 (8.19%)|0.00%/0.00%/0.00%|50.00%/0.00%|1/5|

|E14|2/4 (50.00%)|29/420 (6.90%)|29/288 (10.07%)|58/708 (8.19%)|0.00%/0.00%/0.00%|50.00%/0.00%|1/5|

|E16|2/7 (28.57%)|0/1017 (0.00%)|0/288 (0.00%)|0/1305 (0.00%)|0.00%/0.00%/0.00%|0.00%/0.00%|4/5|

|E4|4/6 (66.67%)|181/902 (20.07%)|181/288 (62.85%)|362/1190 (30.42%)|0.00%/0.00%/0.00%|25.00%/25.00%|2/5|

|E8|2/4 (50.00%)|29/420 (6.90%)|29/288 (10.07%)|58/708 (8.19%)|0.00%/0.00%/0.00%|50.00%/0.00%|1/5|

|E9|2/3 (66.67%)|181/181 (100.00%)|181/288 (62.85%)|362/469 (77.19%)|0.00%/0.00%/0.00%|66.67%/66.67%|0/5|

|MiniCheck-adapted|4/8 (50.00%)|210/1304 (16.10%)|210/288 (72.92%)|420/1592 (26.38%)|0.00%/0.00%/0.00%|40.00%/20.00%|4/5|


### Data2txt

|Detector|Response F1|Character P|Character R|Character F1|Exact P/R/F1|IoU.1/.5 F1|Clean false positives|

|---|---|---|---|---|---|---|---|

|E10|6/7 (85.71%)|88/2349 (3.75%)|88/101 (87.13%)|176/2450 (7.18%)|0.00%/0.00%/0.00%|21.05%/0.00%|1/3|

|E11|2/4 (50.00%)|36/203 (17.73%)|36/101 (35.64%)|72/304 (23.68%)|0.00%/0.00%/0.00%|0.00%/0.00%|0/3|

|E12|6/6 (100.00%)|88/543 (16.21%)|88/101 (87.13%)|176/644 (27.33%)|0.00%/0.00%/0.00%|40.00%/0.00%|0/3|

|E12-source|2/4 (50.00%)|36/203 (17.73%)|36/101 (35.64%)|72/304 (23.68%)|0.00%/0.00%/0.00%|0.00%/0.00%|0/3|

|E13|6/6 (100.00%)|88/543 (16.21%)|88/101 (87.13%)|176/644 (27.33%)|0.00%/0.00%/0.00%|40.00%/0.00%|0/3|

|E14|6/6 (100.00%)|88/543 (16.21%)|88/101 (87.13%)|176/644 (27.33%)|0.00%/0.00%/0.00%|40.00%/0.00%|0/3|

|E16|6/9 (66.67%)|101/2244 (4.50%)|101/101 (100.00%)|202/2345 (8.61%)|0.00%/0.00%/0.00%|23.08%/0.00%|3/3|

|E4|4/8 (50.00%)|37/872 (4.24%)|37/101 (36.63%)|74/973 (7.61%)|0.00%/0.00%/0.00%|15.38%/0.00%|3/3|

|E8|6/6 (100.00%)|88/543 (16.21%)|88/101 (87.13%)|176/644 (27.33%)|0.00%/0.00%/0.00%|40.00%/0.00%|0/3|

|E9|6/8 (75.00%)|88/834 (10.55%)|88/101 (87.13%)|176/935 (18.82%)|0.00%/0.00%/0.00%|30.77%/0.00%|2/3|

|MiniCheck-adapted|6/9 (66.67%)|88/2497 (3.52%)|88/101 (87.13%)|176/2598 (6.77%)|0.00%/0.00%/0.00%|16.00%/0.00%|3/3|


### Summary

|Detector|Response F1|Character P|Character R|Character F1|Exact P/R/F1|IoU.1/.5 F1|Clean false positives|

|---|---|---|---|---|---|---|---|

|E10|0/7 (0.00%)|0/1841 (0.00%)|0/107 (0.00%)|0/1948 (0.00%)|0.00%/0.00%/0.00%|0.00%/0.00%|5/5|

|E11|0/2 (0.00%)|0/0 (N/A)|0/107 (0.00%)|0/107 (0.00%)|N/A/0.00%/0.00%|0.00%/0.00%|0/5|

|E12|0/3 (0.00%)|0/172 (0.00%)|0/107 (0.00%)|0/279 (0.00%)|0.00%/0.00%/0.00%|0.00%/0.00%|1/5|

|E12-source|0/2 (0.00%)|0/0 (N/A)|0/107 (0.00%)|0/107 (0.00%)|N/A/0.00%/0.00%|0.00%/0.00%|0/5|

|E13|4/6 (66.67%)|97/801 (12.11%)|97/107 (90.65%)|194/908 (21.37%)|0.00%/0.00%/0.00%|28.57%/0.00%|2/5|

|E14|0/3 (0.00%)|0/172 (0.00%)|0/107 (0.00%)|0/279 (0.00%)|0.00%/0.00%/0.00%|0.00%/0.00%|1/5|

|E16|2/3 (66.67%)|6/230 (2.61%)|6/107 (5.61%)|12/337 (3.56%)|0.00%/0.00%/0.00%|0.00%/0.00%|0/5|

|E4|4/6 (66.67%)|101/2348 (4.30%)|101/107 (94.39%)|202/2455 (8.23%)|0.00%/0.00%/0.00%|20.00%/0.00%|2/5|

|E8|0/3 (0.00%)|0/172 (0.00%)|0/107 (0.00%)|0/279 (0.00%)|0.00%/0.00%/0.00%|0.00%/0.00%|1/5|

|E9|0/2 (0.00%)|0/0 (N/A)|0/107 (0.00%)|0/107 (0.00%)|N/A/0.00%/0.00%|0.00%/0.00%|0/5|

|MiniCheck-adapted|4/6 (66.67%)|107/2313 (4.63%)|107/107 (100.00%)|214/2420 (8.84%)|0.00%/0.00%/0.00%|22.22%/0.00%|2/5|


## Reference and extraction sensitivity

Phase1-frozen, Phase15-revised and Phase16-Gemma3 are compared on the same 42 original claims. E8 removal F1 is66.67%,28.57%,66.67%; E9 is30.77%,25.00%,46.15%. New15 reverses the All 20E8/E9 ordering under the current reference (46.15%versus54.55%). These shifts prevent a single stable winner claim. One-label influence reverses their All 20F1ordering in5of186hypothetical flips. No flip is imported as truth. All old references and labels remain immutable.

Normalized-claim fidelity remains unvalidated: extraction can omit the asserted parking-lot negation or alter absence into a different proposition, while exact source anchors still look complete. Results are separately stratified by 2fallback records and18nonfallbacks; human-reviewed metrics remain N/A. Human import preserves every unreviewed/UNCERTAIN claim as unknown and reports a separate faithful-reviewed subset, preventing selective review from shrinking denominators.


## C. Model and evaluator qualification

See MODEL_FEASIBILITY_AND_QUALIFICATION.md for per-category critical failures, exact candidate revision/licenses, hardware matrix and protocol. Qwen3 and Gemma3 each score24/32 four-state qualification; specialized MiniCheck scores26/32 binary qualification. All fail the frozen gate. Binary accuracy cannot clear a four-state verifier. Fixture labels are provisional, not independently reviewed. No prompt tuning followed failure.

The fresh Gemma answer rubric passes7/20 qualification criterion sets, again rating abstentions and some numerical errors too favorably. No new answer-utility inference is run on experimental outputs: the existing rubric is disqualified as a reliable success measure. Actual answer factual consistency, completeness, coherence, usefulness, preservation and semantic task compliance are human-pending. Deterministic word-limit compliance is reported separately. No quality metrics are collapsed.


## D. Genuine human evaluation

Two independent blank reviewer copies cover186 claims with separate factual/fidelity judgments, full task/response/anchors/source, exact evidence quotation and reasons. A36itemcoordinator-only priority subset covers disputes and original-human overlap. All 101distinct actual answers across controls/new conditions have blinded answer forms for two reviewers. Previous40paired extraction forms and80 answer items remain preserved. Fresh fixture review covers48 semantic and30 answer cases. Genuine completed annotations0; reviewer agreement/kappa N/A; adjudicated0.

Use scripts/phase17_human.py --reviewer-a PATH --reviewer-b PATH --output NEW_DIR to validate actual submissions and prepare blank adjudication tasks. Use --adjudication PATH --output NEW_DIR to import real adjudication and recompute metrics for all experimental branches, preserving unknowns. scripts/phase17_answers.py provides analogous answer import/agreement/adjudication. Keep ADMIN files with the coordinator; textual length/style can still reveal treatment. No human label has been simulated or auto-filled.


## Task compliance, review coverage and factual quality

|Policy|Word-limit passes/eligible|Review-required claims|Action coverage|Factual consistency/completeness|

|---|---|---|---|---|

|E1|10/13|0/186|100.00%|Human pending|

|E11|10/13|0/186|100.00%|Human pending|

|E12|10/13|21/186|88.71%|Human pending|

|E12-source|10/13|26/186|86.02%|Human pending|

|E13|12/13|0/186|100.00%|Human pending|

|E16|9/13|0/186|100.00%|Human pending|

|E4|12/13|0/186|100.00%|Human pending|

|E5|1/3|0/42|100.00%|Human pending|

|E8|11/13|0/186|100.00%|Human pending|

|E9|11/13|0/186|100.00%|Human pending|

|MiniCheck-adapted|9/13|0/186|100.00%|Human pending|


## Computational cost and hardware

All 1,212compatible earlier LLM calls are reused. New execution contains200LLM calls, all fully GPU-resident before/after, plus234specialized CUDA pair forwards. There are no parse retries in these200 calls. Peak sampled device memory is4.173 GiB. Memory is device-wide sampled, not exclusive allocation or guaranteed instantaneous peak. Runtime includes separate call versus stage/load/unload fields; token counts and GPU utilization samples are saved.

|Stage|Calls/pairs|Call/forward seconds|Stage seconds|Input tokens|Output tokens|Sampled peak GiB|

|---|---|---|---|---|---|---|

|qwen-qualification|48|89.65|103.98|14514|3467|4.165|

|gemma-qualification|48|78.21|92.77|15194|2769|4.173|

|evaluator|40|85.12|99.09|7061|3608|4.173|

|E13|58|266.73|280.57|191388|7100|4.152|

|order|6|14.85|33.52|1076|562|4.164|

|E16|234|47.01|54.34|147210|N/A:discriminative forward|3.144|


## E. Methodology decision and target feasibility

Retain E8 as the provisional ordinary control; preserve E9 as the stronger preservation/localization alternative, especially on New15. No replacement meets the registered joint criteria: E12 loses too much recall; source protection remains near no-op; E13 gains overlap but loses supported content and adds clean false positives; E14 does not improve spans; E16 sacrifices30 supported propositions despite13TP. E15 has no individually justified components to combine. No method is scientifically validated.

At the current16bad/170 supported automated distribution,>=80%recall needs>=13TP;>=90%precision allows at most1FP even if all 16bad claims are removed;>=95%retention allows at most8FP. With13TP/3FN, F1>=85%requires FP<=1. E16 reaches the recall objective but fails precision/retention; E12 reaches retention but fails mitigation. The70%character-F1objective is unmet. Human labels could change these integer constraints.


## F. Engineering validation and limitations

Final check outputs are under phase17/validation and final-tests.xml. The report closeout records actual pass counts after no-call resume validation. The first dashboard check failed four legacy policy/disagreement renders on new metadata; routing was fixed and failed evidence preserved. New dedicated views use saved analysis-v2; no navigation triggers inference. The original15pages remain available plus the new reliability page with 13analysis sections and3task filters. Start with `.venv\Scripts\python.exe -m streamlit run dashboard/app.py` and select phase17-comparison-v1.

Known limits: small inspected development sample; unreviewed authored fixtures; failed capability gates; unreliable natural automated references; incomplete semantic extraction/alignment; exact-quote provenance without entailment guarantees; coarse whole-anchor editing; subjective annotation conflicts; CPU tokenization/I/O bookkeeping; one device/seed; no calibrated confidence, clean-host install or stochastic replication. Engineering passes do not remove these scientific limits. No partial factual edit or new rewriting is promoted.


## G. Required next actions

Obtain two genuine independent claim/fidelity and answer reviews, then adjudicate with source quotes and reasons. Independently review fresh fixture labels and resolve the3summaryspan interpretation issues. Recompute references and all policy rankings from actual human imports. Further model/verification development is justified only by specific reviewed failures, with a new frozen protocol and feasible fullGPU model; no automatic model sweep is scheduled. A larger unquantized specialist requires substantially more VRAM plus runtime/KV headroom and separately verified hardware. Pilot precision/effect-size requirements must be frozen before scaling; current20groups cannot establish generalization.

**Stop after Phase 1.7. Do not start pilot50, final300 or laboratory execution without subsequent explicit authorization.**

## Phase 1.7 final engineering closeout

All 82 tests passed with GPU tests enabled and zero skips/failures/errors. This includes 27 Phase 1.7 regressions; one upstream Starlette/AnyIO deprecation warning remains. The last regression exercises the annotation-import workflow on an authored toy source inside the test temporary directory. It creates no annotations or imported-human status in the research population. Actual genuine human annotations remain zero.

All 84 current saved-dashboard checks passed across 16 pages, 13 reliability sections and all three task categories. The 47 historical dashboard checks passed. The first dashboard run's four legacy metadata errors are preserved in dashboard-validation.json; corrected runs are dashboard-validation-v2/v3.json. The actual-import progress display was added and rerendered, so future genuine submissions can expose agreement and reference transitions without altering blank templates.

All 30 reproducibility/integrity checks passed. Actual completed resumes of seven new replay/inference runs added no calls and changed no stage checksums, event payloads, results or telemetry. The completed Phase 1.6 resume also added no inference. All 187 earlier artifacts and 138 Phase 1.6 files match their initial hashes. A full byte archive of the latter is retained in start/phase16-artifacts.zip.

The first integrity attempt stopped because SQLite removed its empty WAL and shared-memory cache on closing the Phase 1.6 resume. The database and scientific outputs were unchanged. The two transient files were restored from extant byte-identical sidecars and then protected in the full archive; the repeated check restores only missing transient sidecars from exact archived bytes. Recovery hashes and both failed/successful logs remain available. No changed database or scientific result was silently replaced.

All 200 new LLM calls passed before/after full-GPU placement and token-budget checks. All 234 MiniCheck-T5 pairs used CUDA parameters/buffers and CUDA tensor scoring. Maximum sampled device use was 4.173 GiB on the verified 6 GiB RTX 3050 Laptop GPU. Dependency versions match the checkpoint and pip check passed. Local hardware was rediscovered at closeout and matched the previous GPU UUID. Source archives and SHA inventories capture the final dirty working tree; Git checkpoint alone is insufficient to reproduce it. Clean-host installation and stochastic replication were not executed.

The final deliverable is a negative bounded development study, with E8 retained provisionally and E9 retained as a competing control. Model qualification, independent fixture review, genuine claim/fidelity/answer adjudication, summary annotation interpretation and reliable joint preservation/mitigation remain scientific blockers. No pilot, final or laboratory experiment has started. No further inference is scheduled.

Evidence: phase17/final-tests-v2.xml; dashboard-validation-v3.json; dashboard-historical-validation.json; validation/validation.json; validation/source-sha256.json; execution-progress.json. Read PHASE1_7_VALIDATION_REPORT.md first, then the dedicated failure, summarization, evaluator, feasibility and selective-correction reports.
