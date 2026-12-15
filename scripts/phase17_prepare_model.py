"""One failure-motivated specialized candidate; pin revision and file hashes."""
from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import *
from huggingface_hub import HfApi,snapshot_download
target=Path('configs/model_candidates/phase17-minicheck-t5.json')
if target.exists():
    a=read(target);assert all(sha(p)==h for p,h in a['files_sha256'].items());print('Pinned model already present; no download');raise SystemExit(0)
repo='lytang/MiniCheck-Flan-T5-Large';info=HfApi().model_info(repo)
root=Path('.cache/checkpoints/phase17-minicheck-t5')/info.sha
snapshot_download(repo,revision=info.sha,local_dir=root,max_workers=1,allow_patterns=['config.json','tokenizer*','special_tokens_map.json','spiece.model','pytorch_model.bin','model.safetensors','README.md'])
save(target,{'repo':repo,'revision':info.sha,'local_path':str(root),'license':'MIT','parameters_approx':770000000,'role':'binary specialized grounding, not four-state verifier','dtype':'bfloat16','context':2048,'files_sha256':{p.as_posix():sha(p) for p in root.iterdir() if p.is_file()}})
print('Pinned',repo,info.sha)
