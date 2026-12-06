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

