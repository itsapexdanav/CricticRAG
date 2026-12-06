"""Build Phase 1 reports from saved observations; no inference or label changes."""
from __future__ import annotations
from collections import Counter
from datetime import datetime,timezone
import json
from pathlib import Path
from statistics import mean
import subprocess

ROOT=Path('results/smoke/paired/smoke-20261206-v2r2')
def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))
rows=read(ROOT/'result.json')
summary=read(ROOT/'summary.json')
analysis=read(ROOT/'analysis.json')
events=read(ROOT/'events.json')
acceptance=read(ROOT/'acceptance.json')
dashboard=read(ROOT/'dashboard_validation.json')
resume=read(ROOT/'resume_validation.json')
def rate(metric):
    if metric is None or metric.get('value') is None:
        return 'N/A'
    return f"{metric['numerator']}/{metric['denominator']} ({metric['value']:.2%})"
def table(headers,values):
    return '\n'.join(['| '+' | '.join(headers)+' |','|'+'---|'*len(headers)]+['| '+' | '.join(str(v).replace('|','/').replace('\n',' ') for v in row)+' |' for row in values])
def branch_metric(dataset,condition,key):
    return summary['datasets'][dataset]['conditions'][condition]['metrics'][key]['micro']

lines=['# Phase 1 smoke-test report','',
'Date: 2026-12-06. Actual execution on the verified local RTX 3050 Laptop, 6 GiB. Only the same five FiQA and five RAGTruth IDs were used across three engineering attempts. No pilot/final records were inferred. The latest attempt reused r1 drafts/evidence without regenerating answers. Qualification fixtures are separate engineering inputs, not benchmark records.','',
'The latest run passed the saved engineering invariants, but research effectiveness is not established. Eight records completed and two completed with verification failures (one invalid independent claim label in each dataset). There were no record-level failures, no empty branch answers, and all ten paired branches were saved. Supported retention is poor; a lower residual error rate cannot be presented as successful mitigation.','',
f'Authoritative run: `{ROOT.as_posix()}`. `result.json` contains original responses/evidence, claims/offsets, judgments, decisions, answers, dataset annotations, metrics and errors. `state.sqlite` contains immutable stage state and checksums; `events.json` preserves raw requests/responses/retries. `manifest.json` and `source.zip` preserve configuration/model/environment/source identity. `gpu_telemetry.json`, `analysis.json`, `acceptance.json`, `resume_validation.json` and `dashboard_validation.json` provide validation evidence.','',
'## Accounting and fixed populations','',
table(['Dataset','Planned','Completed','Partial / invalid verification','Failed','Original extracted claims','Valid independent labels'],[
    [d,q['records'],q['successful_records'],q['partial_records'],q['failed_records'],analysis['datasets'][d]['original_extracted_claims'],rate(q['claim_evaluation_coverage'])] for d,q in summary['datasets'].items()]),'',
table(['Record','Status','Original claims','E5 retained','E5 abstained'],[[r['id'],r['status'],len(r['claims']),len(r['conditions']['E5']['retained_claim_ids']),r['conditions']['E5']['abstained']] for r in rows]),'',
'Every E1/E5 pair has identical draft text hash, initial evidence hash and original claim ID list. Every ledger retains every original claim ID. Source offsets were checked against the unchanged original response. FiQA rankings retain at least ten full documents; five are supplied. RAGTruth uses the original response/context and has no retrieval metrics. Source-anchor sentence boundaries make its predicted hallucination spans coarse.','',
'## Baseline and selective correction','',
'These rates use independent automated evidence labels, not human ground truth. UNSUPPORTED and CONTRADICTED count as bad claims; INVALID/UNCERTAIN do not become truth labels. Withheld claims count as information loss. Fixed residual uses the original evaluable claim denominator; final-answer rate uses retained evaluable claims. Undefined or incompletely judged removal scores remain N/A.','',
table(['Dataset','Condition','Residual / original evaluable','Bad / retained evaluable','Supported retention','Bad removal recall','Removal precision','Removal F1'],[
    [d,c,*[rate(branch_metric(d,c,k)) for k in ['fixed_denominator_residual_rate','final_unsupported_rate','supported_retention','removal_recall','removal_precision','removal_f1']]] for d in summary['datasets'] for c in ['E1','E5']]),'',
table(['Dataset','Condition','Total retained / original','Abstention','Branch coverage','Empty answers'],[
    [d,c,f"{q['retained_claim_count']}/{q['original_claim_count']}",rate(q['abstention_rate']),rate(q['coverage']),q['empty_answers']] for d,s in summary['datasets'].items() for c,q in s['conditions'].items()]),'',
'The E5 retention policy requires primary critic/NLI support agreement. The observed loss is a substantive blocker: FiQA retains only 4 of 39 independently supported claims and RAGTruth 9 of 31. No threshold was relaxed to improve these figures. Missing extraction can also hide information outside the extracted population; human extraction review remains essential.','',
'## Detection against original RAGTruth human spans','',
'The following is primary-critic detection on original responses (UNSUPPORTED/CONTRADICTED source spans), distinct from the E5 removal policy and independent evaluator. Reference annotations are the existing RAGTruth human labels.','',
table(['Level','Precision','Recall','F1'],[
    ['Response',rate(summary['datasets']['ragtruth']['response_detection']['precision']),rate(summary['datasets']['ragtruth']['response_detection']['recall']),rate(summary['datasets']['ragtruth']['response_detection']['f1'])],
    ['Character union',*[rate(analysis['datasets']['ragtruth']['span_micro'][k]) for k in ['character_precision','character_recall','character_f1']]],
    ['Exact span',rate(analysis['datasets']['ragtruth']['span_micro']['exact_span_precision']),rate(analysis['datasets']['ragtruth']['span_micro']['exact_span_recall']),'N/A']]),'',
f"Response confusion: {json.dumps({k:summary['datasets']['ragtruth']['response_detection'][k] for k in ['tp','fp','fn','tn']})}. Detection coverage is 5/5. Sentence anchors predict broad ranges and miss some short hallucination intervals; this explains why response detection and character overlap differ. No detection statistic is invented for FiQA without human truth. Claim-level automated disagreements are in `analysis.json`.",'',
'## Retrieval, citations and answer rubrics','']
retrieval=[]
for k in ['3','5','10']:
    metricrows=[r['retrieval']['metrics'][k] for r in rows if r['dataset']=='fiqa']
    retrieval.append([k,*[f"{mean(q[key]['value'] for q in metricrows if q[key]['value'] is not None):.4f}" for key in ['precision','recall','hit','ndcg']]])
lines += [table(['FiQA k','Mean precision','Mean recall','Hit rate','Mean nDCG'],retrieval),'',
          f"FiQA mean MRR over saved top-ten rankings: {mean(r['retrieval']['metrics']['mrr']['value'] for r in rows if r['dataset']=='fiqa'):.4f}. Qrels score retrieval only, not answer factual correctness.",'']
citation_rows=[]
answer_rows=[]
for dataset in ['fiqa','ragtruth']:
    selected=[r for r in rows if r['dataset']==dataset]
    for condition in ['E1','E5']:
        pairs=[]
        total=joint=0
        for row in selected:
            kept=set(row['conditions'][condition]['retained_claim_ids'])
            total+=len(kept)
            pairs += [p for p in row['citations']['pairs'] if p['claim_id'] in kept]
            joint+=sum((j.get('joint_nli') or {}).get('verdict')=='SUPPORTED' for j in row['citations']['joint'] if j['claim_id'] in kept)
        support=sum((p.get('nli') or {}).get('verdict')=='SUPPORTED' for p in pairs)
        invalid=sum(not p['valid'] for p in pairs)
        citation_rows.append([dataset,condition,len(pairs),invalid,rate({'numerator':support,'denominator':len(pairs),'value':support/len(pairs) if pairs else None}),rate({'numerator':joint,'denominator':total,'value':joint/total if total else None})])
        scored=[r['answer_evaluation'][condition] for r in selected if r.get('answer_evaluation')]
        answer_rows.append([dataset,condition,len(scored),*[f'{mean(q[key] for q in scored):.2f}' for key in ['evidence_faithfulness','completeness']],'N/A'])
lines += [table(['Dataset','Condition','Citation pairs','Invalid IDs','Cited-pair NLI support precision','Joint cited support / retained claims'],citation_rows),'',
'These are cited-only NLI estimates at threshold 0.8, not calibrated human citation accuracy. Literal source-sentence citation inheritance can overassign a citation to atomic propositions; absence of original RAGTruth citation IDs remains an actual coverage limitation. Inspect full pair/joint evidence and verdicts in query JSON.','',
table(['Dataset','Condition','Scored answers','Mean evidence support / 4','Mean completeness / 4','General factual correctness'],answer_rows),'',
'The rubric evaluator receives randomly/opaquely named answers without correction decisions. It does not choose correction actions. General factual correctness is N/A because no adjudicated factual references are supplied. For RAGTruth QA, the question is preserved; for Summary/Data2txt, the current short task label is used by the rubric while the original full prompt remains in dataset_record. Those rubric completeness values have limited task fidelity and need review.','',
'## GPU execution and latency','',
'The project CUDA tensor probe returned 14.0 on cuda:0. All 203 LLM calls observed in r2 passed before/after full-residency checks (`size_vram >= size`); strict transport requests num_gpu=999 and explicit main_gpu. Source r1 stores the five actual FiQA generation responses and GPU retrieval/reranking evidence; r2 copied these unchanged. No fresh FiQA generation occurred in r2. Encoder/NLI placement is asserted in code and its actual GPU qualification reports. CPU tokenization, source preparation, IO/networking, storage, rendering and small scalar/count/bootstrap bookkeeping are permitted infrastructure.','',
table(['Dataset','r2 LLM calls','Mean latency s','Median s','p95 s','Mean decoded tokens/s','Largest sampled call VRAM GiB'],[
    [d,q['llm_calls'],f"{q['llm_latency']['mean']:.3f}",f"{q['llm_latency']['median']:.3f}",f"{q['llm_latency']['p95']:.3f}",f"{q['tokens_per_second']['mean']:.2f}",f"{q['per_call_peak_vram_bytes']/2**30:.3f}"] for d,q in analysis['datasets'].items()]),'',
'Per-call rates are observed extraction/critic/evaluation calls including retries, not end-to-end throughput. R2 excludes reused retrieval/generation. NVML samples are device-wide and can miss brief peaks. NLI stage includes correction assistance, citation evaluation and source-alignment checks, so it is not a pure deployment-overhead benchmark. Stage load/unload timing, GPU utilization samples and raw events remain available.','']
source_events=read(ROOT.parent/'smoke-20261206-v2r1'/'events.json')
generation_calls=[e['raw_model_response'] for e in source_events if e['stage']=='draft' and 'raw_model_response' in e]
lines += [f"The source r1 generated five FiQA drafts in {sum(r['latency_seconds'] for r in generation_calls):.3f} summed call seconds (mean {mean(r['latency_seconds'] for r in generation_calls):.3f} s; mean decoded {mean(r['tokens_per_second'] for r in generation_calls):.2f} tokens/s). All five passed full residency; their largest sampled call peak was {max(r['gpu_telemetry']['peak_device_used_bytes'] for r in generation_calls)/2**30:.3f} GiB.",'',
table(['R1 reused stage','Wall seconds including stage lifecycle','Sampled peak GiB'],[
    [q['stage'],f"{q['seconds']:.3f}",f"{q['peak_device_used_bytes']/2**30:.3f}"] for q in read(ROOT.parent/'smoke-20261206-v2r1'/'gpu_telemetry.json') if q['stage'] in ['retrieval','reranking','draft']]),'',
table(['R2 stage warmup','Seconds'],[[e['stage'],f"{e['model_warmup']['warm_load_seconds']:.3f}"] for e in analysis['model_warmups']]),'']
stages=[]
for event in analysis['gpu_stages']:
    stages.append([event.get('stage','N/A'),f"{event['seconds']:.3f}" if 'seconds' in event else 'N/A',round(event.get('peak_device_used_bytes',0)/2**30,3),event.get('peak_gpu_utilization_percent','N/A')])
lines += [table(['Stage','Wall seconds (if recorded)','Sampled VRAM peak GiB','Peak utilization %'],stages),'',
'## Failures, retries and engineering attempts','',
table(['Run','FiQA completed / partial / failed','RAGTruth completed / partial / failed'],[
    [p.name,*[' / '.join(str(q[k]) for k in ['successful_records','partial_records','failed_records']) for q in read(p/'summary.json')['datasets'].values()]] for p in sorted(ROOT.parent.iterdir()) if (p/'summary.json').exists()]),'',
'The first attempt had output/context-budget/extraction schema and answer-rubric failures. R1 preserved all drafts but failed some citation mappings, byte-based budget checks and one source-alignment check. R2 uses the same draft/evidence identities, model propositions over deterministic source anchors, programmatic literal citations, and actual pinned-GGUF token budgets. These engineering revisions are not separate sample draws or a research model leaderboard. Every earlier failure remains saved; the r1 alignment conflict was not suppressed. The revised extracted population had no source-alignment contradiction in r2.','']
for row in rows:
    for claim in row['claims']:
        for role in ['critic','independent']:
            if (claim.get(role) or {}).get('verdict')=='INVALID':
                lines += [f"- `{row['id']}`, `{claim['claim_id']}`, {role}: {claim[role]['rationale']}"]
lines += ['',f"Latest claim labels by dataset: `{json.dumps({d:q['independent_labels'] for d,q in analysis['datasets'].items()})}`. Primary/independent disagreements and response/character errors remain inspectable. No missing/invalid label was filled with zero or relabeled unsupported.",'',
'The NLI tokenizer emits a warning when obtaining the full token list before windowing; actual model inputs use validated <=512-token windows, including joint boundaries. Earlier exports emitted a Matplotlib cache-permission warning; PNG/SVG exports succeeded using a temporary cache. Set MPLCONFIGDIR to `.cache/matplotlib` before exports/dashboard to keep this infrastructure cache local. No model inference ran on CPU.','',
'## Acceptance evidence','',
table(['Check','Observed result'],[[k,'PASS' if v else 'FAIL'] for k,v in acceptance['checks'].items()]+[
    ['Resume same run','PASS; no additional LLM calls, stages/results/GPU evidence unchanged' if resume['passed'] else 'FAIL'],
    ['Dashboard saved data',f"{sum(c['passed'] for c in dashboard['checks'])}/{len(dashboard['checks'])} render checks: eleven views × All/FiQA/RAGTruth; network access denied"],
    ['Default offline tests','33 passed, 2 explicitly skipped CUDA checks, 1 dependency deprecation warning'],
    ['Explicit CUDA retrieval tests','2 passed'],
    ['Dependency compatibility','pip check passed'],
    ['Python syntax','84 sources parsed before additional report scripts; final count recorded in validation.json']]),'',
'Fixtures cover device/offload rejection, immutable drafts and stable IDs, source offsets/semantic extraction contract, uncertainty/invalid/contradiction, retained/removed ledgers, explicit abstention, evaluator isolation, null denominators, annotation alignment, queue expiry/idempotency, checkpoint/crash recovery and saved-data loading. They establish engineering behavior, not broad model accuracy. Live secondary evaluation, full E0–E6 sweeps, remote distributed deployment, clean second-host installation and real human annotation remain unexecuted.','',
'## Decision and stop condition','',
'Do not proceed directly to the full pilot. The 10.26% FiQA and 29.03% RAGTruth supported retention, low character-level detection and two invalid reference labels require human inspection of source/extraction/NLI disagreements and approved calibration. The current checkpoint passes its structural engineering checks but does not satisfy a useful preservation objective. No pilot/final efficacy or statistical significance conclusion is made, even where exploratory intervals exclude zero.','',
'A proposed future pilot starts from the pinned current model/retrieval configuration, exactly 25+25 preselected source-disjoint records, batch 1 for the 8B critic, sequential roles and saved checkpoints. First review this smoke and agree an extraction/span policy, preservation endpoint, evaluator acceptance criteria and calibration plan. Keep E1/E5 paired; run E0–E4 and E6 as explicitly separate approved conditions. Qualify any changed role/prompt/context before use. Human labels, secondary-model evaluation and final noninferiority margins remain pending. Approval is required to enable pilot; final 150+150 and lab deployment require separate approval.','',
'Dashboard command (manual, loopback):','',
'```powershell',"$env:MPLCONFIGDIR = Join-Path (Get-Location) '.cache/matplotlib'",'.\\.venv\\Scripts\\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501','```','',
'Saved exports: `fiqa/queries.json`, `fiqa/queries.jsonl`, `fiqa/claims.csv`, `fiqa/metrics.csv`, `fiqa/metrics.tex`, `fiqa/residual-rates.png`, `fiqa/residual-rates.svg`, with matching `ragtruth/` files under the authoritative run. Historical metrics/raw artifacts were preserved.']
Path('docs/SMOKE_TEST_REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

qualifications=[]
for role in ['generator','extractor','critic','evaluator','encoders']:
    path=sorted(Path('results/qualification').glob(role+'-*.json'))[-1]
    q=read(path)
    responses=q.get('responses',[])
    qualifications.append([role,q['passed'],q.get('context','encoder windows'),q.get('max_tokens','N/A'),
        f"{mean(r['latency_seconds'] for r in responses):.3f}" if responses else 'See artifact',
        f"{max((r['gpu_telemetry']['peak_device_used_bytes'] for r in responses),default=0)/2**30:.3f}" if responses else 'See artifact',
        f"{mean(r['tokens_per_second'] for r in responses):.2f}" if responses else 'N/A',path.as_posix()])

report=['# Phase 1 implementation report','',
'Date: 2026-12-06. Work is on branch `research/criticrag-v2` from historical HEAD `d91d4dd`. No history rewrite or commit was performed. Phase 1 implementation and one-GPU smoke engineering validation were carried out; scientific validation and several future execution capabilities remain partial. All requested benchmark execution stopped after the same 5 FiQA + 5 RAGTruth smoke IDs.','',
'The latest smoke has 8 completed records, 2 partial records with invalid independent labels, and 0 record failures. All 10 E1/E5 pairs share immutable drafts/evidence and original claim populations. All saved engineering invariants, real resume and dashboard checks passed. Retention is only 4/39 supported FiQA claims and 9/31 RAGTruth claims, so research effectiveness is not demonstrated and immediate pilot scaling is not recommended.','',
'## Implemented changes','',
'- Repaired the project `.venv`, installed/locked CUDA torch and verified execution on the existing GPU. Exact packages, model artifacts/licenses/templates/digests and dataset revisions are recorded. Created the authorized research branch after resolving Git write permission; historical results remain intact.',
'- Added strict GPU policy, hardware discovery, runtime tensor/model placement, Ollama full-residency checks, sampled NVML telemetry, sequential loading/warmup/unload/release verification, bounded retries and adaptive encoder batching. No CPU inference/offload fallback, driver changes, firewall changes, network scan or remote service deployment.',
'- Upgraded existing BM25/dense/RRF/reranker implementations with CUDA numerical work, deterministic ties, persistent pinned embedding caches, full-corpus FiQA retrieval and complete score/rank/evidence traces.',
'- Added immutable schemas/draft and evidence hashes, semantic atomic extraction with exact original anchors/offsets, permanent content-based IDs, five-state evidence-bound judgments, windowed NLI/source alignment, selective correction/withholding and explicit abstention.',
'- Added blinded independent evaluation after saved decisions, cited-only NLI accounting, fixed-original-denominator metrics, supported preservation/removal, retrieval metrics, RAGTruth original human-span detection, answer rubrics, clustered exploratory summaries and complete failure coverage.',
'- Added strict FiQA/RAGTruth adapters, official data integrity manifests, disjoint seeded phase/source-group sampling and reproducible final human subset of 50 records per dataset.',
'- Added immutable SQLite checkpoints/raw response recovery, provenance/source/environment snapshots, compatible draft reuse, tested resume, overwrite rejection and separate exports including JSONL/CSV/LaTeX/PNG/SVG.',
'- Replaced placeholder entry points with real paired/ablation/model qualification execution and separate E6 additional retrieval. Added approval gates and final protocol-freeze checks.',
'- Added authenticated persistent local worker/controller queue interfaces, lease recovery/model matching/idempotency, PowerShell launch/health/stop scripts, human annotation templates/import/agreement/adjudication support and eleven saved-result Streamlit views. Partial capabilities are listed below.','',
'## File inventory and issue status','',
'The complete nonignored changed/created file list is [PHASE1_FILE_INVENTORY.txt](PHASE1_FILE_INVENTORY.txt), generated with Git including untracked files. Project-local virtual-environment/cache/model/dataset files are intentionally ignored; exact package/artifact/data identities are captured in locks and manifests. No claim is made that every generated venv file is source code.','',
'All nineteen issue IDs, original problems, affected files, proposed/actual fixes, tests, validation and remaining limitations appear in [ISSUE_RESOLUTION_MATRIX.md](ISSUE_RESOLUTION_MATRIX.md). Pairing/persistence/device/retrieval invariants are engineering-validated. Semantic extraction/citation/reference validity, full ablation execution, human outcomes, remote research scheduling and old optional PDF tooling remain partial.','',
'## Actual qualifications and hardware evidence','',
table(['Role','Passed','Context','Output cap','Mean fixture call s','Largest sampled call GiB','Mean decoded tokens/s','Saved report'],qualifications),'',
'These are deterministic tiny fixtures, not broad task accuracy. Generator tested grounded citation output; extractor decomposed three facts with valid offsets/numbers; critic/evaluator each passed support/missing-information/explicit-conflict fixtures. Latest encoder qualification passed embedding/reranking/NLI GPU checks. Earlier failures are preserved: compact Llama 3.2 could not reliably classify the fixture, so the already-installed Llama 3 8B Q4_0 was progressively qualified. Mistral/other large alternatives and secondary evaluation are not enabled or claimed qualified. Full sampled load/unload/memory traces and raw schema outputs are in each report.','',
'GPU: NVIDIA RTX 3050 6GB Laptop, UUID `GPU-2f52a94c-6c60-edb1-5816-452b89d3d5a0`, compute 8.6, driver 610.60, project torch 2.7.1+cu128/Python 3.11.9. The local synchronized CUDA tensor calculation returned 14.0. `results/infrastructure/hardware-phase1.json` records the host. R2 has 203/203 before/after fully resident observed LLM calls; maximum sampled call memory is about 5.683 GiB. Per-dataset latency, tokens/s, stage telemetry, reused generation provenance and measurement limitations are detailed in the smoke report. No claim is made about the unverified lab GPUs.','',
'## Tests and experiment outcomes','',
'- Offline suite: `python -m pytest -q` → 33 passed, 2 intentionally skipped GPU tests, one Starlette/AnyIO deprecation warning. Explicit `CRITICRAG_TEST_GPU=1 python -m pytest tests/test_gpu_retrieval.py -q` → 2 passed. No test failures.',
'- Real smoke engineering validation: 15 saved invariant checks passed; real resume performed no new inference and left immutable state/results/GPU evidence unchanged.',
'- Dashboard: all eleven views rendered on All/FiQA/RAGTruth selections (33 checks) with network access denied; no rendering failures. Server was not automatically launched.',
'- Dependency compatibility passed; Python syntax parsed; historical result diff and whitespace validation were checked. Exact final evidence is in `results/infrastructure/validation.json`.',
'- Unexecuted: actual new human judgments, secondary model, full live ablations/E6, remote worker deployment and a clean second-host environment installation. None is counted as passed.','',
'Dataset-separated results, baseline comparisons, supported retention, hallucination detection, citation support, answer completeness, failed/partial records and exact denominators are in [SMOKE_TEST_REPORT.md](SMOKE_TEST_REPORT.md). General factual answer correctness is N/A without references. No statistical significance or novelty claim is made. Earlier attempts and all qualification failures remain visible.','',
'## Remaining blockers and pilot recommendation','',
'1. Supported information retention is unacceptable for a preservation claim. Human review must distinguish extraction fidelity, NLI disagreement and critic/reference errors. No outcome-driven threshold tuning or record substitution was used.',
'2. One independent label per dataset is INVALID. Gemma passed basic fixtures but is not a validated domain reference; its full-claim and citation/evidence decisions require human calibration. Secondary evaluator not qualified.',
'3. Sentence-anchor hallucination projection has low exact/character overlap. Summary/Data2txt rubric uses short task labels; full prompt retention does not establish rubric task fidelity. Human extraction/completeness/reference validation and final statistical margins remain pending.',
'4. Worker infrastructure currently handles probes/qualification and persistent task orchestration, not full distributed research-record execution. Multi-GPU/backend isolation, remote failover and throughput are unvalidated. E6 is implemented/offline-tested but not live-run and needs stronger provenance qualification before research use.',
'5. Optional historical PDF font/dependency portability and some duplicate legacy comments/ignore entries remain cleanup. Existing guide/metrics are preserved historical artifacts, not the current protocol. Prior research paper unavailable; paper-dependent review and a sourced literature/novelty assessment remain pending.',
'6. Matplotlib may choose its default user cache through pandas LaTeX export before plot setup; exports succeed via temporary cache. Set project MPLCONFIGDIR before export/dashboard. This is infrastructure only. Final clean-host lock installation remains unexecuted.',
'Recommend reviewing/calibrating on these saved smoke outputs before approving the 25+25 pilot. The proposed baseline configuration is pinned Qwen 3B / Phi 3.5 / Llama 3 8B / Gemma 2, BGE-base and reranker, DeBERTa NLI, candidate 50/context 5/evaluation 10/RRF 60, sequential roles and current context/output caps. Threshold 0.8 is an engineering starting point, not a validated pilot policy. Agree preservation, extraction/span and evaluator criteria before any pilot; freeze after the approved pilot before final.','',
'## Research documentation and commands','',
'Updated baseline audit/plan/log/hardware/GPU documents and added architecture, methodology, dataset/experiment/metric/statistical/human/distributed/model selection/error/reproducibility reports, provisional paper outline and changelog. Exact Windows setup/qualification/dataset/test/run/resume commands are in [REPRODUCIBILITY.md](REPRODUCIBILITY.md). A prior paper was not supplied and no citations/findings were fabricated.','',
'```powershell',"$env:MPLCONFIGDIR = Join-Path (Get-Location) '.cache/matplotlib'",'.\\.venv\\Scripts\\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501','```','',
'Open http://127.0.0.1:8501 and select `smoke-20261206-v2r2`. Exact saved result root: `results/smoke/paired/smoke-20261206-v2r2/`; earlier `smoke-20261206-v2` and `smoke-20261206-v2r1` remain alongside it. Dataset-separated query/claim/metric/figure exports are inside `fiqa/` and `ragtruth/`. No pilot, final experiment or additional-GPU deployment was started.']
Path('docs/PHASE1_IMPLEMENTATION_REPORT.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
inventory=Path('docs/PHASE1_FILE_INVENTORY.txt')
inventory.touch(exist_ok=True)
changed=subprocess.check_output(['git','diff','--name-only'],text=True,stderr=subprocess.DEVNULL).splitlines()
created=subprocess.check_output(['git','ls-files','--others','--exclude-standard'],text=True,stderr=subprocess.DEVNULL).splitlines()
inventory.write_text('Phase 1 nonignored file inventory\nModified tracked files: '+str(len(changed))+'\n'+ '\n'.join('MODIFIED '+p for p in sorted(changed))+'\nCreated files: '+str(len(created))+'\n'+'\n'.join('CREATED '+p for p in sorted(created))+'\n',encoding='utf-8')
print('Reports built from saved data:',len(rows),'records;',len(changed),'modified and',len(created),'created nonignored files')
