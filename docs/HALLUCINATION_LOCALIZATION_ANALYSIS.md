# Hallucination localization analysis — Phase 1.7


## Registered independent alignment test

E14 retains E8 bad-claim classifications and narrows only when the full normalized proposition token sequence occurs contiguously and uniquely within its original anchor. No gold labels, arbitrary expansion, partial correction or source-text rewriting is used. Sixty-eight of 186 claims satisfy exact token matching; union predictions and E8 character scores remain unchanged. Reject E14 as an improvement. Semantic normalization can prevent exact matching; approximate alignment is deferred until fidelity is adjudicated.

Detection spans and correction deletion/withholding spans are different estimands. Analysis-v2 includes both, along with category/implicit_true recall. Exact original human offsets and attributes are unchanged; none are projected onto corrected text. E10 unchanged is not rerun. One-to-one maximum matching and IoU.1/.5 remain the metrics.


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


## Interpretation
Broad anchors create false overlap associations, illustrated by the omitted parking-lot assertion. Source-preserving whole-anchor protection prevents certain partial harms but cannot certify sentence meaning. New partial editing was not executed. E13 recovers97 summary gold characters while increasing clean false positives; E16 recovers only 6. Annotation conflicts and implicit conversions require human adjudication. These are inspected development diagnostics, not published-baseline superiority.

---

## Preserved Phase 1.6 report

# Hallucination localization analysis — Phase 1.6

The previous finer localizer is excluded. E10 directly predicts minimal error-bearing exact original-response quotes from full task/source; it does not see atomic verdicts or original human annotations. Exact substring validity is structural only. Coarse E4/E8/E9 projection and E10direct quotes are evaluated separately; E11 correction uses complete source anchors and rejects shared supported/uncertain anchors.

Original human spans remain unchanged, with label_type/meta/implicit_true/due_to_null available in evaluation-only records. New corrected text never inherits their offsets. Response, union-character, exact-span and one-to-one IoU.1/.5 comparisons are in comparison-v1/analysis.json, by task and old/new subsets.

| Scope/policy | Predicted char precision | Char recall | Char F1 | Exact-span recall |
|---|---|---|---|---|
| All/E10 | 116/5294 (2.19%) | 116/496 (23.39%) | 232/5790 (4.01%) | 0/11 (0.00%) |
| All/E11 | 36/203 (17.73%) | 36/496 (7.26%) | 72/699 (10.30%) | 0/11 (0.00%) |
| All/E4 | 319/4122 (7.74%) | 319/496 (64.31%) | 638/4618 (13.82%) | 0/11 (0.00%) |
| All/E8 | 117/1135 (10.31%) | 117/496 (23.59%) | 234/1631 (14.35%) | 0/11 (0.00%) |
| All/E9 | 269/1015 (26.50%) | 269/496 (54.23%) | 538/1511 (35.61%) | 0/11 (0.00%) |
| All/MiniCheck-adapted | 405/6114 (6.62%) | 405/496 (81.65%) | 810/6610 (12.25%) | 0/11 (0.00%) |
| QA/E10 | 28/1104 (2.54%) | 28/288 (9.72%) | 56/1392 (4.02%) | 0/2 (0.00%) |
| QA/E11 | 0/0 (N/A) | 0/288 (0.00%) | 0/288 (0.00%) | 0/2 (0.00%) |
| QA/E4 | 181/902 (20.07%) | 181/288 (62.85%) | 362/1190 (30.42%) | 0/2 (0.00%) |
| QA/E8 | 29/420 (6.90%) | 29/288 (10.07%) | 58/708 (8.19%) | 0/2 (0.00%) |
| QA/E9 | 181/181 (100.00%) | 181/288 (62.85%) | 362/469 (77.19%) | 0/2 (0.00%) |
| QA/MiniCheck-adapted | 210/1304 (16.10%) | 210/288 (72.92%) | 420/1592 (26.38%) | 0/2 (0.00%) |
| Data2txt/E10 | 88/2349 (3.75%) | 88/101 (87.13%) | 176/2450 (7.18%) | 0/6 (0.00%) |
| Data2txt/E11 | 36/203 (17.73%) | 36/101 (35.64%) | 72/304 (23.68%) | 0/6 (0.00%) |
| Data2txt/E4 | 37/872 (4.24%) | 37/101 (36.63%) | 74/973 (7.61%) | 0/6 (0.00%) |
| Data2txt/E8 | 88/543 (16.21%) | 88/101 (87.13%) | 176/644 (27.33%) | 0/6 (0.00%) |
| Data2txt/E9 | 88/834 (10.55%) | 88/101 (87.13%) | 176/935 (18.82%) | 0/6 (0.00%) |
| Data2txt/MiniCheck-adapted | 88/2497 (3.52%) | 88/101 (87.13%) | 176/2598 (6.77%) | 0/6 (0.00%) |
| Summary/E10 | 0/1841 (0.00%) | 0/107 (0.00%) | 0/1948 (0.00%) | 0/3 (0.00%) |
| Summary/E11 | 0/0 (N/A) | 0/107 (0.00%) | 0/107 (0.00%) | 0/3 (0.00%) |
| Summary/E4 | 101/2348 (4.30%) | 101/107 (94.39%) | 202/2455 (8.23%) | 0/3 (0.00%) |
| Summary/E8 | 0/172 (0.00%) | 0/107 (0.00%) | 0/279 (0.00%) | 0/3 (0.00%) |
| Summary/E9 | 0/0 (N/A) | 0/107 (0.00%) | 0/107 (0.00%) | 0/3 (0.00%) |
| Summary/MiniCheck-adapted | 107/2313 (4.63%) | 107/107 (100.00%) | 214/2420 (8.84%) | 0/3 (0.00%) |
| Original5/E10 | 116/1858 (6.24%) | 116/117 (99.15%) | 232/1975 (11.75%) | 0/6 (0.00%) |
| Original5/E11 | 36/203 (17.73%) | 36/117 (30.77%) | 72/320 (22.50%) | 0/6 (0.00%) |
| Original5/E4 | 37/402 (9.20%) | 37/117 (31.62%) | 74/519 (14.26%) | 0/6 (0.00%) |
| Original5/E8 | 117/671 (17.44%) | 117/117 (100.00%) | 234/788 (29.70%) | 0/6 (0.00%) |
| Original5/E9 | 88/436 (20.18%) | 88/117 (75.21%) | 176/553 (31.83%) | 0/6 (0.00%) |
| Original5/MiniCheck-adapted | 117/1385 (8.45%) | 117/117 (100.00%) | 234/1502 (15.58%) | 0/6 (0.00%) |

Interpretation separates classification failure (bad proposition not flagged), projection failure (wrong corresponding words), overly broad source anchors, overly narrow quotes, and actual offset errors. Exact offsets are checked for every returned quote; invalid quotes receive bounded retries and explicit INVALID status, never arbitrary expansion. All raw predictions remain for review. Failed extraction uses exact source sentences with unvalidated atomicity. Source-group/claim dependence and small counts preclude significance claims. Category recall and clean false positives constrain apparently good aggregate overlap; a few long spans cannot establish faithful localization. The final validation report gives the candidate decision and unresolved targets.
