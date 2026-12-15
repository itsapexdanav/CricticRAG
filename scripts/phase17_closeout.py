"""Finalize evidence-linked reports and snapshots; performs no model inference."""
from pathlib import Path
import sys,zipfile,ast,subprocess,xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import *
from experiments.storage import atomic_json
v=read(BASE/'validation/validation.json');assert v['passed'] and len(v['checks'])==30
dashboard=read(BASE/'dashboard-validation-v3.json');historical=read(BASE/'dashboard-historical-validation.json')
assert dashboard['passed'] and len(dashboard['checks'])==84 and historical['passed'] and len(historical['checks'])==47
suites=ET.parse(BASE/'final-tests-v2.xml').getroot().findall('testsuite');totals={k:sum(int(s.get(k,0)) for s in suites) for k in ['tests','failures','errors','skipped']}
assert totals=={'tests':82,'failures':0,'errors':0,'skipped':0}
start=read(BASE/'start/starting-state.json')
assert all(sha(p)==h for name in ['prior187_sha256','phase16_artifact_sha256'] for p,h in start[name].items())
for root in BASE.glob('inference-*-v1'):
    manifest=read(root/'manifest.json')
    code=manifest.get('code')
    if isinstance(code,dict):assert all(sha(p)==h for p,h in code.items())
    if root.name=='inference-E16-v1':assert sha('scripts/phase17_t5.py')==manifest['code_hash']
    if root.name=='inference-order-v1':assert sha('scripts/phase17_order_probe.py')==manifest['code']
section='''## Phase 1.7 final engineering closeout

All 82 tests passed with GPU tests enabled and zero skips/failures/errors. This includes 27 Phase 1.7 regressions; one upstream Starlette/AnyIO deprecation warning remains. The last regression exercises the annotation-import workflow on an authored toy source inside the test temporary directory. It creates no annotations or imported-human status in the research population. Actual genuine human annotations remain zero.

All 84 current saved-dashboard checks passed across 16 pages, 13 reliability sections and all three task categories. The 47 historical dashboard checks passed. The first dashboard run's four legacy metadata errors are preserved in dashboard-validation.json; corrected runs are dashboard-validation-v2/v3.json. The actual-import progress display was added and rerendered, so future genuine submissions can expose agreement and reference transitions without altering blank templates.

All 30 reproducibility/integrity checks passed. Actual completed resumes of seven new replay/inference runs added no calls and changed no stage checksums, event payloads, results or telemetry. The completed Phase 1.6 resume also added no inference. All 187 earlier artifacts and 138 Phase 1.6 files match their initial hashes. A full byte archive of the latter is retained in start/phase16-artifacts.zip.

The first integrity attempt stopped because SQLite removed its empty WAL and shared-memory cache on closing the Phase 1.6 resume. The database and scientific outputs were unchanged. The two transient files were restored from extant byte-identical sidecars and then protected in the full archive; the repeated check restores only missing transient sidecars from exact archived bytes. Recovery hashes and both failed/successful logs remain available. No changed database or scientific result was silently replaced.

All 200 new LLM calls passed before/after full-GPU placement and token-budget checks. All 234 MiniCheck-T5 pairs used CUDA parameters/buffers and CUDA tensor scoring. Maximum sampled device use was 4.173 GiB on the verified 6 GiB RTX 3050 Laptop GPU. Dependency versions match the checkpoint and pip check passed. Local hardware was rediscovered at closeout and matched the previous GPU UUID. Source archives and SHA inventories capture the final dirty working tree; Git checkpoint alone is insufficient to reproduce it. Clean-host installation and stochastic replication were not executed.

The final deliverable is a negative bounded development study, with E8 retained provisionally and E9 retained as a competing control. Model qualification, independent fixture review, genuine claim/fidelity/answer adjudication, summary annotation interpretation and reliable joint preservation/mitigation remain scientific blockers. No pilot, final or laboratory experiment has started. No further inference is scheduled.

Evidence: phase17/final-tests-v2.xml; dashboard-validation-v3.json; dashboard-historical-validation.json; validation/validation.json; validation/source-sha256.json; execution-progress.json. Read PHASE1_7_VALIDATION_REPORT.md first, then the dedicated failure, summarization, evaluator, feasibility and selective-correction reports.
'''
for name in ['PHASE1_7_VALIDATION_REPORT','EXPERIMENT_LEDGER','RESEARCH_LOG']:
    p=Path('docs',name+'.md');text=p.read_text(encoding='utf-8').split('## Phase 1.7 final engineering closeout')[0].rstrip()
    p.write_text(text+'\n\n'+section,encoding='utf-8')
p=Path('docs/SELECTIVE_CORRECTION_METHODOLOGY.md');text=p.read_text(encoding='utf-8')
marker='## Observed deterministic-check coverage'
text=text.split(marker)[0].rstrip()+'\n\n'+marker+'\n\nThe narrow boolean grammar matches 5 of 86 data-to-text propositions: four supported and one contradicted by explicit entity-bound source booleans. It does not match a null-valued proposition in this natural population; null handling is checked with authored unit tests. The reservation case exposes a Gemma polarity inconsistency, but this limited coverage does not establish a complete task-aware verifier or a new human reference.\n'
p.write_text(text,encoding='utf-8')
next_step='Review final Phase1.7 report; obtain independent fixture review and genuine claim/fidelity/answer adjudication. Resolve capability and joint-benefit blockers before any separately authorized pilot. No automatic inference scheduled.'
progress=read(BASE/'progress.json');progress.update(stage='Phase1.7 engineering and bounded development complete',
 completed=['Phase1.6 Git checkpoint e721cf1c7367de2e338e3fbd4bfa87e3187097f9','187+138 historical artifact hashes preserved','Independent numerical reconstruction','186-proposition ledger/11human-span traces/27specific provisional diagnoses','Summary source/annotation investigation','186claim and101answer human forms;48semantic/30answer fixture-review forms','Frozen fresh qualification and evaluator audits','E12/E12-source/E13/E14/E16 controlled diagnostics; E15deferred','Alltask/subset/clean/fallback comparisons and reference sensitivity','82GPU-enabled tests,84current+47historical dashboard checks','30reproducibility checks with actual no-call resumes','Consolidated report, source and artifact snapshots'],
 pending=['Genuine independent human annotations/adjudication','Independent fixture review','Critical semantic qualification','Reliable extraction/alignment and demonstrated joint benefit'],
 next_step=next_step,resume_command='No automatic inference required. Review docs/PHASE1_7_VALIDATION_REPORT.md; annotation commands are documented there.',
 scientific_readiness=False,pilot_started=False,final_started=False,laboratory_started=False)
atomic_json(BASE/'progress.json',progress)
execution=read(BASE/'execution-progress.json');execution['next_step']=next_step;execution['order_probe']='completed via separately registered six-call amendment; inference-order-v1';atomic_json(BASE/'execution-progress.json',execution)
for check in v['checks']:
    if check['name'] in {'81_tests_GPU_enabled_passed','full_tests_GPU_enabled_passed'}:check.update(name='full_tests_GPU_enabled_passed',passed=True,details={**totals,'artifact':'final-tests-v2.xml'})
    if check['name']=='all84_dashboard_checks_pass':check['details']={'artifact':'dashboard-validation-v3.json','checks':84}
files=sorted({p for folder in ['phase17','phase16','critic','generation','gpu','retrieval','pipeline','evaluation','experiments','scripts','tests','dashboard','configs','docs','metrics','ingestion','distributed'] for p in Path(folder).rglob('*') if p.is_file() and p.suffix in {'.py','.json','.yaml','.md','.ps1'} and '__pycache__' not in p.parts})
files+=[Path(p) for p in ['README.md','pyproject.toml','requirements-v2.txt','requirements-v2.lock.txt']]
for p in files:
    if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'),filename=str(p))
dest=BASE/'validation';archive=dest/'source-phase17.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for p in files:z.write(p,p.as_posix())
inventory={p.as_posix():sha(p) for p in files};atomic_json(dest/'source-sha256.json',inventory)
with zipfile.ZipFile(archive) as z:
    import hashlib
    assert all(hashlib.sha256(z.read(p)).hexdigest()==h for p,h in inventory.items())
v.update(source_archive_sha256=sha(archive),final_closeout_included=True,source_files=len(inventory),
 final_test_artifact='final-tests-v2.xml',final_dashboard_artifact='dashboard-validation-v3.json',git_status=subprocess.check_output(['git','status','--porcelain'],text=True),
 old_source_changes=[p for p,h in start['phase16_source_sha256'].items() if sha(p)!=h])
atomic_json(dest/'validation.json',v)
# Final artifact hashes omit only this self-referential inventory.
atomic_json(dest/'artifacts-sha256.json',{p.as_posix():sha(p) for p in BASE.rglob('*') if p.is_file() and p.name!='artifacts-sha256.json'})
print('Closed Phase1.7:82tests,84+47dashboard checks,30reproducibility checks;',len(inventory),'source files; no inference executed')
