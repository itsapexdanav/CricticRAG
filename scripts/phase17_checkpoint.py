"""Preserve the complete Phase 1.6 evidence before Phase 1.7 changes."""
from pathlib import Path
import hashlib,json,subprocess,sys,importlib.metadata
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.storage import atomic_json
base=Path('results/development/phase17');dest=base/'start'
if (dest/'starting-state.json').exists():
    print('Checkpoint already recorded; not overwritten');raise SystemExit(0)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
prior=read('results/development/phase16/start/starting-state.json')['phase15_evidence_sha256']
assert len(prior)==187 and all(sha(p)==h for p,h in prior.items())
inventory=read('results/development/phase16/validation/source-sha256.json')
assert all(sha(p)==h for p,h in inventory.items())
artifacts={p.as_posix():sha(p) for p in Path('results/development/phase16').rglob('*') if p.is_file()}
docs=['PHASE1_6_VALIDATION_REPORT','METHODOLOGY_V3','VERIFIER_CAPABILITY_BENCHMARK','HALLUCINATION_LOCALIZATION_ANALYSIS','RAGTRUTH_EXPERIMENTAL_PROTOCOL','EXPERIMENT_LEDGER','METRIC_DEFINITIONS_AND_VALIDATION','HUMAN_ANNOTATION_PROTOCOL','RESEARCH_LOG']
atomic_json(dest/'starting-state.json',{'git_head_before_checkpoint':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
 'git_status':subprocess.check_output(['git','status','--porcelain'],text=True),'prior187_sha256':prior,'phase16_artifact_sha256':artifacts,
 'phase16_source_sha256':inventory,'reviewed_documents':{d:sha(Path('docs',d+'.md')) for d in docs},
 'model_artifacts':{p.name:read(p) for p in Path('configs/model_candidates').glob('phase16-*.json')},
 'dataset_manifest':read('results/development/phase16/dataset-v1/manifest.json'),
 'dependencies':{d.metadata['Name']:d.version for d in importlib.metadata.distributions()},
 'authorization':'Phase1.7 existing development20 only; no pilot/final/laboratory inference'})
paths=sorted(set(inventory)|{'results/development/phase17/start/starting-state.json','scripts/phase17_checkpoint.py'})
(dest/'checkpoint-paths.txt').write_text('\n'.join(paths)+'\n',encoding='utf-8')
atomic_json(base/'progress.json',{'stage':'checkpoint','completed':['187 historical artifacts and complete Phase1.6 source/evidence verified'],
 'pending':['Git checkpoint','independent metric reconstruction','failure attribution','summarization trace','human workflow','evaluator/model qualification','registered interventions','comparisons','dashboard','validation/report'],
 'resume_command':'.venv\\Scripts\\python.exe scripts/phase17_audit.py','pilot_started':False,'final_started':False})
print('Verified187 historical artifacts,',len(artifacts),'Phase1.6 artifacts and',len(inventory),'source files')
