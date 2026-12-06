"""Capture Phase 1.6 starting state without changing prior artifacts."""
from pathlib import Path
import hashlib,json,subprocess,zipfile
from datetime import datetime,timezone

root=Path('results/development/phase16/start');root.mkdir(parents=True,exist_ok=False)
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
old=Path('results/development/phase15')
inventory=read(old/'validation/final-source-sha256.json')
changed=[p for p,h in inventory.items() if sha(p)!=h]
assert not changed,changed
close=read(old/'validation/closeout.json')
assert sha(close['source_archive'])==close['source_archive_sha256']
with zipfile.ZipFile(close['source_archive']) as z:
    assert all(hashlib.sha256(z.read(p)).hexdigest()==h for p,h in inventory.items())
historic=read(old/'audit-v1/historical-sha256.json')
assert all(sha(p)==h for p,h in historic.items())
allold={p.as_posix():sha(p) for folder in [old,Path('results/smoke')] for p in folder.rglob('*') if p.is_file()}
docs=['SCIENTIFIC_ROOT_CAUSE_ANALYSIS','METHODOLOGY_V2','MODEL_AND_VERIFICATION_VALIDATION','EXPERIMENT_LEDGER','METRIC_DEFINITIONS_AND_VALIDATION','HUMAN_ANNOTATION_PROTOCOL','PHASE1_5_VALIDATION_REPORT','RESEARCH_LOG']
summary=read(old/'comparison-v2/summary-v3.json')['datasets']['ragtruth']['conditions']
assert len(summary)==10
cm=summary['E4']['confusion_evaluable'];assert cm=={'tp':2,'fp':2,'fn':10,'tn':28}
rows=read(old/'comparison-v2/result.json');rt=[r for r in rows if r['dataset']=='ragtruth']
assert sum(c['historical_independent']['verdict']!=c['independent']['verdict'] for r in rt for c in r['claims'])==14
record={'created_at':datetime.now(timezone.utc).isoformat(),'branch':subprocess.check_output(['git','branch','--show-current'],text=True).strip(),
 'git_head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'working_tree':subprocess.check_output(['git','status','--porcelain'],text=True),
 'phase15_source_files_verified':len(inventory),'historical_files_verified':len(historic),
 'reviewed_documents':{d:sha(Path('docs',d+'.md')) for d in docs},'ten_policies':summary,
 'phase15_evidence_sha256':allold,'authorization':'Phase1.6 RAGTruth-only development20; pilot/final/lab forbidden',
 'next_step':'Commit recorded Phase1.5 source inventory and this checkpoint; freeze metadata-only RAGTruth sampling and capability fixtures.'}
(root/'starting-state.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
Path('results/development/phase16/progress.json').write_text(json.dumps({'completed':['Phase1.5 source/evidence integrity','ten-policy numerical reconstruction'],
 'pending':['version-controlled checkpoint','RAGTruth-only20manifest','capability suite','model benchmarking','extraction/verification/localization/correction controls','human materials','dashboard','final validation'],
 'next_step':record['next_step']},indent=2),encoding='utf-8')
Path('results/development/phase16/start/checkpoint-paths.txt').write_text('\n'.join(sorted(inventory))+ '\nresults/development/phase16/start/starting-state.json\n',encoding='utf-8')
print('Verified source archive',len(inventory),'files; historical',len(historic),'; ten-policy E4',cm)
