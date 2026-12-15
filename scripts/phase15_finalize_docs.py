"""Consolidate Phase 1.5 decisions into existing documentation and registry."""
from pathlib import Path
import yaml

def section(path,marker,text):
    p=Path(path);old=p.read_text(encoding='utf-8')
    old=old.split(marker)[0].rstrip()
    p.write_text(old+'\n\n'+marker+'\n\n'+text.strip()+'\n',encoding='utf-8')

p=Path('docs/METRIC_DEFINITIONS_AND_VALIDATION.md');text=p.read_text(encoding='utf-8')
text=text.replace('`evaluation/development_metrics.py`, version `phase15-v1`','`metrics/phase15.py`, version `phase15-v2`, extending the frozen `evaluation/development_metrics.py` v1 inference snapshot')
start=text.index('| Measure |');end=text.index('\n\nReport unsupported',start)
text=text[:start]+'''| Measure | Numerator | Denominator / undefined case |
|---|---|---|
| Supported retention | count(S intersect P) | count(S); null if zero |
| Supported loss | count(S intersect R) | count(S) |
| Evaluable removal precision | TP=count(B intersect R) | TP+FP, FP=count(S intersect R); null if zero |
| Evaluable removal recall | TP | TP+FN=count(B); null if zero |
| Evaluable removal F1 | 2TP | 2TP+FP+FN; null if zero |
| Baseline bad rate | count(B) | count(V) |
| Final bad rate | FN=count(B intersect P) | count(V intersect P); null for no evaluable content |
| Fixed-denominator residual | FN | count(V), never the final claim count |
| Evaluation coverage | count(V) | count(C) |
| Abstention | Records without represented factual claims | Available branches; coverage separately |
| Completeness | Sum of available 0–4 scores | Scored answers; N/A absent |'''+text[end:]
text=text.replace('Complete-population removal precision/F1 remain null if any removed claim has an unknown reference.', 'Complete-population removal precision remains null if any removed claim has an unknown reference. Complete-population F1 remains null if ANY original claim has an unknown reference: retained unknowns may be false negatives. Version v2 fixes that additional edge case without modifying the completed inference snapshot. The original FiQA E5 precision is known, but its complete F1 is unknown because its INVALID-reference claim was retained.')
text=text.replace('source/query-cluster','source/query-cluster')
p.write_text(text,encoding='utf-8')
section('docs/EXPERIMENT_LEDGER.md','## Completed Phase 1.5 decisions','''
The authoritative combined comparison is `results/development/phase15/comparison-v2`; v1 remains preserved. The v2 reporting-only change propagates retained unknown references into complete-population F1 and rejects unknown state names. It does not rerun or change any inference, answer or reference. Controlled source hashes therefore remain resumable.

| Experiment | Observed result | Decision |
|---|---|---|
| Rationale-first verification | Llama10/14, Qwen11/14, Gemma12/14; Llama/Gemma basic negation gate fails | Diagnostic execution explicitly marked; no scientifically qualified verifier claimed |
| Audited extraction | 6/6 targeted fixtures; all ten drafts complete, 78 exact-offset claims | Preserve as candidate contract; fidelity pending; original84 denominators unchanged |
| E1/E4/E5/E5-A/B/C | 100 total branches after supplemental controls, all original ten records | E4 provisional simpler architecture, not pilot-ready |
| E2/E3 | Real sentence verification, 96/93 calls including retries | No consistent advantage over atomic E4 |
| E4-P / E4-S | Real full/selected evidence with same new prompt | Selection has reference-sensitive trade-off; exclude from provisional E4 |
| Localizer | 61 exact alignments,23 explicit fallbacks; original-detector charF1 .143→0 | Reject for candidate; retain original source anchors |
| Bias probe | 10 actual calls; scalar order/verbosity invariance on one easy case; abstention leniency | Cannot establish unbiased judge |
| Full task rubric | 83 distinct-answer calls; all100 branches covered | Use complete original RAGTruth task; keep earlier short-task scores separately |
| NLI aggregation/thresholds | Four methods, six thresholds; strict-gate supported loss remains severe | Remove mandatory NLI; retain diagnostic evidence |
| Reference drift | 2/42 FiQA,14/42 RAGTruth judgments change | Report both references; require adjudication |
| Final reproducibility | Historical87 hashes unchanged;110 checkpoints/489events unchanged on actual resume | Local reproducibility passes; dirty tree archived, no cross-host claim |

Metric/merge preparation had one reporting-script type error (string versus Path) before any comparison file was written; fixed, then comparison-v1 completed. No inference was repeated for it. An existing full-train data-alignment integrity test was narrowed to the saved five RAGTruth records so routine development tests no longer scan reserved annotations. No held-out outcome influenced selection.

E4 improves preservation but does not dominate strict E5 on residual hallucination. E5-B's attractive frozen RAGTruth result is not stable under revised references and is worse than E4 on FiQA. The simple candidate is selected with those costs disclosed. E6, E7, pilot, final, distributed execution and real human annotation remain unexecuted.
''')
section('docs/SCIENTIFIC_ROOT_CAUSE_ANALYSIS.md','## Completed intervention evidence','''
The controlled comparison confirms that removing the mandatory gate restores supported content: E4 retains36/39 FiQA and30/31 RAGTruth frozen-supported claims, versus4/39 and9/31 for E5. E4 still makes false removals and retains bad claims. Improved aggregation alone (E5-A) retains only11/39 and11/31. Thus the structural gate amplifies imperfect-verifier disagreement; replacing its aggregation does not resolve the scientific problem.

Revised reference judgments differ on16/84 claims, including14/42 RAGTruth items. This supports evaluator instability as a material threat, not a proven count of old-evaluator mistakes. Finer substring localization worsens detection overlap despite exact offsets; broad spans were not the only mechanism. Extraction fixtures confirm dropped conditional/time qualifiers and incomplete elliptical claims. Their prevalence among the original84 and the allocation of individual semantic blame require human adjudication, so no unsupported causal counts are invented.

The final report distinguishes confirmed bookkeeping defects (undefined-row aggregation; complete F1 missing retained unknowns), operational export locking, verified decision-path counts, demonstrated model fixture failures, and unresolved semantic attribution. All84 traces remain available. See PHASE1_5_VALIDATION_REPORT.md for both reference versions and rejected interventions.
''')
section('docs/METHODOLOGY_V2.md','## Final component decision','''
Select E4 as the provisional measured architecture: full original evidence, one critic, supported-only exact rendering, explicit unsupported/contradicted/uncertain/invalid ledger, independent evaluation. Removal versus withholding remains explicit; neither is free in preservation metrics. Atomic extraction is retained for traceability, with revised extraction a separately tested future variant. The measured E4 reuses original extraction and primary judgments; no unexecuted composition is represented as measured.

Exclude mandatory NLI, secondary review, selected-only evidence, qualification notices and the new localizer from this candidate because their added complexity has no robust joint benefit across both datasets/reference versions. NLI may be logged as an uncalibrated diagnostic without determining corrections. Keep full original evidence and original offsets. E6/E7 remain deferred. Complexity for the selected policy is O(n) primary calls plus unchanged retrieval/extraction; evaluation remains separate. Actual expanded fixtures still fail, so this architecture is provisional and the pilot is not recommended until human adjudication and verifier repair. See the final report for full numbers and uncertainty.
''')
section('docs/RESEARCH_LOG.md','## Phase 1.5 — completed development investigation','''
Reconstructed three historical attempts and all84claims; found53primary-supported/NLI-veto losses and4primary/reference disagreements among57supported losses. Preserved all87historical files byte-for-byte. Added independent metric reconstruction, five-state bounded evidence checks, exact-unit CUDA reranking/NLI comparisons, threshold sensitivity, secondary evidence review, qualification notices, extraction guards, source localization and saved-artifact dashboard views.

Executed the authorized same ten-record controls only: E1/E4/E5/E5-A/B/C plus E4-S, sentenceE2/E3 and prompt-onlyE4-P. Full original-task answer scoring produced83distinct-answer calls; combined comparison records760fullyGPU-resident LLM calls. Repeated extraction produced78claims separately; original84IDs remain fixed. Failed fixtures, interrupted exports and localization regressions are disclosed. Two additional reports consolidate model evidence and final conclusions; previous Phase1 prose remains historical.

Selected E4 as a provisional simpler architecture, not a scientifically validated method. Against frozen labels, supported retention is36/39FiQA and30/31RAGTruth; revised RAGTruth residual remains10/42. Reference drift16/84 and critic/evaluator basic negation failures block a strong scientific claim. Newlocalizer rejected; NLI gate/secondary complexity not justified. Actualhumanvalidation pending;84claim/20answer materials audited and future50+50ID-only roster prepared.

Metricv2 explicitly propagates unknown retained references into completeF1, while the immutable inference snapshot and completed resume remain compatible. Final evidence lives in results/development/phase15/comparison-v2 and validation. All100branch representations recompute under both references;43fullsuite tests includingCUDA passed, then9metric regressions passed including the new unknown-retained case. Final fullsuite/dashboard rerun is recorded in the corresponding XML/JSON artifacts. No pilot/final/lab execution was initiated; wait for explicit scaling authorization.
''')
section('README.md','## Phase 1.5 review','''
Development investigation completed on the same ten smoke records. **Pilot is not started and is not recommended yet.** E4 (critic-only, no mandatory NLI) is the provisional simpler candidate; human validation and verifier reliability remain unresolved.

- [Final numerical results, candidate decision and limitations](docs/PHASE1_5_VALIDATION_REPORT.md)
- [Root causes](docs/SCIENTIFIC_ROOT_CAUSE_ANALYSIS.md), [methodology](docs/METHODOLOGY_V2.md), [model qualification and GPU costs](docs/MODEL_AND_VERIFICATION_VALIDATION.md)
- [Experiment ledger](docs/EXPERIMENT_LEDGER.md), [metric definitions](docs/METRIC_DEFINITIONS_AND_VALIDATION.md), [human protocol](docs/HUMAN_ANNOTATION_PROTOCOL.md), [research log](docs/RESEARCH_LOG.md)
- Saved comparison: `results/development/phase15/comparison-v2/`; reproducibility evidence/source archive: `results/development/phase15/validation/`.

The dashboard now includes14saved-data views and both frozen/revised automated references. Select `comparison-v2` for the final version; prior runs remain available. No dashboard navigation launches inference. All historical smoke evidence remains unchanged.
''')
p=Path('configs/experiment-registry-v2.yaml');registry=yaml.safe_load(p.read_text(encoding='utf-8'))
registry['scope']='Phase 1.5 development complete on same ten smoke records; scientific validity and pilot readiness not established'
registry['phase15_comparison']='results/development/phase15/comparison-v2'
registry['candidate']='E4 provisional architecture; pilot not recommended yet'
for name,definition in {'E2':'same-model original sentence verification with exact source-span projection','E3':'cross-model original sentence verification with exact source-span projection','E4':'replay original atomic critic without NLI gate','E4-P':'revised critic prompt with full original evidence','E4-S':'same revised prompt with selected original evidence','E5-A':'audited selected-unit NLI with strict agreement policy','E5-B':'bounded secondary full-evidence review of disagreements','E5-C':'same review with explicit unresolved qualification'}.items():
    registry['conditions'][name]={'definition':definition,'status':'executed on same five FiQA and five RAGTruth development records; diagnostic only'}
registry['conditions']['E7']={'definition':'constrained factual revision','status':'deferred; no live execution justified while verification unreliable'}
p.write_text(yaml.safe_dump(registry,sort_keys=False),encoding='utf-8')
print('Consolidated existing documents and registry; approval boundary unchanged')
