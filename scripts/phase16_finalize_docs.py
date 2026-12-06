"""Append Phase1.6 outcomes without rewriting historical research sections."""
from pathlib import Path
import json,argparse
p=argparse.ArgumentParser();p.add_argument('--candidate',required=True);args=p.parse_args()
base=Path('results/development/phase16');read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'));a=read(base/'comparison-v1/analysis.json')
def append(path,marker,text):
    p=Path(path);old=p.read_text(encoding='utf-8').split(marker)[0].rstrip();p.write_text(old+'\n\n'+marker+'\n\n'+text.strip()+'\n',encoding='utf-8')
append('docs/HUMAN_ANNOTATION_PROTOCOL.md','## Phase 1.6 RAGTruth-only review','''
Active materials are results/development/phase16/human-review-v1 (42original RAGTruth claims, two reviewer copies, ADMIN priorities/reference keys separate) and human-answers-v1 (opaque actual corrected-answer/fidelity tasks). No real new labels are available. Review original task/response, exact claim offsets and complete source evidence; do not expose model verdicts, policy names or original human hallucination spans during independent claim/fidelity labeling. Prioritize the14changed references, supported losses, retained bad content, negation/time and extraction disagreements via coordinator-only keys. Reviewers label source faithfulness and external correctness distinctly; original implicit_true/due_to_null annotations can differ from logical world-truth judgments.

Use two independent annotators. Claim verdicts: SUPPORTED/UNSUPPORTED/CONTRADICTED/UNCERTAIN, with exact evidence quotes for support/conflict. Extraction ratings cover entity/predicate/value, dates/units, negation/quantifiers, conditions/modality/attribution, coverage, atomicity, redundancy and invented information. Answer correctness: CORRECT/PARTIALLY_CORRECT/INCORRECT/UNCERTAIN; completeness/coherence0–4; preservation YES/PARTIAL/NO/UNCERTAIN; inspect requested word limits/formats and quote any newly introduced error. Deletion can create misleading fragments even without new source words.

phase16_annotation_workflow.py validates actual claim forms and records raw agreement/kappa/coverage plus blank disagreement tasks. phase16_answer_review.py validates real answer forms and measures correctness agreement and rubric differences. A human adjudicator supplies identity, verdict, evidence and reasons; phase16_import_adjudication.py imports those actual labels and compares automated references. Original independent forms and model judgments remain immutable. Blank forms fail import; no majority-vote human reference is fabricated. Fidelity forms are prepared for qualitative/quantitative adjudicated review; no semantic-fidelity score is claimed before real ratings.

Future primary allocation is RAGTruth-only development20/pilot50/final300; FiQA review rosters remain historical. Source-group reservations and outcomes are separate. No pilot/final response inference or final review annotation has been performed. Actual human action remains pending, not a reason to invent labels or mark readiness.
''')
append('docs/METRIC_DEFINITIONS_AND_VALIDATION.md','## Phase 1.6 additions','''
phase16/evaluation.py adds explicit incomplete historical-condition coverage: E5has5/20branches, never an implicit20record result. E1/E4/E8/E9/E11 use the common186proposition/source-sentence population (old42unchanged); extraction failures fall back transparently to source sentences. Interpret atomic metrics with that mixed-population limitation; fallback/no-fallback and original5/new15 are separately reported.

Original human span metrics include response confusion, union character micro/macro rates, exact-span P/R and maximum one-to-one overlap matching at IoU.1/.5. Empty prediction precision is undefined; clean-response false positives are explicit. Original normalized-claim human truth is unavailable: source-overlap claim metrics are proxies only. Original implicit_true/due_to_null/meta/category attributes remain attached to evaluation data, never inference. Human annotations are not transferred to corrected text.

Source patching stores exact survivor certificates and rejects partial anchor deletion or removal of overlapping supported/uncertain/invalid claims. Complete normalized propositions are checked against actual final output; ledger intent is insufficient. General correctness/new semantic errors remain human-pending. Original-task word counts are deterministic proxies with eligibility; full task answer rubrics remain automated. Identical answer strings share a score per record. All references, unknown counts, numerators/denominators and macro eligibility remain explicit.

Source-group bootstrap uses seed16017/2000replicates; micro-ratio intervals resample counts while paired-query difference intervals average per-source rate differences. These are different estimands. Zero denominator replicates are excluded with coverage. No significance/generalization claim is made on20inspected source groups. Candidate comparisons against E5 are restricted to original5; All20 E4−E8 includes historical prompt provenance, while New15 isolates model change and E8−E9 isolates structure.

New tests cover one-to-one matching, competing interval assignments, exact source survivors, shared good/bad anchor protection, partial-overlap rejection, public loader gold-field rejection despite matching hashes, verifier payload isolation, missing-condition coverage, blank-human-form rejection and modal-scope guard regression. Final XML/JSON evidence is under results/development/phase16/validation and corresponding test/dashboard files.
''')
append('docs/EXPERIMENT_LEDGER.md','## Phase 1.6 completed controlled development',f'''
RAGTruth only. Git41f4ac7 checkpoints Phase1.5 source/provenance; raw historical hashes remain unchanged. Twenty fixed training source groups, six generators,7QA/6Data2txt/7Summary and7bad/13clean; metadata-only50pilot/300finalreservations are disjoint and unexecuted. All record IDs and original attributes remain preserved.

| Intervention | Observation / decision |
|---|---|
| New verifier benchmark |32development+32qualification fixtures,16categories; all ordinary/structured Qwen/Gemma protocols fail critical gate; no tuning afterward |
| Structured component alignment | Qwen25→20/32 and Gemma25→21/32 qualification; rejected as assumed improvement; natural E8/E9 data retained |
| Reference audit | Versioned development entity-label erratum; post-qualification existential label sensitivity retained separately; no prompt changes or discarded outputs |
| Tokenizer compatibility | Installed GGUF converter lacks Qwen3 architecture; exact pinned GGUF tokenizer metadata adapter; runtime backend bounds/full-GPU checks pass; initial failed attempt preserved |
| Extraction | Phi18/20,176claims; Qwen18/20,228claims; lexical12fixture scores9/12,10/12; semantic fidelity pending |
| Guard-scope correction | Saved-output replay identifies modal-scope overreach; ambiguous cases REVIEW_REQUIRED, zero new inference, no active population replacement |
| E4/E8/E9 | Same common186propositions; original42unchanged; original5 E4 reuses historical contract, new15 model comparison isolated |
| E10 | Direct exact error-quote localization, independent of atomic verdicts; original-human metrics by task |
| E11 | Full source-anchor deletion requires bad overlapping claims+direct error quote; exact output survivors; no factual rewrite |
| MiniCheck-adapted | Pinned published binary grounding checkpoint, explicit2048token windows and max support; separate diagnostic baseline, not published-score reproduction |
| Human workflow |42claims, actual answer/fidelity outputs, two blank reviewer copies, agreement/adjudication import; actualhumanlabels0 |
| Selection |{args.candidate} provisional development candidate; no critical-qualified verifier; no pilot-readiness claim |

All natural-policy results, original5/E5 comparisons, task-specific rates, source-group intervals, failed operations and costs are in PHASE1_6_VALIDATION_REPORT.md and comparison-v1. Historical FiQA remains available but inactive. No pilot/final/lab inference was executed.
''')
append('docs/RESEARCH_LOG.md','## Phase 1.6 — RAGTruth-exclusive development',f'''
Recovered/verifiably checkpointed Phase1.5 at41f4ac7; preserved all historical raw evidence. Froze the official RAGTruth revision and20source-group development manifest with oldfive, three task categories, six generators and clean/bad coverage. Reserved50+300metadata only; no held-out outcomes used for optimization. Removed retrieval improvement and cross-dataset claims from active contribution.

Acquired pinned Qwen3/Gemma3 4B candidates and MiniCheck baseline under strict single6GiBGPU execution. Exact GGUF tokenizer metadata resolves converter compatibility; failures/download/socket retries are logged. Broader authored capability tests show all critical gates fail and structured alignment performs worse. Kept fixed-v2 scores and versioned authored-reference sensitivity; no qualification prompt tuning or favorable-case selection.

Executed separate extraction, fixed common-population E4/E8/E9, independent direct localization and source-preserving E11 correction. Phi/Qwen guard failures remain, two exact-source fallbacks keep every record visible. A no-inference replay routes multi-clause modal scope ambiguity to human review rather than silently rejecting legitimate independent clauses. Automatic support/correction metrics remain unvalidated; original-human spans evaluate only original-response detection. All3task outputs and old/new subsets remain separate.

Selected{args.candidate} as provisional candidate according to the consolidated joint-tradeoff report; no tested verifier is scientifically cleared. Prepared42claim and actual corrected-answer/fidelity forms for two real reviewers, with separate ADMIN keys; actualhumanannotations0. Updated15view observatory retains historical FiQA and reads only saved artifacts. Durable progress/commands/checkpoints/source snapshots support interruption recovery without repeated successful inference. Pilot50/final300/lab remain unexecuted and require explicit future authorization after review.
''')
append('docs/METHODOLOGY_V3.md','## Final development selection',f'''
Selected{args.candidate} as the provisional development candidate. The final report compares all active policies, E1/E4 and original-five E5, raw counts, task subsets, automated-reference sensitivity, actual answer utility and cost. This is not a qualified verifier or a readiness declaration. Critical qualification/human validation remain blockers. Keep E9 structured reasoning, E10direct localization and E11 source patching only if their measured joint benefit justifies added complexity; otherwise retain the simpler control. No mandatory NLI gate or unconditional multi-model voting is reinstated. See PHASE1_6_VALIDATION_REPORT.md for the observed selection rationale and unmet objectives.
''')
append('README.md','## Phase 1.6 — active RAGTruth-only research',f'''
Working title: **CriticRAG: Evidence-Grounded Atomic Claim Verification for Information-Preserving Hallucination Mitigation**. FiQA remains historical. No retrieval-improvement or cross-dataset contribution is claimed.

Twenty fixed RAGTruth source groups were used for controlled development across QA/Data2txt/Summary. Candidate:{args.candidate}, provisional. **Pilot is not started; critical verifier qualification and real human validation remain unresolved.**

- [Consolidated Phase1.6 results, comparisons and readiness](docs/PHASE1_6_VALIDATION_REPORT.md)
- [RAGTruth protocol](docs/RAGTRUTH_EXPERIMENTAL_PROTOCOL.md), [capability benchmark](docs/VERIFIER_CAPABILITY_BENCHMARK.md), [localization](docs/HALLUCINATION_LOCALIZATION_ANALYSIS.md), [methodologyV3](docs/METHODOLOGY_V3.md)
- Artifacts:`results/development/phase16/comparison-v1/`; progress:`results/development/phase16/progress.json` and`execution-progress.json`; exact source/test/resume evidence:`results/development/phase16/validation/`.
- Run dashboard:`.venv\\Scripts\\python.exe -m streamlit run dashboard/app.py`; select`phase16-comparison-v1`. Historical FiQA/RAGTruth remain accessible; navigation never runs inference.
- Human action: two independent reviewers complete blank claim/answer/fidelity forms, then adjudicate disagreements using evidence; see[annotation protocol](docs/HUMAN_ANNOTATION_PROTOCOL.md). No artificial human labels are present.

To recover an interruption, run`scripts/phase16_progress.py` and inspect current logs before resuming`scripts/phase16_execute.py`. Successful steps and immutable per-call checkpoints are reused. Do not rerun directory-creating sampling/report aggregation scripts over existing immutable artifacts. The metadata reservations for50pilot/300finalresponses do not authorize inference.
''')
print('Updated maintained research documents and README; historical sections preserved')
