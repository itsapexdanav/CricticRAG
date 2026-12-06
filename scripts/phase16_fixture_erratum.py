"""Correct an authored open-world entity label before qualification is inspected."""
from pathlib import Path
import json,hashlib
old=Path('results/development/phase16/capability-fixtures-v1');root=old.with_name('capability-fixtures-v2');root.mkdir(exist_ok=False)
for split in ['prompt-development','qualification']:
    cases=json.loads((old/(split+'.json')).read_text(encoding='utf-8'))
    for c in cases:
        if c['category']=='entity' and c['id'].endswith('-1'): c['expected']='UNSUPPORTED'
    (root/(split+'.json')).write_text(json.dumps(cases,indent=2),encoding='utf-8')
protocol=json.loads((old/'protocol.json').read_text(encoding='utf-8'))
protocol['erratum']='Ownership of red plant and Mira ownership of blue do not establish exclusive ownership; blue ownership by first entity is UNSUPPORTED, not CONTRADICTED. Detected during initial prompt-development baseline; qualification outputs not inspected. No prompts changed.'
protocol['supersedes']=str(old);protocol['hashes']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in root.glob('*.json')}
(root/'protocol.json').write_text(json.dumps(protocol,indent=2),encoding='utf-8')
print('Authored entity-label erratum saved; old fixture/results preserved')
