"""Final source/evidence inventory; no inference and no historical writes."""
from pathlib import Path
import ast
import hashlib
import json
import zipfile
import xml.etree.ElementTree as ET
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pipeline.schemas import content_hash
base=Path('results/development/phase15');dest=base/'validation'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
manifest=read(base/'controlled-v1/manifest.json')
checks={}
checks['executed_core_code_still_matches_resume_snapshot']=all(content_hash(Path(p).read_text(encoding='utf-8-sig'))==h for p,h in manifest['configuration']['code'].items())
checks['historical_files_unchanged']=all(Path(p).exists() and sha(p)==h for p,h in read(base/'audit-v1/historical-sha256.json').items())
checks['reproducibility_invariants']=read(dest/'validation.json')['passed']
checks['final_dashboard']=read(base/'dashboard-final-validation.json')['passed']
checks['historical_dashboard']=read(base/'dashboard-historical-v2-validation.json')['passed']
test=ET.parse(base/'final-tests.xml').getroot().find('testsuite')
checks['tests']=test.get('tests')=='44' and test.get('failures')=='0' and test.get('errors')=='0' and test.get('skipped')=='0'
docs=['SCIENTIFIC_ROOT_CAUSE_ANALYSIS','METHODOLOGY_V2','MODEL_AND_VERIFICATION_VALIDATION','EXPERIMENT_LEDGER','METRIC_DEFINITIONS_AND_VALIDATION','HUMAN_ANNOTATION_PROTOCOL','PHASE1_5_VALIDATION_REPORT','RESEARCH_LOG']
checks['eight_consolidated_documents']=all(Path('docs',d+'.md').is_file() for d in docs)
files=sorted({p for folder in ['critic','generation','gpu','retrieval','pipeline','evaluation','experiments','scripts','tests','dashboard','configs','ingestion','distributed','metrics','docs'] for p in Path(folder).rglob('*') if p.is_file() and p.suffix in {'.py','.yaml','.json','.ps1','.md'} and '__pycache__' not in p.parts})
files+=[Path(p) for p in ['README.md','pyproject.toml','requirements-v2.lock.txt','requirements-v2.txt']]
for p in files:
    if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'),filename=str(p))
checks['all_archived_python_parses']=True
archive=dest/'final-source-phase15.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as out:
    for p in files:out.write(p,p.as_posix())
inventory={p.as_posix():sha(p) for p in files}
(dest/'final-source-sha256.json').write_text(json.dumps(inventory,indent=2),encoding='utf-8')
result={'passed':all(checks.values()),'checks':checks,'tests':int(test.get('tests')),
    'dashboard_checks':len(read(base/'dashboard-final-validation.json')['checks'])+len(read(base/'dashboard-historical-v2-validation.json')['checks']),
    'source_files':len(files),'source_archive':str(archive),'source_archive_sha256':sha(archive),
    'comparison':'results/development/phase15/comparison-v2','human_validation':'pending','pilot_started':False}
(dest/'closeout.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2));raise SystemExit(0 if result['passed'] else 1)
