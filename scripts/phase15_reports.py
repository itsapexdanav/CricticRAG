"""Build consolidated review documents from actual persisted Phase 1.5 observations."""
from pathlib import Path
from collections import Counter
import json
import xml.etree.ElementTree as ET
from statistics import mean
base=Path('results/development/phase15'); root=base/'comparison-v2'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
a=read(root/'analysis.json'); rows=read(root/'result.json')
pct=lambda x:'N/A' if x is None else f'{100*x:.2f}%'
ratio=lambda m:f"{m['numerator']}/{m['denominator']} ({pct(m['value'])})"
metric=lambda v,k:v['metrics'][k]['micro']
lines=['# Phase 1.5 validation report',
'''\nPhase 1.5 implementation and authorized development experiments are complete. **Do not scale to the pilot yet.** Select the E4 critic-only architecture as a provisional, simpler research candidate, not a validated production method. The strongest demonstrated improvement is removing the mandatory NLI gate; reliable hallucination mitigation and human-grounded evaluation remain unresolved. Pilot (25+25), final (150+150) and laboratory deployment have not started.

All comparisons reuse the same five FiQA drafts and five original RAGTruth responses, initial evidence and 84 original claim IDs. E1/E5 reuse the original answers exactly. E2/E3/E4-P are actual additional GPU verification runs; E4 is a controlled replay of saved primary judgments; E4-S and E5-A/B/C are executed or deterministically derived from saved new judgments. No fresh generator sample or additional retrieval confounds the comparison. This is development evidence, not held-out confirmation.

## Confirmed root cause and metric correction

Independent reconstruction of all three attempts and all 84 claims attributes 53/57 supported losses to primary SUPPORTED judgments vetoed by strict NLI agreement, and 4/57 to primary/reference disagreement. These are decision-path causes relative to the frozen automated reference, not adjudicated claims of which model was factually wrong. No renderer/ledger mismatch was found. The suspected cross-window support/conflict veto accounts for zero of these specific losses. NLI label mapping and premise/hypothesis ordering are correct; model semantics and input granularity are the demonstrated limitations.

RAGTruth original E5 has TP=10, FP=22, FN=0, TN=9 and one removed INVALID-reference item. Its evaluable removal precision is 10/32=31.25%, F1=20/42=47.62%; complete-population precision/F1 remain undefined. Complete precision bounds are 30.30–33.33%. Historical summary code omitted whole undefined rows from some aggregate numerators. Versioned metrics sum all raw counts and explicitly separate evaluable from complete-population quantities. Historical evidence is unchanged.

## Dataset-specific controlled results

All percentages below use the explicitly displayed fixed original evaluable populations. Bad means UNSUPPORTED or CONTRADICTED; these are automated references. Final-answer-denominator rates, separate states, qualification counts, macro eligibility, paired differences and all raw metrics are in the JSON summaries. A lower residual obtained by deleting supported content is not a success criterion. Frozen references have 41 evaluable claims per dataset; revised references have 42. The revised reference changes 2/42 FiQA and 14/42 RAGTruth labels. Neither reference is established ground truth.

Completeness is rescored uniformly on the full original task, with identical answer strings scored once per record. Earlier short-question rubric scores are retained separately. Original Phase 1 E1 completeness was 3.4/4 in both datasets, E5 2.0/1.4; the new common protocol yields the scores below. Changes between judge protocols cannot be attributed to correction quality.''']
for d in ['fiqa','ragtruth']:
    for ref in ['frozen','revised']:
        lines.extend([f'\n### {d.upper()} — {ref} automated reference',
          '\n| Policy | Supported retained | Bad remaining / original evaluable | Removal precision | TP / FP / FN / TN | Abstention | Completeness /4 |',
          '|---|---|---|---|---|---|---|'])
        for name,v in a['datasets'][d][ref]['conditions'].items():
            cm=v['confusion']
            lines.append(f"| {name}{' (candidate)' if name=='E4' else ''} | {ratio(metric(v,'supported_retention'))} | {ratio(metric(v,'fixed_denominator_residual_rate'))} | {ratio(metric(v,'removal_precision_evaluable'))} | {' / '.join(str(cm.get(k,0)) for k in ['tp','fp','fn','tn'])} | {ratio(v['abstention'])} | {v['completeness']:.2f} |")
lines.extend(['\n## Automated answer utility', '\nScores are full-task automated rubrics, not human correctness. Exact final-text word counts expose verbosity/deletion changes.',
 '| Dataset / policy | Relevance /4 | Coherence /4 | Usefulness /4 | Mean words | Qualified claims |', '|---|---|---|---|---|---|'])
for d in ['fiqa','ragtruth']:
    selected=[r for r in rows if r['dataset']==d]
    for name in ['E1','E4','E4-S','E5','E5-A','E5-B','E5-C']:
        values=[mean(r['answer_evaluation'][name][key] for r in selected) for key in ['relevance','coherence','usefulness']]
        words=mean(len(r['conditions'][name]['answer'].split()) for r in selected)
        qualified=sum(len(r['conditions'][name].get('qualified_claim_ids',[])) for r in selected)
        lines.append(f"| {d}/{name} | {' | '.join(f'{v:.2f}' for v in values)} | {words:.1f} | {qualified} |")
lines.extend(['\n## Candidate differences and uncertainty',
'''\nAbsolute differences below are percentage points; relative differences use the named comparator and are undefined for a zero comparator. Intervals are descriptive source/query-cluster bootstrap intervals (seed 17, 2,000 resamples, five clusters per dataset). Claims are not treated as independent samples. All-condition intervals, valid replicate counts and paired residual-difference intervals are saved in analysis.json and summaries. Five groups and repeated inspection cannot establish generalization or significance.''',
 '\n| Dataset / reference | Candidate metric | E4 value and 95% interval | E4 − E1; relative | E4 − E5; relative |', '|---|---|---|---|---|'])
for d in ['fiqa','ragtruth']:
    for ref in ['frozen','revised']:
        v=a['datasets'][d][ref]['conditions']['E4']
        for key in ['supported_retention','fixed_denominator_residual_rate','removal_precision_evaluable']:
            ci=v['uncertainty'][key]['ci95']; diffs=[]
            for comparator in ['E1','E5']:
                diff=v['differences'][comparator][key]
                diffs.append(('N/A' if diff['absolute'] is None else f"{100*diff['absolute']:+.2f} pp")+'; '+pct(diff['relative']))
            lines.append(f"| {d}/{ref} | {key} | {pct(metric(v,key)['value'])}; [{pct(ci[0])}, {pct(ci[1])}] | {' | '.join(diffs)} |")
lines.append('''
Under frozen references, E4 recovers 32 FiQA and 21 RAGTruth supported claims relative to E5, but leaves 7 RAGTruth bad claims versus E5's zero. Against E1 it removes 2/2 FiQA and 3/10 RAGTruth bad claims while losing 3/39 and 1/31 supported claims. Under revised references it removes 2/3 and 2/12 bad claims while losing 3/39 and 2/30 supported claims. Thus E4 preserves information substantially better than E5 but does **not** dominate E5 on residual error or establish adequate mitigation.

E4 completeness versus E1 is 3.0 versus 3.2 in each dataset (−0.2 points, −6.25%); versus E5 it gains 1.0 FiQA (+50%) and 1.8 RAGTruth (+150%) points. Abstention falls from E5's 2/5 and 3/5 to zero (−40/−60 percentage points). Automated scores cannot substitute for human utility judgments.

## Ablation decisions and hypotheses

* **Mandatory NLI gate: rejected.** E5-A still retains only 11/39 and 11/31 frozen-supported claims. At thresholds .50–.95, FiQA retention spans 10–13/39 and RAGTruth 10–11/31. No threshold fixes the preservation failure. Probabilities are uncalibrated; no calibration was claimed.
* **Aggregation: no inclusion justified.** Relevant-any, weighted, citation-guided and joint top-three were actually scored. At .80, joint evidence improves some NLI support, but a gate still sacrifices substantial information. Citation-only frequently lacks adequate evidence and must remain uncertain. Detailed aggregation counts are in analysis.json. NLI may remain a logged diagnostic, not a rejection rule or asserted contradiction detector; standalone reliable contradiction use remains unproven.
* **Secondary review: not selected.** E5-B frozen RAGTruth results (28/31 supported, 2/41 residual) look attractive, but revised labels yield 22/30 supported and 8/42 residual, with removal precision 4/12. This costs 62 secondary calls plus selection/NLI. On FiQA it performs worse than simpler E4 in both retention and residual error. Favorable old-reference scores do not justify promotion.
* **Qualification notices: not selected.** E5-C preserves unresolved propositions but still counts them as residual bad when appropriate. It offers no robust benefit over E4 and lowers RAGTruth completeness to 2.6. Qualifying a proposition is not correcting it.
* **Evidence selection: experimental only.** E4-P versus E4-S holds the revised prompt fixed, isolating selected versus full evidence. Selected evidence improves frozen supported retention (35→38 FiQA, 25→31 RAGTruth), but revised RAGTruth bad retention worsens from 7 to 11. E4 versus E4-P separately changes the verification prompt. E4-S is not robustly superior to E4 across both reference versions.
* **Sentence methods: not selected.** E2/E3 provide real simpler controls; exact original source-span projection is conservative. Neither consistently beats E4 across both datasets/references. Their many sentence candidates and retries also add cost; counts are not assumed equal to the 84 atomic claims.
* **Extraction: retain the revised contract as a provisional component requiring adjudication.** It fixes observed conditional/shared-time/ellipsis regressions on six authored fixtures and completed all ten saved drafts with 78 exact-offset claims. This new population is assessed separately and never substituted into the controlled 84-claim denominator. A general improvement in completeness, atomicity or semantic fidelity has not been measured by humans.
* **Localization: rejected.** 61/84 localizations return a valid smaller/exact quote; 23 fall back to the original source span. A substring is not proof of semantic alignment. Original detection with new projection worsens character F1 from 74/519=.1426 to 0/316=0. Selected detection with original projection reaches 104/656=.1585; with new projection it falls to 30/358=.0838. Exact-span matches remain zero; response F1 stays .80. No material localization success is established.
* **E6/E7: deferred.** Extra retrieval or new factual revision would confound the diagnosed verifier problem and require reliable re-verification. No inference for them was run.

The practical provisional architecture is the fixed draft → traceable atomic claims → full original evidence → one critic → explicit five-state ledger → exact claim rendering, with separate blinded evaluation. E4's measured result reuses the original critic outputs and original extraction population. Combining the new extractor or prompt with it is a future candidate variant, not the measured E4 result. Failed verifiers must be resolved/adjudicated before making that composition a pilot protocol.

## Representative traceable cases

These examples illustrate paths; support labels below are automated and require human adjudication. Full source text, evidence, probability windows, outputs and all 84 traces are saved in audit-v1/claim-forensics.jsonl and comparison-v2/analysis.json.
''')
predicates=[('Recovered supported information',lambda c:c['old_reference']['verdict']=='SUPPORTED' and c['new_reference']['verdict']=='SUPPORTED' and c['actions']['E5']!='retained' and c['actions']['E4']=='retained'),
 ('Supported information still lost',lambda c:c['old_reference']['verdict']=='SUPPORTED' and c['new_reference']['verdict']=='SUPPORTED' and c['actions']['E4']!='retained'),
 ('Residual bad proposition',lambda c:c['old_reference']['verdict'] in {'UNSUPPORTED','CONTRADICTED'} and c['new_reference']['verdict'] in {'UNSUPPORTED','CONTRADICTED'} and c['actions']['E4']=='retained'),
 ('Reference instability',lambda c:c['old_reference']['verdict']=='UNSUPPORTED' and c['new_reference']['verdict']=='SUPPORTED')]
for title,predicate in predicates:
    c=next((c for c in a['cases'] if predicate(c)),None)
    if c:
        lines.append(f"\n**{title}: {c['record']} / {c['claim_id']}**\n\n“{c['claim']}” Old/new reference: {c['old_reference']['verdict']}/{c['new_reference']['verdict']}; primary {c['primary']['verdict']}; original NLI {c['old_nli']}; E5 {c['actions']['E5']}; E4 {c['actions']['E4']}. Inspect saved quotations before treating this as a true factual category.")
lines.append('''
## Qualification, cost and scientific limits

The revised bounded verifier yields 10/14 critic, 11/14 secondary and 12/14 evaluator fixture matches, with zero INVALID fixture outputs. Critic and evaluator still fail the basic negation gate; secondary passes the basic subset but fails harder temporal/distractor/conflicting-source cases. Runs explicitly declare diagnostic use of unqualified roles. No alternative model was selected to maximize benchmark scores. DeBERTa scores 12/14 authored cases, including confident false contradiction on irrelevant evidence. The model report records exact artifacts and costs.

All 760 LLM calls in the combined comparison have full-residency placement checks before and after. CUDA selection/NLI and sequential loading are logged. Peak sampled device memory is 6,272,368,640 bytes (5.84 GiB), not a process allocation estimate. E3 has one NVML sampling error; placement checks still pass, but peak memory during that sampling gap is unknown. Reused generation/retrieval and old critic calls are not charged as new zero-cost inference. Actual call times exclude some lifecycle/tokenization/orchestration overhead; full stage times are also saved.

The synthetic bias probe shows identical scores under two answer orders, equal scores for concise/verbose correct answers and identical duplicate answers. It also awards an abstention relevance=3/usefulness=2 despite completeness=1, exposing leniency. This tiny probe cannot establish lack of order, length or latent family bias. Correctness remains N/A without an appropriate factual reference. Original human RAGTruth spans assess original response localization only; FiQA qrels assess retrieval only.

Human review is pending: 84 claim items and 20 blinded answer items pass the material audit; no labels were fabricated. A separate ID-only 50+50 future review roster is prepared without opening reserved records. Earlier existing whole-train annotation-alignment testing checked data integrity only; its default test is now restricted to the five saved RAGTruth smoke records. No held-out outcomes were used to optimize a policy. Repeated smoke inspection, correlated model errors, reference drift, extraction incompleteness, heuristic relevance, quantization, single hardware/seed and very small source groups limit all conclusions.

## Reproducibility and artifact map

* Primary derived comparison: `results/development/phase15/comparison-v2/` (100 branches, both summaries, analysis, CSV/LaTeX and PNG/SVG trade-off plots).
* Raw controlled checkpoints and snapshot: `controlled-v1/` (SQLite, 110 stages, 489 events, source.zip, complete manifest).
* Supplemental checkpoints: `sentence-ablations-v1/`, `prompt-control-v1/`, `answer-rubric-v1/`, `extraction-v1/`; qualification/probe and interrupted attempts remain alongside them.
* Git HEAD is `d91d4ddaefe79276d91726b0254c81e5357ed32d`, with a dirty working tree. HEAD alone does not reproduce these changes: use manifest code hashes, the controlled source.zip and `validation/final-source-phase15.zip` with its SHA256 inventory. Exact model digests/revisions, original dataset provenance, environment versions, hardware UUID, prompt contract and seeds are recorded. No commit was fabricated or created.
* `validate_phase15.py` checks actual resume without additional inference, immutable historical hashes, fixed populations, all 100 rendered branches, both metric versions, GPU placement and human material audit. All 14 checks pass. All 87 pre-existing historical files remain byte-identical.
* `final-tests.xml`: 44 tests pass, including two real CUDA correctness comparisons; one third-party Starlette/AnyIO deprecation warning. Dashboard saved-data tests cover all 14 views × three dataset filters, plus reference switching. No Streamlit service or inference is launched by navigation.

Use the existing pinned environment and artifact paths. To inspect a completed run, execute `.venv\\Scripts\\python.exe -m experiments.phase15_run --run-dir results/development/phase15/controlled-v1 --resume --allow-unqualified-development`; provenance mismatch fails closed. Run `scripts/validate_phase15.py` for the no-new-inference proof. `scripts/phase15_analyze.py` rebuilds derived statistics, and `scripts/phase15_reports.py` regenerates these two consolidated reports. Do not rerun qualification/output-creation scripts against existing immutable directories. A fresh full execution needs a new named directory and the recorded source/configuration; copying exact files is necessary because the tree is dirty. Cross-host reproduction and stochastic repeatability were not tested.

## Readiness decision

Engineering reproducibility is demonstrated locally. Information preservation is substantially improved by E4 relative to E5. Reliable verification, adequate RAGTruth mitigation, fine localization, calibrated confidence and human-grounded correctness are **not** demonstrated. Keep E4 as the provisional simple architecture and E4-S/E5-B as research comparators; require real adjudication of the existing review materials and targeted verifier repairs before proposing a frozen pilot protocol. No pilot/final/deployment authorization is inferred from this report.
''')
Path('docs/PHASE1_5_VALIDATION_REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

model=['# Model and verification validation — Phase 1.5','\nAll roles use pinned existing artifacts, with no new model downloads or score-driven replacement. Fixture success is not domain validity.','\n| Role | Artifact | Fixture result | Decision |','|---|---|---|---|']
for role in ['critic','secondary','evaluator','extractor']:
    q=read(base/f'qualification-{role}-v3/qualification.json')
    model.append(f"| {role} | {q['artifact']['tag']} | {q['passed']}/{q['total']}, INVALID {q['invalid']}; basic gate {q['basic_capability_passed']} | {'Targeted extraction regressions pass; fidelity pending' if role=='extractor' else 'Diagnostic only; expanded failures remain'} |")
model.append('''
DeBERTa `cross-encoder/nli-deberta-v3-base` revision `6c749ce3425cd33b46d187e45b92bbf96ee12ec7` has mapping 0=contradiction, 1=entailment, 2=neutral. Evidence is premise; claim is hypothesis. Legacy pair-construction tensors equal the standard paired tokenizer API on all 14 authored fixtures. Twelve expected states match. Irrelevant evidence and a some/all distinction produce false contradiction. Long-distance support, domain suitability and score calibration remain limitations. The .80 threshold is a held-fixed sensitivity anchor, not a calibrated probability guarantee.

Critic failures include negation, quantifier, temporal and conflicting-source handling; secondary failures include temporal, neutral distractor and conflicting sources; evaluator failures include negation and conflicting sources. A quote ID validates provenance, not entailment. Rationale-first prompting does not eliminate these failures. Earlier verdict-first trials and interrupted Windows export attempts remain saved, including raw responses. No invalid execution is silently treated as unsupported truth.

The old extractor passed 4/6 earlier coarse checks, but those checks missed loss of shared time and an elliptical predicate. The new six-fixture contract requires per-claim qualifiers and complete predicates; the quantifier case accepts two complete claims rather than insisting on one. Therefore 4/6→6/6 is not an unchanged-metric improvement estimate. Audited extraction on the ten saved drafts yields 78 claims (38 FiQA, 40 RAGTruth), with all exact source offsets valid and no technical failures; coverage/fidelity/duplication judgments require real review. The original 84 IDs remain the controlled population.

Generator Qwen 2.5 3B Q4_K_M drafts and BGE embedding/retrieval outputs are reused from the historical smoke; their quality is not newly established here. Qwen's new role is separate evidence review. Phi3.5 3.8B Q4_K_M uses context 6656/output1536; Llama3 8B Q4_0, Qwen and Gemma2 2B Q4_K_M verifier/rubric contexts use 8192/output768. Temperature, seed, exact tokenizer/backend and all other inference settings are recorded per raw call; seed17 is the main setting. BGE reranker performs new CUDA within-evidence selection, not retrieval expansion. See configs/model_artifacts and manifests for exact digests/revisions; no floating tag is accepted as the complete identity.

Strict GPU policy checks both placement and token budgets, rejects CPU fallback and truncation, and unloads models between stages. CUDA NLI and reranker use their pinned local checkpoints. Unavoidable tokenization/storage/orchestration and explicit retrieval correctness references use CPU.

## Observed combined-run LLM costs

These are new calls including retries and development evaluation, not end-to-end policy latency. Old E4 primary inference is reused and is not claimed free. E2/E3 use saved sentence populations with different call counts. Stage elapsed times include overhead; per-call sums do not.

| Stage | Calls | Call seconds | Mean tokens/s | Peak device GiB | Full GPU calls |
|---|---|---|---|---|---|''')
for stage,v in a['cost'].items():model.append(f"| {stage} | {v['calls']} | {v['sum_call_seconds']:.2f} | {v['mean_tokens_per_second']:.2f} | {v['peak_sampled_vram_bytes']/2**30:.3f} | {v['full_resident_calls']} |")
model.append('\n| GPU stage | Elapsed seconds | Telemetry sample errors |\n|---|---|---|')
for s in a['gpu_stages']:model.append(f"| {s['stage']} | {s['seconds']:.2f} | {len(s['sample_errors'])} |")
model.append('''
One NVML sampling error occurred during E3; full before/after placement checks pass but memory inside the gap is unknown. Memory values are sampled device-wide use, not exclusive allocation or a proof that no unsampled peak occurred. All compared model operations were run sequentially on RTX 3050 Laptop 6 GiB, UUID `GPU-2f52a94c-6c60-edb1-5816-452b89d3d5a0`; driver 610.60, Python3.11.9, torch2.7.1+cu128. Qualifications, extraction and synthetic bias-probe costs are separately preserved in their own GPU/raw-response artifacts and excluded from the 760-call comparison total.

## Evaluation isolation and selection

Independent claim payloads contain only question, complete original evidence, claim ID and text. Correction does not import evaluator outputs. Full-task answer scoring receives opaque answer IDs, source context and original task only, randomizes order and scores identical answer strings once. Old and revised reference labels are applied to every method, not selected per method. Revised claim reference coverage is 84/84 with zero INVALID states, but this is execution coverage, not factual accuracy.

Three synthetic bias groups (ten actual calls) show stable scalar scores under two orders and no concise/verbose difference in one easy case. Abstention leniency is observed. Latent family bias is unmeasured. Gemma's 12/14 fixture result and 14/42 RAGTruth label changes preclude claiming an independently validated judge. Human adjudication remains required.

The measured candidate is E4, single critic without mandatory NLI. It trades some residual error for much better preservation and lower model complexity. NLI/secondary/selected-evidence/localizer additions do not demonstrate robust net benefit under both reference versions. This is a provisional architecture decision; the current critic is not cleared for a scientific pilot.
''')
Path('docs/MODEL_AND_VERIFICATION_VALIDATION.md').write_text('\n'.join(model)+'\n',encoding='utf-8')
print('Updated two consolidated reports from saved observations')
