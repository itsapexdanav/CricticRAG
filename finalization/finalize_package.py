"""Finish packaging after actual PDF inspection and successful validation."""
from pathlib import Path
import sys,subprocess,json,shutil,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from finalization.data import ROOT,read,sha
from finalization.package import build_export,historical_archive,zip_submission,DEST,CORE,copy
from finalization.closeout import write
from experiments.storage import atomic_json

def sync_receipts():
    for name in ['closeout.json','cleanup-inventory.json','cache-cleanup.json','progress.json','historical-archive.json','postprocessing.json']:
        p=ROOT/name
        if p.exists():copy(p,DEST/p)
    for name in ['FINAL_REPRODUCIBILITY.md','FINAL_SUBMISSION_CHECKLIST.md']:
        p=Path('docs')/name;copy(p,DEST/p)

def main():
    assert read(ROOT/'validation.json')['passed']
    review=read(ROOT/'pdf-review.json')
    assert review['passed'] and review['pdf_sha256']==sha('docs/FINAL_METHOD_AND_METRICS.pdf'),'Inspect current PDF before packaging'
    subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File','finalization/cleanup.ps1'],check=True)
    write();build_export();write();sync_receipts()
    # Verify final refresh did not change the code exercised by prior tests.
    for name in CORE:assert sha(Path('finalization')/name)==sha(DEST/'src/criticrag'/name)
    assert sha('finalization/dashboard.py')==sha(DEST/'dashboard/app.py')
    post=read(ROOT/'postprocessing.json')
    for name,inputs in [('report',['publication.py','aggregate.py']),('export',['package.py','aggregate.py','publication.py','dashboard.py','cli.py'])]:
        post['steps'][name].update(code_fingerprint=hashlib.sha256(''.join(sha(Path('finalization')/p) for p in inputs).encode()).hexdigest(),status='completed',final_layout_or_documentation_refresh=True)
    atomic_json(ROOT/'postprocessing.json',post);sync_receipts()
    historical_archive();write();sync_receipts()
    inventory={p.relative_to(DEST).as_posix():sha(p) for p in DEST.rglob('*') if p.is_file() and '__pycache__' not in p.parts and '.pytest_cache' not in p.parts and p.name!='FILES_SHA256.json'}
    atomic_json(DEST/'FILES_SHA256.json',inventory)
    zip_submission()
    atomic_json(ROOT/'delivery.json',{'status':'complete','submission':read(ROOT/'submission-package.json'),'history':read(ROOT/'historical-archive.json'),'paper_sha256':sha('docs/FINAL_METHOD_AND_METRICS.pdf'),'checks_passed':read(ROOT/'validation.json')['passed'],'inventory_files':len(inventory),'clean_project_bytes':sum(p.stat().st_size for p in DEST.rglob('*') if p.is_file()),'disk_free_bytes':shutil.disk_usage('.').free})
    print('Complete. Final delivery receipt: results/finalization/delivery.json',flush=True)

if __name__=='__main__':main()
