"""Consolidate actual Phase1.6 observations; never synthesize experimental scores."""
from pathlib import Path
from collections import Counter
from statistics import mean
import argparse,json,sys,os
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.storage import atomic_json
from evaluation.paired_metrics import classification
p=argparse.ArgumentParser();p.add_argument('--candidate',required=True,choices=['E4','E8','E9','E11','MiniCheck-adapted']);args=p.parse_args()
base=Path('results/development/phase16');root=base/'comparison-v1';read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
analysis=read(root/'analysis.json');rows=read(root/'result.json');bench=read(base/'capability-summary-v2.json');cost=read(root/'cost.json')
variants=read(base/'extraction-v1/variants.json');fixtures=read(base/'extraction-v1/fixture-results.json');fallback=read(base/'extraction-v1/common-population-v2-provenance.json')
pct=lambda x:'N/A' if x is None else f'{100*x:.2f}%'
ratio=lambda m:f"{m['numerator']}/{m['denominator']} ({pct(m['value'])})"
def summary(group):return analysis[group]['correction']['datasets']['ragtruth']['conditions']
def estimate(b,key):return b['metrics'][key]['micro']

doc=['# Phase 1.6 validation report',f'\nProvisional working title: **CriticRAG: Evidence-Grounded Atomic Claim Verification for Information-Preserving Hallucination Mitigation**. Selected development candidate: **{args.candidate}**. **Pilot readiness: no.** All tested instruction-verification contracts fail the predefined critical qualification gate; real human claim/correction validation is pending. Development improvements cannot establish scientific validity.',
'''\n## Scope and checkpoint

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

Correction metrics below use the same new Gemma3 independent reference for every available condition. They are automated and potentially wrong. Original human spans ground detection on original responses only. E5 cannot be compared on20records by pretending the missing15branches exist. Old/new subsets and all three tasks are separate. Unknown/invalid references retain Phase1.5v2 undefined-complete-metric rules.''']
tables=[]
for group in ['All','Original5','New15','QA','Data2txt','Summary','ExtractionFallback','NoExtractionFallback']:
    doc.extend([f'\n### {group}: {analysis[group]["records"]} source groups, {analysis[group]["claims"]} propositions',
      '\n| Policy | Branch coverage | Reference coverage | Supported retention | Removal precision | Removal recall | Removal F1 | Residual / original | TP/FP/FN/TN | Completeness /4 | Abstention |',
      '|---|---|---|---|---|---|---|---|---|---|---|'])
    for name,b in summary(group).items():
        cm=b['confusion_evaluable'];coverage=b['branch_coverage'];rates=[ratio(estimate(b,key)) for key in ['supported_retention','removal_precision_evaluable','removal_recall_evaluable','removal_f1_evaluable','fixed_denominator_residual_rate']]
        doc.append(f"| {name}{' (candidate)' if name==args.candidate else ''} | {coverage['available']}/{coverage['planned']} | {ratio(estimate(b,'evaluation_coverage'))} | {' | '.join(rates)} | {'/'.join(str(cm.get(k,0)) for k in ['tp','fp','fn','tn'])} | {b['completeness'] if b['completeness'] is not None else 'N/A'} | {ratio(b['abstention'])} |")
        tables.append({'group':group,'policy':name,'coverage':coverage['available'],'planned':coverage['planned'],**{k:estimate(b,k)['value'] for k in ['supported_retention','removal_precision_evaluable','removal_recall_evaluable','removal_f1_evaluable','fixed_denominator_residual_rate']},**cm,'completeness':b['completeness']})
doc.extend(['\n## Candidate differences and uncertainty','\nDifferences use comparable groups. Absolute rate differences are percentage points; relative differences are undefined when the comparator is zero. Intervals resample source groups with seed16017 and2,000 replicates. These are descriptive repeatedly inspected development intervals, not significance/generalization evidence. Paired mean-query differences and micro-ratio intervals have separate definitions in analysis.json.',
 '| Group / metric | Candidate value and95% interval | versusE1: absolute / relative | versusE4 | versusE5 |','|---|---|---|---|---|'])
for group in ['All','Original5']:
    b=summary(group)[args.candidate]
    for key in ['supported_retention','removal_precision_evaluable','removal_recall_evaluable','removal_f1_evaluable','fixed_denominator_residual_rate']:
        ci=analysis[group]['micro_ratio_uncertainty'][args.candidate][key]['ci95'];diffs=analysis[group]['differences'][args.candidate][key]
        cells=[]
        for comparator in ['E1','E4','E5']:
            v=diffs.get(comparator)
            cells.append('N/A: incomparable coverage' if v is None else ('N/A' if v['absolute'] is None else f"{100*v['absolute']:+.2f}pp")+' / '+pct(v['relative']))
        interval=f'[{pct(ci[0])}, {pct(ci[1])}]' if ci else 'N/A'
        doc.append(f"| {group}/{key} | {pct(estimate(b,key)['value'])}; {interval} | {' | '.join(cells)} |")
doc.append('''
The common reference population is derived from normalized propositions, whose semantic fidelity is not yet human validated. Exact final text/output ranges establish literal representation, not entailment. In E11, survival certificates establish exact source substrings; unextracted content and sentence-fragment implications remain limitations. The original42claims are additionally rescored under frozen Phase1 labels in original5-frozen-reference.json. Differences across reference versions must not be attributed to correction changes.

Original5 E4 uses the historical prompt and task representation as well as the older model, so its E8 comparison changes multiple factors. New15 E4 and E8 share the current ordinary prompt/full task and isolate the model change. E8/E9 isolate structured alignment on all20. Do not describe the All20 historical difference as a pure model effect. reference-drift.json quantifies old/revised Gemma2 versus new Gemma3 reference transitions without calling them adjudicated mistakes.

## Detection and localization against original human spans

Character metrics use unions of original-response intervals. Exact spans require exact interval equality. Overlap metrics use maximum one-to-one bipartite matching at IoU.1 and.5; one gold interval cannot produce multiple true positives. Clean-response false-positive counts are reported. Claim/source-overlap results are explicitly a projection proxy, not human truth for normalized claims.
''')
doc.append('\nDescriptive supported-retention/residual frontiers, requiring full branch coverage: '+json.dumps({g:analysis[g]['descriptive_retention_residual_pareto'] for g in ['All','Original5','New15','QA','Data2txt','Summary']})+'. These two-dimensional frontiers do not select a winner; removal precision, utility, qualification and cost remain necessary.')
for group in ['All','QA','Data2txt','Summary','Original5']:
    doc.extend([f'\n### Original-response detection: {group}','\n| Policy | Response F1 | Character P | Character R | Character F1 | Exact-span P / R / F1 | Overlap F1 IoU.1 / .5 | Clean false positives |','|---|---|---|---|---|---|---|---|'])
    for name,v in analysis[group]['detection'].items():
        doc.append(f"| {name} | {ratio(v['response']['f1'])} | {ratio(v['character_precision']['micro'])} | {ratio(v['character_recall']['micro'])} | {ratio(v['character_f1']['micro'])} | {pct(v['exact_span_precision']['micro']['value'])} / {pct(v['exact_span_recall']['micro']['value'])} / {pct(v['exact_span_f1']['micro']['value'])} | {pct(v['overlap_0.1']['f1']['value'])} / {pct(v['overlap_0.5']['f1']['value'])} | {v['clean_false_positive_responses']}/{v['clean_responses']} |")
doc.append('\nPer-hallucination-category character recall, all original label attributes, exact source offsets, detector outputs and raw per-response metrics are saved in analysis/result JSON. Category-specific recall does not pretend predictions of another category are false positives. The previous Phase1.5 finer-localizer regression remains excluded. New E10 quotes are evaluated independently from atomic projection; no response offsets are transferred to corrected text.')
if (base/'minicheck-v1/qualification.json').exists():
    mq=read(base/'minicheck-v1/qualification.json');valid=[v for v in mq.values() if v['supported'] is not None]
    binary=classification([not v['expected_supported'] for v in valid],[not v['supported'] for v in valid])
    correct=sum(v['supported']==v['expected_supported'] for v in valid)
    doc.append(f"\nMiniCheck binary authored qualification: {correct}/{len(mq)} correct, {len(valid)}/{len(mq)} evaluable; non-support confusion {binary}. This binary relation collapses UNSUPPORTED/CONTRADICTED/UNCERTAIN and is not directly comparable to four-state verifier accuracy. Adapted windows and fixed.5cutoff are not calibrated on these responses.")
doc.extend(['\n## Extraction fidelity and explicit failures','\n| Variant | Completed /20 | Claims | Mean source-character coverage proxy | Exact duplicates |12fixture marker passes |','|---|---|---|---|---|---|'])
for name in ['phi','qwen3']:
    values=[v[name] for v in variants.values()];completed=[v for v in values if v['status']=='completed']
    doc.append(f"| {name} | {len(completed)}/20 | {sum(v['proxies']['claim_count'] for v in values)} | {mean(v['proxies']['source_nonspace_coverage'] for v in values):.3f} | {sum(v['proxies']['exact_duplicate_claims'] for v in values)} | {sum(v[name]['markers_preserved'] for v in fixtures.values())}/12 |")
doc.append(f"\nThere are {len(fallback['fallbacks'])} common-population fallback records: "+', '.join(v['id'] for v in fallback['fallbacks'])+'. Exact original source sentences replace only empty/failed extraction in a versioned common-v2 population. Old common-v1 and failed outputs remain intact. All20records remain visible. These fallback sentences are not claimed atomic; fallback-stratified sensitivity is required before interpreting claim-level quality. No model verdict or human span determines fallback.')
doc.append('''
The additional12authored extraction cases span all three tasks and test negation, conditions, quantifiers, attribution, unknown structured values, units, percentages, entity relations, temporal binding, modality and comparison. Marker/coverage/duplicate/offset metrics are proxies, not semantic fidelity, atomicity or completeness scores. A marker can appear somewhere while being attached to the wrong proposition. Broader natural20output comparison and two-reviewer fidelity forms are prepared; genuine adjudication is pending. Fewer claims never imply fewer hallucinations.

The guard failure is partly an implementation limitation: a modal in one clause was applied to a separate recommendation/relative-clause proposition. The isolated v2 guard replays four saved rejected outputs with zero new model calls, routing ambiguous modal scope to REVIEW_REQUIRED. It still rejects a lost modal from an unambiguous single clause. This diagnostic does not replace the active frozen population or establish semantic fidelity; original failed variants and fallback controls remain intact.

## Actual answer utility and task compliance

Answer relevance/completeness/faithfulness/coherence/usefulness are automated full-original-task judgments, not factual correctness. Identical answer strings are scored once per record with opaque IDs; no policy/primary verdicts reach the judge. General correctness and newly introduced semantic errors require human review. E11 structurally adds no characters from outside source except explicit full abstention text, but deletion can damage syntax or pragmatic meaning. Word-limit checks are deterministic whitespace-word estimates; format/content adequacy remains human-pending.

| Policy | Relevant /4 | Coherent /4 | Useful /4 | Word-limit passes / eligible | Rubric coverage |
|---|---|---|---|---|---|''')
for name in sorted({n for r in rows for n in r['conditions']}):
    eligible=[r for r in rows if name in r['conditions']];scored=[r['answer_evaluation'][name] for r in eligible if name in r.get('answer_evaluation',{})]
    limits=[r['conditions'][name]['task_compliance']['word_limit_satisfied'] for r in eligible if r['conditions'][name]['task_compliance']['word_limit_satisfied'] is not None]
    averages=[f'{mean(v[key] for v in scored):.2f}' if scored else 'N/A' for key in ['relevance','coherence','usefulness']]
    doc.append(f"| {name} | {' | '.join(averages)} | {sum(limits)}/{len(limits)} | {len(scored)}/{len(eligible)} |")
doc.append('\n## Representative observed cases\n\nThese cases are source-grounded diagnostic traces, not invented human claim judgments. Inspect the complete task/evidence before judging normalized proposition correctness.')
for category,predicate in [('Detected original human span',lambda r:bool(r['dataset_record']['annotations']) and r['detection']['E8']['character_recall']['numerator']>0),
 ('Missed original human span',lambda r:bool(r['dataset_record']['annotations']) and r['detection']['E8']['character_recall']['value']<1),
 ('Clean response falsely flagged',lambda r:not r['dataset_record']['annotations'] and r['predicted_spans']['E8']),
 ('Source-preserving correction',lambda r:r['conditions']['E11']['removed_original_spans'])]:
    r=next((r for r in rows if predicate(r)),None)
    if r:
        doc.append(f"\n**{category}: {r['id']} ({r['task_type']})** — E8 predicted spans {r['predicted_spans']['E8']}; original gold spans {[(g['start'],g['end'],g['label_type']) for g in r['dataset_record']['annotations']]}; E11 deleted {r['conditions']['E11']['removed_original_spans']}. Original response and every evidence/claim/verdict are retained in result.json.")
        if r['dataset_record']['annotations']:doc.append('Original human-marked excerpt: “'+r['dataset_record']['annotations'][0]['text'][:180]+'”.')
        judged=r['policy_judgments']['E8']['judgments'];example=next((c for c,j in zip(r['claims'],judged) if j['verdict'] in {'UNSUPPORTED','CONTRADICTED'}),r['claims'][0])
        verdict=next(j for j in judged if j['claim_id']==example['claim_id'])
        doc.append(f"Proposition {example['claim_id']}: “{example['text']}” — E8 {verdict['verdict']}. Evidence rationale: {verdict['rationale']}")
    else:doc.append(f'\n**{category}:** no observed example met this criterion; no successful case is invented.')
doc.extend(['\n## Computational performance',f"\nControlled run: {cost['calls']} recorded LLM calls, {cost['full_gpu_calls']} with full-GPU checks before and after; sampled device peak {cost['sampled_peak_device_bytes']/2**30:.3f}GiB. Qualification/extraction/MiniCheck costs are separate artifacts. No original-response generation or retrieval was performed. Device-wide sampled memory is not exclusive allocation and may miss unsampled peaks.",
 '\n| Stage | Calls including retries | Call seconds |','|---|---|---|'])
for name,v in cost['stages'].items():doc.append(f"| {name} | {v['calls']} | {v['call_seconds']:.2f} |")
doc.extend(['\n## Provisional objective check','\nThese numerical checks use diagnostic references. Passing a number would not override failed critical qualification or pending human validation.','\n| Objective | Proposed target | Observed candidate | Numerical target met |','|---|---|---|---|'])
for key,target in [('supported_retention',.95),('removal_precision_evaluable',.90),('removal_recall_evaluable',.80),('removal_f1_evaluable',.85)]:
    value=estimate(summary('All')[args.candidate],key)['value'];doc.append(f"| {key} | {pct(target)} | {pct(value)} | {value is not None and value>=target} |")
det=analysis['All']['detection'].get(args.candidate,{})
value=det.get('character_f1',{}).get('micro',{}).get('value');doc.append(f"| Original-response characterF1 |70%|{pct(value)}|{value is not None and value>=.7}|")
doc.extend(['|Critical semantic qualification|No unresolved failures|Unresolved|False|','|Human validation|Actual independent judgments|Pending|False|'])
doc.append('''
Per-record verification time, per-call token throughput/load time, before/after placement, stage elapsed/load/unload and GPU-utilization samples are persisted. Single RTX3050Laptop6GiB residency is enforced sequentially; CPU inference fallback is prohibited. CPU tokenization, I/O and lightweight bookkeeping remain necessary. Specialized MiniCheck uses CUDA batch1 and explicit covering2048token windows; its binary score cannot substitute for a contradiction verdict. It is an adapted baseline, not a reproduction of published headline results.

## Research questions and remaining limits

RQ1: atomic detection is measured against original human spans but remains limited by extraction and coarse projection; normalized-claim human truth is pending. RQ2: structured alignment is worse on fixed qualification; natural E8/E9 comparisons are diagnostic, with all failures retained. RQ3: preservation–mitigation tables and actual answer checks expose deletion/abstention costs; no automated reference alone establishes correction reliability. RQ4: per-task character/exact/overlap metrics isolate direct quotes from classification/projection; failed historical localizers remain excluded.

No method is promoted because it merely retains everything, deletes everything, or yields favorable judge labels. Critical capability failures, authored-reference ambiguity, evaluator instability, mixed atomic/sentence fallback, incomplete semantic coverage, one hardware/seed and small inspected development groups prevent a scientific-readiness claim. Corrected answers need actual two-reviewer assessment and adjudication. Do not introduce extra retrieval, unconditional voting, unsupported factual rewriting or arbitrary confidence thresholds to hide these limits.

## Reproducibility and next human action

`execution-progress.json` and `progress.json` record successful steps, failed attempts, exact commands/logs and next action. RunStore stage payloads are immutable and checksum-verified. `phase16_execute.py` skips completed steps and resumes pending operations under exact manifests. `phase16_validate.py` verifies historical hashes, all20records, original42IDs, actual output/source certificates, metric recomputation, GPU checks and actual completed-run resume without new calls. Source ZIP/hash inventories and dependency/test/dashboard results are under validation. A dirty Git tree requires the snapshot, not just HEAD. No clean-host or stochastic-repeatability claim is made.

Use `.venv\\Scripts\\python.exe -m streamlit run dashboard/app.py` to open the saved-data observatory, then choose phase16-comparison-v1. Navigation does not infer. Historical FiQA and earlier RAGTruth runs remain accessible.

Human action: two independent reviewers complete human-review-v1/reviewer-A/B-claims.jsonl and human-answers-v1 answer/fidelity forms. Keep ADMIN files private. Run phase16_annotation_workflow.py / phase16_answer_review.py for validation/agreement and blank disagreement tasks; a real adjudicator supplies reasons and exact evidence. phase16_import_adjudication.py imports actual resolved claim labels without altering original model outputs. No annotation has been fabricated.

Pilot50, final300 and laboratory deployment remain unexecuted and unauthorized. Stop here for review; resolve human/capability blockers and freeze a defensible protocol before any scaling authorization.
''')
doc.append('''
## Method selection and answer-judge failure audit

E8 (ordinary Qwen3) is the provisional development method, not a qualified method for scaling. It uses the simpler contract and achieves 12/16 error removals versus E9's 9/16, removal F1 54.55% versus 51.43%, and qualification 25/32 versus 20/32. E9 is a meaningful alternative: supported retention is 160/170 (94.12%) versus E8's 154/170 (90.59%), and original human-span character F1 is 35.61% versus 14.35%. Thus neither dominates; selecting E8 prioritizes mitigation and the stronger semantic qualification result without additional structural complexity. No post-hoc weighted aggregate or significance claim resolves this tradeoff. On the new fifteen, both remove 6/7 judged errors, with E9 losing nine supported propositions versus E8's thirteen. That subset favors further investigation of E9, not a universal E8-superiority claim.

E11 removes only 1/16 judged errors despite retaining every supported proposition, so preservation alone does not justify it. MiniCheck removes 10/16 but loses 39/170 supported propositions; its 30/32 binary qualification does not transfer to safe deletion. E10's character F1 of 4.01% and clean-response false positives on 10/13 reject it as a reliable localizer. E5 remains a historical five-record comparison only.

The saved answer-judge probe (answer-judge-probe-v1/bias.json) completed all three stages and ten calls. In both ordering seeds, the judge gives the abstention completeness/usefulness 4/4 and the factually wrong answer usefulness 4/4. Wrong-answer faithfulness varies from 1 to 3; identical answer copies both receive all fours. Concise and verbose correct examples tie. This tiny authored probe cannot estimate population bias, but it demonstrates that near-ceiling utility/completeness in the main comparison is not evidence of successful preservation or factual correction. These rubric scores are descriptive artifacts only and were excluded from the candidate-selection justification. Real independent answer review remains necessary.
''')
Path('docs/PHASE1_6_VALIDATION_REPORT.md').write_text('\n'.join(doc)+'\n',encoding='utf-8')
local=['# Hallucination localization analysis — Phase 1.6','\nThe previous finer localizer is excluded. E10 directly predicts minimal error-bearing exact original-response quotes from full task/source; it does not see atomic verdicts or original human annotations. Exact substring validity is structural only. Coarse E4/E8/E9 projection and E10direct quotes are evaluated separately; E11 correction uses complete source anchors and rejects shared supported/uncertain anchors.','\nOriginal human spans remain unchanged, with label_type/meta/implicit_true/due_to_null available in evaluation-only records. New corrected text never inherits their offsets. Response, union-character, exact-span and one-to-one IoU.1/.5 comparisons are in comparison-v1/analysis.json, by task and old/new subsets.','\n| Scope/policy | Predicted char precision | Char recall | Char F1 | Exact-span recall |','|---|---|---|---|---|']
for group in ['All','QA','Data2txt','Summary','Original5']:
    for name,v in analysis[group]['detection'].items():local.append(f"| {group}/{name} | {ratio(v['character_precision']['micro'])} | {ratio(v['character_recall']['micro'])} | {ratio(v['character_f1']['micro'])} | {ratio(v['exact_span_recall']['micro'])} |")
local.append('''
Interpretation separates classification failure (bad proposition not flagged), projection failure (wrong corresponding words), overly broad source anchors, overly narrow quotes, and actual offset errors. Exact offsets are checked for every returned quote; invalid quotes receive bounded retries and explicit INVALID status, never arbitrary expansion. All raw predictions remain for review. Failed extraction uses exact source sentences with unvalidated atomicity. Source-group/claim dependence and small counts preclude significance claims. Category recall and clean false positives constrain apparently good aggregate overlap; a few long spans cannot establish faithful localization. The final validation report gives the candidate decision and unresolved targets.
''')
Path('docs/HALLUCINATION_LOCALIZATION_ANALYSIS.md').write_text('\n'.join(local)+'\n',encoding='utf-8')
atomic_json(root/'candidate-decision.json',{'candidate':args.candidate,'scientific_readiness':False,'human_validation':'pending','critical_qualification_passed':False,'rationale':'See consolidated report; joint preservation/mitigation/utility/cost comparison, not single-metric optimization','pilot_authorized':False})
os.environ.setdefault('MPLCONFIGDIR',str(Path('.cache/matplotlib').resolve()))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
frame=pd.DataFrame(tables);frame.to_csv(root/'policy-metrics.csv',index=False);(root/'policy-metrics.tex').write_text(frame.to_latex(index=False,na_rep='N/A'),encoding='utf-8')
for group in ['All','QA','Data2txt','Summary']:
    fig,ax=plt.subplots(figsize=(7,5),layout='constrained');values=frame[frame['group']==group]
    for _,v in values.iterrows():
        if v['policy']=='E5':continue
        ax.scatter(v['fixed_denominator_residual_rate'],v['supported_retention']);ax.annotate(v['policy'],(v['fixed_denominator_residual_rate'],v['supported_retention']),xytext=(4,4),textcoords='offset points')
    ax.set(xlabel='Residual bad / original evaluable claims',ylabel='Supported retention',title='RAGTruth '+group+' — automated diagnostic reference',ylim=(-.03,1.05))
    fig.savefig(root/(group+'-tradeoff.png'),dpi=180);fig.savefig(root/(group+'-tradeoff.svg'));plt.close(fig)
print('Consolidated observed results, localization, candidate decision, CSV/LaTeX and plots')
