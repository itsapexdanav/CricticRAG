"""Final read-only source/provenance/dependency checks plus saved test evidence."""
from datetime import datetime,timezone
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pipeline.schemas import content_hash

def run(command):
    result=subprocess.run(command,capture_output=True,text=True,encoding='utf-8',errors='replace')
    return {'command':command,'returncode':result.returncode,'stdout':result.stdout,'stderr':result.stderr}
roots=['critic','generation','gpu','ingestion','retrieval','pipeline','evaluation','experiments','dashboard','distributed','scripts','tests']
files=[p for root in roots for p in Path(root).rglob('*.py')]+list(Path('.').glob('*.py'))
for path in files:
    ast.parse(path.read_text(encoding='utf-8-sig'),filename=str(path))
root=Path('results/smoke/paired/smoke-20261206-v2r2')
manifest=json.loads((root/'manifest.json').read_text(encoding='utf-8'))
source_matches={name:content_hash(Path(name).read_text(encoding='utf-8-sig'))==digest for name,digest in manifest['source_hashes'].items()}
links=[]
documents=[Path('README.md')]+[p for p in Path('docs').glob('*.md') if p.stem.isupper()]
for path in documents:
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',path.read_text(encoding='utf-8-sig')):
        if '://' in target or target.startswith('#'):
            continue
        resolved=(path.parent/target.split('#')[0]).resolve()
        links.append({'document':str(path),'target':target,'exists':resolved.exists()})
checks=[run([sys.executable,'-m','pip','check']),run(['git','diff','--check']),run(['git','diff','--exit-code','--','results/metrics','results/raw','data/raw'])]
result={'timestamp':datetime.now(timezone.utc).isoformat(),'python_sources_parsed':len(files),
    'current_core_matches_smoke_source_snapshot':all(source_matches.values()),'source_hashes':source_matches,
    'documentation_file_links':links,'commands':checks,
    'executed_test_evidence':{'offline':{'command':'.venv/Scripts/python.exe -m pytest -q','passed':33,'skipped':2,'failed':0,'warnings':1,'seconds':8.64},
    'cuda':{'command':'CRITICRAG_TEST_GPU=1 .venv/Scripts/python.exe -m pytest tests/test_gpu_retrieval.py -q','passed':2,'skipped':0,'failed':0,'seconds':2.13},
    'note':'These test results were observed in the session before this final static validation; this script does not rerun tests or inference.'}}
result['powershell_source_parse']={'files':5,'passed':True,'note':'Observed separately using System.Management.Automation.Language.Parser.ParseFile on all five scripts; no services launched.'}
result['passed']=all(source_matches.values()) and all(link['exists'] for link in links) and all(q['returncode']==0 for q in checks)
Path('results/infrastructure/validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ['source_hashes','documentation_file_links','commands','executed_test_evidence']},indent=2))
print('Broken documentation links:',[q for q in links if not q['exists']])
raise SystemExit(0 if result['passed'] else 1)
