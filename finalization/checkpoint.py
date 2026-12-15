"""Full private recovery backup, including uncommitted research and local runtime."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,zipfile,subprocess,shutil,os
ROOT=Path(__file__).resolve().parents[1];DEST=ROOT/'submission_history';DEST.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
record=DEST/'checkpoint.json'
if record.exists():
    prior=json.loads(record.read_text(encoding='utf-8'))
    assert sha(prior['archive'])==prior['archive_sha256'];print('Recovery archive already verified',flush=True);raise SystemExit(0)
# No credential files are copied. External Ollama weights remain in their original
# store; exact model digests and local checkpoint files are retained in the archive.
excluded_roots={'submission_history','submission','submission_dist'}
files=[];excluded=[]
for path,dirs,names in os.walk(ROOT):
    current=Path(path);relative=current.relative_to(ROOT)
    if not relative.parts:dirs[:]=[d for d in dirs if d not in excluded_roots]
    for name in names:
        p=current/name
        if name in {'.env','token','stored_tokens','submission-checkpoint-console.txt'}:
            excluded.append({'path':p.relative_to(ROOT).as_posix(),'reason':'credential file; kept only in original location'});continue
        if p.exists():files.append(p)
        else:excluded.append({'path':p.relative_to(ROOT).as_posix(),'reason':'disappeared during enumeration; original tracked version remains recoverable from included Git objects'})
archive=DEST/'criticrag-complete-recovery-20261207.zip';inventory={};total=sum(p.stat().st_size for p in files)
assert shutil.disk_usage(ROOT).free>total+2*1024**3,'Insufficient free space for full recoverable checkpoint'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED,allowZip64=True) as z:
    for index,p in enumerate(files):
        digest=hashlib.sha256();name=p.relative_to(ROOT).as_posix()
        with p.open('rb') as source,z.open(name,'w',force_zip64=True) as target:
            while chunk:=source.read(8*1024*1024):digest.update(chunk);target.write(chunk)
        inventory[name]={'sha256':digest.hexdigest(),'bytes':p.stat().st_size}
        if index%5000==0:print('Backed up',index,'/',len(files),flush=True)
print('Verifying complete recovery archive',flush=True)
with zipfile.ZipFile(archive) as z:
    for index,(name,value) in enumerate(inventory.items()):
        digest=hashlib.sha256()
        with z.open(name) as source:
            while chunk:=source.read(8*1024*1024):digest.update(chunk)
        assert digest.hexdigest()==value['sha256'],name
        if index%5000==0:print('Verified',index,'/',len(files),flush=True)
(DEST/'checkpoint-files.json').write_text(json.dumps(inventory,indent=2),encoding='utf-8')
record.write_text(json.dumps({'created_at':datetime.now(timezone.utc).isoformat(),'archive':str(archive),'archive_sha256':sha(archive),
 'files':len(files),'uncompressed_bytes':total,'git_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
 'git_status':subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True),'excluded':excluded,
 'external_models':'Original Ollama model store retained; pinned identities in configs/model_artifacts and configs/model_candidates; not copied or deleted',
 'verification':'Every archived file independently reread and SHA256 matched; includes .git, .venv, .cache, raw datasets and all previous results'},indent=2),encoding='utf-8')
print('Complete recoverable checkpoint verified:',len(files),'files,',total,'bytes',flush=True)
