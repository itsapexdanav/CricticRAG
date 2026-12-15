"""Prepare ID-only future review roster; never open reserved records/annotations."""
from pathlib import Path
import json
import hashlib
source=Path('data/manifests/phases-v2.1.json')
manifest=json.loads(source.read_text(encoding='utf-8'))
roster=manifest['human_review']
assert set(roster)=={'fiqa','ragtruth'} and all(len(v)==50 and len(set(v))==50 for v in roster.values())
out=Path('results/development/phase15/human-review-preparation.json')
out.write_text(json.dumps({'manifest_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_manifest':str(source),
    'record_ids':roster,'annotations_loaded':False,'answers_generated':False,'status':'ID-only roster prepared; final inference and real two-reviewer annotation require separate authorization',
    'protocol':'docs/HUMAN_ANNOTATION_PROTOCOL.md','actual_human_labels':0},indent=2),encoding='utf-8')
print('Prepared 50 + 50 ID-only review roster; no reserved records opened')
