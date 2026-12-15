"""Dependency-preserving clean export; historical working repository stays intact."""
from pathlib import Path
import ast,json,shutil,hashlib,os,zipfile,importlib.metadata,subprocess
from .data import ROOT,read,sha
from experiments.storage import atomic_json
DEST=Path('submission/CriticRAG')
CORE=['__init__.py','cli.py','data.py','runtime.py','runner.py','aggregate.py','publication.py']
SEEDS=['critic.audited_verification','critic.correction','critic.verification','phase16.verification','phase16.evaluation',
 'generation.audited_extraction','generation.claim_extractor','generation.generator','generation.token_budget','gpu.discovery','gpu.lifecycle','gpu.policy','gpu.telemetry',
 'pipeline.schemas','pipeline.spans','experiments.storage','evaluation.paired_metrics','evaluation.development_metrics','metrics.phase15']
def dependency_files():
    visited=set();pending=list(SEEDS)
    while pending:
        module=pending.pop()
        if module in visited:continue
        path=Path(*module.split('.')).with_suffix('.py')
        if not path.exists():continue
        visited.add(module)
        for node in ast.walk(ast.parse(path.read_text(encoding='utf-8-sig'))):
            if isinstance(node,ast.ImportFrom) and node.module and not node.level:pending.append(node.module)
            elif isinstance(node,ast.Import):pending.extend(n.name for n in node.names)
    files={Path(*m.split('.')).with_suffix('.py') for m in visited}
    for p in list(files):
        for parent in p.parents:
            if parent==Path('.'):continue
            if (parent/'__init__.py').exists():files.add(parent/'__init__.py')
    return sorted(files)
def copy(source,target):
    target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
def build_export():
    checkpoint=read('submission_history/checkpoint.json');assert checkpoint['files']>46000
    DEST.mkdir(parents=True,exist_ok=True)
    for name in CORE:copy(Path('finalization')/name,DEST/'src/criticrag'/name)
    active=dependency_files()
    for p in active:
        # Execution/checkpoint helpers and metric modules retain import names.
        target=DEST/p if p.parts[0] in {'experiments','evaluation'} else DEST/'src'/p
        copy(p,target)
    copy(Path('finalization/dashboard.py'),DEST/'dashboard/app.py')
    (DEST/'dashboard/__init__.py').write_text('',encoding='utf-8')
    (DEST/'main.py').write_text("from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parent/'src'))\nfrom criticrag.cli import main\nif __name__=='__main__':main()\n",encoding='utf-8')
    for name in ['test_submission.py','test_contracts.py','test_failure_boundaries.py']:
        text=Path('tests',name).read_text(encoding='utf-8').replace('from finalization.','from criticrag.')
        if name in {'test_contracts.py','test_failure_boundaries.py'}:
            nodes=ast.parse(text).body;remove=set()
            for node in nodes:
                if (isinstance(node,ast.ImportFrom) and node.module=='experiments.sampling') or (isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) and (node.name=='test_root_model_diagnostic_is_safe_to_import' or any(isinstance(n,ast.Name) and n.id=='grouped_sample' for n in ast.walk(node)))):
                    remove.update(range(node.lineno,node.end_lineno+1))
            text='\n'.join(line for i,line in enumerate(text.splitlines(),1) if i not in remove)+'\n'
        (DEST/'tests').mkdir(exist_ok=True);(DEST/'tests'/name).write_text(text,encoding='utf-8')
    (DEST/'tests/conftest.py').write_text("from pathlib import Path\nimport sys\nROOT=Path(__file__).resolve().parents[1]\nsys.path.insert(0,str(ROOT/'src'))\nsys.path.insert(0,str(ROOT))\n",encoding='utf-8')
    packages=['torch','transformers','tokenizers','huggingface-hub','pydantic','PyYAML','numpy','pandas','pyarrow','streamlit','plotly','pytest','nvidia-ml-py','psutil','sentencepiece','protobuf','gguf','matplotlib']
    requirements='--extra-index-url https://download.pytorch.org/whl/cu128\n'+'\n'.join(n+'=='+importlib.metadata.version(n) for n in packages)+'\n'
    (DEST/'requirements.txt').write_text(requirements,encoding='utf-8')
    (DEST/'pyproject.toml').write_text('''[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"
[project]
name = "criticrag-submission"
version = "1.0.0"
description = "Exploratory factual verification and hallucination mitigation evaluation"
requires-python = ">=3.11"
[tool.setuptools]
package-dir = {"" = "src"}
[tool.setuptools.packages.find]
where = ["src"]
[tool.pytest.ini_options]
testpaths = ["tests"]
markers = ["gpu: explicitly enabled CUDA tests", "integration: opt-in model inference"]
''',encoding='utf-8')
    (DEST/'.gitignore').write_text('.venv/\n.git/\n.cache/\n__pycache__/\n.pytest_cache/\n.env\n*.pyc\n',encoding='utf-8')
    (DEST/'data').mkdir(exist_ok=True);(DEST/'data/README.md').write_text('Benchmark selections, public inputs and evaluation-only references are under results/finalization/datasets. RAGTruth revision and official LLM-AggreFact access/license are pinned in manifests. No training is performed. Do not expose reference files to inference. Full historical raw datasets are in the separate research archive.\n',encoding='utf-8')
    # CPU tokenizer metadata is small and necessary for exact no-cropping budgets.
    tokenizer_manifest={}
    models=read(ROOT/'protocol.json')['models']
    for role in ['extractor','E8','reference']:
        digest=models[role]['digest'];p=Path('.cache/tokenizers')/(digest+'.json')
        if not p.exists():raise FileNotFoundError('Missing exact pinned tokenizer: '+role)
        copy(p,DEST/'.cache/tokenizers'/p.name);tokenizer_manifest[p.name]=sha(p)
    atomic_json(DEST/'configs/tokenizers-sha256.json',tokenizer_manifest)
    for p in Path('configs').rglob('*.json'):
        if p.name in {'extractor.json','phase16-qwen3.json','phase16-gemma3.json','phase17-minicheck-t5.json'}:copy(p,DEST/p)
    # Copy finalized dataset and run artifacts, including SQLite resumability.
    # No model cache, virtual environment, credentials or Git metadata enters export.
    for p in ROOT.rglob('*'):
        if not p.is_file() or p.suffix in {'.log','.txt'} or 'package' in p.name or p.name=='delivery.json':continue
        if p.parts[-1].endswith(('-shm','-wal')):continue
        relative=p.relative_to(ROOT)
        if relative.parts[0]=='paper-previews' or p.name=='paper-first-page.png':continue
        if relative.parts[0]=='runs' and len(relative.parts)>3:
            run=ROOT/Path(*relative.parts[:3])
            if not (run/'result-inference-only.json').exists():continue
        copy(p,DEST/p)
    from .aggregate import ragtruth_result
    old=read('results/development/phase17/comparison-v1/result.json');t5=read('results/development/phase17/inference-E16-v1/results.json');dev=[];gold={}
    for r in old:
        conditions={new:r['conditions'][previous] for new,previous in {'E1':'E1','E4':'E4','E8':'E8','E9':'E9','MiniCheck':'E16'}.items()}
        preds={n:r['policy_judgments'][n]['judgments'] for n in ['E4','E8','E9']};preds['reference']=r['development_reference'];preds['MiniCheck']=[t5[r['id']+':'+c['claim_id']] for c in r['claims']]
        dev.append({**r,'population':'development','conditions':conditions,'predictions':preds,'extraction':{'claims':r['claims'],'status':'fallback' if any(c.get('extraction_model')=='deterministic-source-only' for c in r['claims']) else 'completed','provenance':'Reused common186propositions; no inference'}})
        gold[r['id']]={'annotations':r['dataset_record']['annotations']}
    dev,analysis=ragtruth_result(dev,gold)
    atomic_json(DEST/'results/development/ragtruth/result.json',dev);atomic_json(DEST/'results/development/ragtruth/analysis.json',analysis)
    atomic_json(DEST/'results/development/ragtruth/provenance.json',{'source':'Phase1.7 saved outputs, no new inference','parent_sha256':sha('results/development/phase17/comparison-v1/result.json'),'MiniCheck_mapping':'E16=MiniCheck T5; legacy DeBERTa is archived','E4':'Historical original5prompt provenance differs; New15same ordinary contract'})
    for folder in ['human-v1','answer-human-v1','fixture-review-v1']:
        for p in (Path('results/development/phase17')/folder).glob('*.json'):copy(p,DEST/'data/human-review'/folder/p.name)
    for p in [Path('docs/FINAL_METHOD_AND_METRICS.md'),Path('docs/FINAL_METHOD_AND_METRICS.pdf'),Path('docs/FINAL_PAPER.tex'),Path('docs/FINAL_REPRODUCIBILITY.md'),Path('docs/FINAL_SUBMISSION_CHECKLIST.md')]:
        if p.exists():copy(p,DEST/'docs'/p.name)
    if Path('results/finalization/figures').exists():shutil.copytree('results/finalization/figures',DEST/'docs/figures',dirs_exist_ok=True)
    (DEST/'README.md').write_text(readme(),encoding='utf-8')
    inventory=[]
    for p in Path('.').rglob('*'):
        if not p.is_file() or any(x in p.parts for x in ['submission','submission_history','submission_dist','.venv','.cache','.git','__pycache__','.pytest_cache']):continue
        active_source=p in active or (p.parts[0]=='finalization' and p.name in CORE)
        classification='KEEP_ACTIVE' if active_source else 'CONSOLIDATE' if p.parts[0] in {'dashboard','docs','configs','tests'} else 'ARCHIVE'
        inventory.append({'path':p.as_posix(),'classification':classification,'bytes':p.stat().st_size,'historical_original_retained':True})
    atomic_json(ROOT/'cleanup-inventory.json',{'policy':'Clean export; original historical scientific paths retained. Regenerable caches may be removed only after verified backup.','files':inventory,
      'active_shared_python_files':len(active),'baseline_workspace_files':checkpoint['files'],'backup_bytes':Path(checkpoint['archive']).stat().st_size,
      'submission_files':sum(p.is_file() for p in DEST.rglob('*')),'submission_bytes':sum(p.stat().st_size for p in DEST.rglob('*') if p.is_file()),
      'deleted':read(ROOT/'cache-cleanup.json') if (ROOT/'cache-cleanup.json').exists() else []})
    print('Clean export built:',DEST,'sharedPythonfiles',len(active))
def readme():return '''# CriticRAG

Evidence-grounded atomic verification for exploratory hallucination detection and mitigation.

E8 (ordinary Qwen3) is the primary frozen method; E9 is the structured comparison. The pinned MiniCheck T5 specialist is the external grounding baseline. Results are exploratory: semantic qualification failed and genuine human adjudication remains pending.

## Setup

Use Python3.11, a working NVIDIA CUDA driver, Ollama, and the pinned available models. The original experiment used an RTX3050Laptop6GiB, CUDA12.8/PyTorch2.7.1. Install dependencies with:

```powershell
python -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
```

Installation on a fresh host has not been tested. Model weights are deliberately excluded. Reuse the exact artifacts recorded in results/finalization/protocol.json. For this local export, set `CRITICRAG_ARTIFACT_ROOT` to the original workspace when using its MiniCheck cache; exact tokenizer metadata is bundled. Hugging Face authentication and evaluation-only acceptance are required for official LLM-AggreFact downloads. Never store credentials in this project.

## Commands

Run from this directory with its Python environment:

```powershell
python main.py check-gpu
python main.py prepare-data --dataset ragtruth
python main.py prepare-data --dataset llm-aggrefact
python main.py evaluate --dataset ragtruth --population pilot --method all
python main.py evaluate --dataset ragtruth --population final --method all
python main.py evaluate --dataset llm-aggrefact --population development --method all
python main.py evaluate --dataset llm-aggrefact --population test --method all
python main.py aggregate --dataset all
python main.py report
python main.py dashboard
python main.py test
```

These entry points are implemented. Evaluation uses exact manifests and skips completed claims; it never silently changes populations or crops source evidence. Completed-run resume is validated separately from a clean-host installation. Original RAGTruth inputs/annotations and official LLM-AggreFact labels are already frozen in the bundled manifests and selected data artifacts. Methods may also be selected individually with `--method E8`, `E9` or `MiniCheck`; `reference` is RAGTruth-only.

## Reading results

`results/finalization/evaluations` separates RAGTruth pilot/final and LLM-AggreFact development/test. The latter excludes RAGTruth and is a balanced sample, not an official leaderboard run. Original-human span metrics and unvalidated automated-reference correction metrics are labelled separately. LLM-AggreFact directly evaluates verification; it does not validate corrected-answer preservation. Abstention and invalid predictions count as unsuccessful in full-population accuracy and remain explicit in selective coverage.

The simple methodology/metrics PDF and editable source are in docs/. The six-page dashboard reads saved results only. Historical FiQA, rejected phases, raw outputs and source snapshots remain in the separate research archive, outside this clean project. Full recovery backups also retain the original local runtime; they are not part of the submission ZIP.
'''
def historical_archive():
    dest=Path('submission_history/criticrag-historical-research.zip')
    if dest.exists():return dest
    paths=[p for folder in ['.streamlit','configs','critic','dashboard','data','distributed','docs','evaluation','experiments','generation','gpu','ingestion','metrics','phase16','phase17','pipeline','results','retrieval','scripts','tests','finalization'] for p in Path(folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    paths += [p for p in Path('.').iterdir() if p.is_file() and p.suffix in {'.py','.md','.toml','.txt'} and p.name!='submission-checkpoint-console.txt']
    with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,allowZip64=True) as z:
        for p in paths:z.write(p,p.as_posix())
        z.writestr('ARCHIVE_README.txt','Historical research preserved without virtual environments, model weights or credentials. Exact complete local recovery backup is retained separately. Prior scientific artifacts retain their hashes; selected current source changes are intentional finalization changes. Final archive/delivery hashes are maintained outside this archive; any included prior packaging receipts are historical snapshots.\n')
        z.writestr('ARCHIVE_SHA256.json',json.dumps({p.as_posix():sha(p) for p in paths},indent=2))
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None
        inventory=json.loads(z.read('ARCHIVE_SHA256.json'))
        assert all(hashlib.sha256(z.read(p)).hexdigest()==h for p,h in inventory.items())
    atomic_json(ROOT/'historical-archive.json',{'path':str(dest),'sha256':sha(dest),'files':len(paths),'bytes':dest.stat().st_size,'verification':'ZIP CRC and every archived member SHA256 verified'})
    return dest
def zip_submission():
    dest=Path('submission_dist');dest.mkdir(exist_ok=True);archive=dest/'CriticRAG_Submission.zip'
    files=[p for p in DEST.rglob('*') if p.is_file() and not any(part in {'.git','.venv','__pycache__','.pytest_cache'} for part in p.parts) and p.name not in {'.env','token','stored_tokens'}]
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,allowZip64=True) as z:
        for p in files:z.write(p,Path('CriticRAG')/p.relative_to(DEST))
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
    atomic_json(ROOT/'submission-package.json',{'path':str(archive),'sha256':sha(archive),'bytes':archive.stat().st_size,'files':len(files),'excluded':'venv,Git,large model caches,credentials,Python/test caches','scope':'Clean project, selected benchmark artifacts and simple methodology/metrics paper'})
    print('Verified submission ZIP',archive)
