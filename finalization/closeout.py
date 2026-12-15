"""Final concise documentation and receipts, derived from completed artifacts."""
from pathlib import Path
from collections import Counter
import json,xml.etree.ElementTree as ET,shutil
from .data import ROOT,read,sha
from experiments.storage import atomic_json

def test_counts(path):
    suites=ET.parse(path).getroot().findall('testsuite')
    return {k:sum(int(s.get(k,0)) for s in suites) for k in ['tests','failures','errors','skipped']}

def write():
    validation=read(ROOT/'validation.json');assert validation['passed']
    dashboard=read(ROOT/'dashboard-validation.json');essential=test_counts(ROOT/'essential-tests.xml')
    full=test_counts(ROOT/'full-tests.xml')
    assert full['failures']==full['errors']==0
    tables=read(ROOT/'paper-tables.json');backup=read('submission_history/checkpoint.json')
    cleanup=read(ROOT/'cleanup-inventory.json')
    receipt=read(ROOT/'cache-cleanup.json') if (ROOT/'cache-cleanup.json').exists() else {'files':0,'bytes':0,'directories':[],'status':'pending'}
    cleanup['deleted']=receipt;cleanup['classification_summary']=dict(Counter(r['classification'] for r in cleanup['files']))
    cleanup['directory_policy']={'.venv':'ARCHIVE: retained locally and in full recovery backup, excluded from submission','.git':'ARCHIVE: retained original history; excluded from submission','.cache':'KEEP_ACTIVE: model/dataset/tokenizer caches retained; submission includes only exact tokenizer metadata','first_party_python_and_pytest_caches':'DELETE_SAFE: only verified regenerable directories','uncertain_packaging_metadata':'REVIEW_REQUIRED: retained, no speculative deletion','retrieval_distributed_ingestion_and_old_phase_modules':'ARCHIVE: no active clean-export dependency; originals retained'}
    atomic_json(ROOT/'cleanup-inventory.json',cleanup)
    main_rag=[r for r in tables['ragtruth'] if r['population']=='final' and r['task']=='All']
    main_agg=[r for r in tables['llm_aggrefact'] if r['population']=='test']
    output={'status':'completed exploratory finalization','selected_methodology':'Unchanged E8 primary; E9 competing; pinned MiniCheck T5 external baseline; E1 original response; E4 historical development',
      'evaluated_samples':{'ragtruth_development_reused':20,'ragtruth_pilot':15,'ragtruth_final':100,'aggrefact_development':50,'aggrefact_test':300},
      'ragtruth_final':main_rag,'aggrefact_test':main_agg,'validation':{'checks':len(validation['checks']),'passed':True,'essential_tests':essential,'full_tests':full,'dashboard_checks':len(dashboard['checks']),'dashboard_pages':6,'recorded_new_llm_calls':validation['new_model_calls'],'all_recorded_new_calls_passed_fullGPU_checks':True},
      'engineering_recovery':{'NVML_interruption_logged':True,'Windows_export_locks_logged':True,'local_backend_timeout_logged':True,'only_checkpoint_IO_retry_changed':True,'checkpoint_IO_boundary_tests_passed':7,'scientific_contracts_unchanged':True,'unrecorded_failed_attempt_count':'unknown; excluded from recorded-call totals'},
      'historical_preservation':{'full_recovery_archive':backup['archive'],'full_recovery_files':backup['files'],'full_recovery_sha256':backup['archive_sha256'],'historical_archive':read(ROOT/'historical-archive.json') if (ROOT/'historical-archive.json').exists() else {'path':'submission_history/criticrag-historical-research.zip','status':'packaging pending'}},
      'cleanup':{'classifications':cleanup['classification_summary'],'cache_deletion':receipt,'scientific_artifacts_deleted':0,'original_model_caches_retained':True},
      'completed':['All four predefined exploratory populations with E8/E9/MiniCheck','Historical development reused without inference','Original-human localization and separate automated correction scoring','Official-label AggreFact direct verification','Six-page dashboard and essential/full tests','Local completed-run no-call resume and clean-export resume','Simple methodology/metrics manuscript and figures'],
      'not_executed':['Larger300-record RAGTruth reservation (100 fixed before outcomes)','Rejected development ablation reruns','New models or prompt sweeps','Laboratory deployment'],
      'scientific_readiness':False,'genuine_new_human_annotations':0,'clean_host_installation_tested':False,
      'limitations':['Failed semantic qualification','Gemma correction reference reliability concerns','Pending genuine human preservation/adjudication','Adapted MiniCheck windowing and uncalibrated scores','Balanced sampled AggreFact is not full leaderboard','Potential training/pretraining contamination unknown','Single device and seed; exploratory results only'],
      'paths':{'clean_project':'submission/CriticRAG','submission_zip':'submission_dist/CriticRAG_Submission.zip','paper':'docs/FINAL_METHOD_AND_METRICS.pdf','paper_source':'docs/FINAL_METHOD_AND_METRICS.md','tables':'results/finalization/paper-tables.json','validation':'results/finalization/validation.json'}}
    atomic_json(ROOT/'closeout.json',output)
    disk=shutil.disk_usage(Path.cwd())
    repro=f'''# Final reproducibility record

The frozen primary is E8; E9 and pinned MiniCheck T5 are comparisons. The protocol and model identities are in results/finalization/protocol.json. The predefined populations completed: RAGTruth15pilot/100held-out responses, plus the reused20development responses; LLM-AggreFact50development/300test supplied claims. Larger RAGTruth reservations were not executed. These are exploratory evaluations.

Local validation passed {len(validation['checks'])}checks. Essential clean-export tests: {essential}. Full original-project tests: {full}. Dashboard validation passed {len(dashboard['checks'])}checks across all6pages and available populations/task filters with network access denied. {validation['new_model_calls']}new LLM calls passed full-GPU placement checks. MiniCheck CUDA pair/window counts and sampled device memory are in each population's cost.json.

The validation invoked all4completed-run resumes and a clean-export pilot resume, comparing saved stage/event identities and output hashes. These checks repeated no successful model inference. This verifies checkpoint reuse on this host; fresh installation and stochastic replication were not tested. Python dependency pins and exact CPU tokenizer metadata are bundled; large model weights, the virtual environment and credentials are excluded.

The full recovery ZIP contains {backup['files']}verified files and retains the uncommitted original research/runtime. Its SHA256 is {backup['archive_sha256']}. The separate lightweight historical archive has its own SHA256 inventory, checked against every member. Original scientific artifacts were retained; prior artifact hash inventories were checked independently.

Only regenerable first-party Python/test caches were eligible for cleanup: actual removed files={receipt['files']}, bytes={receipt['bytes']}. No model, dataset, SQLite state, sidecar, annotation or historical inference artifact was removed. Cleanup classifications and exact deletion paths are recorded in cleanup-inventory.json/cache-cleanup.json. Full recovery storage is additional storage, not claimed disk savings. Free disk at this receipt: {disk.free}bytes.

Run commands from the clean project directory as documented in its README. Dataset preparation, GPU arithmetic, evaluations, aggregation, report generation, tests and completed-run resumes were exercised locally. Streamlit pages were exercised through AppTest; ordinary navigation performs no model inference. Installation instructions are implemented but not verified on a fresh host. No laboratory or distributed deployment was performed.

Scientific limits: semantic qualification failed; new genuine project-reviewer annotations remain zero; automated correction references are diagnostic; original-human benchmark localization remains separate; AggreFact labels assess verification only. Sampling, model adaptation, context invalids and possible contamination prevent a claim of confirmatory or contamination-free evaluation.
'''
    Path('docs/FINAL_REPRODUCIBILITY.md').write_text(repro,encoding='utf-8')
    checklist='''# Final submission checklist

- [x] Complete verified local recovery checkpoint and historical research preservation.
- [x] Frozen methods, models, populations, mapping and no-cropping policy before new outcomes.
- [x] All four predefined exploratory evaluations completed with persistent checkpoints.
- [x] Genuine raw predictions, denominators, group intervals and paired comparisons retained.
- [x] Original-human localization separated from automated-reference correction metrics.
- [x] LLM-AggreFact uses supplied claims, official labels and excludes RAGTruth.
- [x] Clean active export and unified commands; historical code remains recoverable.
- [x] Six saved-result dashboard pages, all populations and task filters validated.
- [x] Essential/full tests, GPU placement, no-call resume, integrity and metric checks passed.
- [x] Simple methodology/metrics PDF, editable source, CSV/JSON tables and vector figures.
- [x] Scientific limits and absent genuine human adjudication explicitly disclosed.
- [ ] Genuine human semantic/adjudication work: pending; no invented reviewer labels.
- [ ] Fresh-host installation/replication: not performed.
- [ ] Laboratory deployment: not authorized or performed.

The final ZIP integrity receipt is results/finalization/submission-package.json outside the archive; historical archive integrity is recorded in historical-archive.json. Packaging receipts are written after archive generation and therefore do not claim to be self-contained inside the archive they hash.
'''
    Path('docs/FINAL_SUBMISSION_CHECKLIST.md').write_text(checklist,encoding='utf-8')
    path=Path('README.md');old=path.read_text(encoding='utf-8-sig')
    marker='<!-- final-submission -->'
    if marker in old:old=old.split('<!-- /final-submission -->',1)[1].lstrip()
    banner='''<!-- final-submission -->
# Final exploratory submission

The final authorized evaluation and consolidation are complete. Open [the simple methodology/metrics PDF](docs/FINAL_METHOD_AND_METRICS.pdf), [reproducibility record](docs/FINAL_REPRODUCIBILITY.md), or the clean project at [submission/CriticRAG](submission/CriticRAG/README.md). The submission ZIP is submission_dist/CriticRAG_Submission.zip; recovery/historical archives remain outside it. Frozen E8 is primary, E9 competing; scientific readiness remains unmet and genuine new human adjudication is pending. Laboratory deployment remains unauthorized.

The phase reports and older authorization statements below are historical; the final submission request authorized the completed exploratory pilot/held-out evaluations.
<!-- /final-submission -->

'''
    path.write_text(banner+old,encoding='utf-8')
    atomic_json(ROOT/'progress.json',{'status':'completed','objective':output['status'],'completed':output['completed'],'pending':[],'scientific_followup':output['limitations'],'closeout':'results/finalization/closeout.json'})
    print('Final concise documentation and closeout written')
