"""Acquire one pinned published factual-consistency baseline, not a model sweep."""
from pathlib import Path
import json
from huggingface_hub import HfApi,snapshot_download
repo='lytang/MiniCheck-DeBERTa-v3-Large';target=Path('configs/model_candidates/phase16-minicheck.json')
if target.exists():raise FileExistsError('Pinned artifact already exists')
info=HfApi().model_info(repo);root=Path('.cache/checkpoints/phase16-minicheck')/info.sha
snapshot_download(repo,revision=info.sha,local_dir=root,max_workers=1,allow_patterns=['*.json','*.txt','*.model','*.safetensors','*.bin','README.md'],ignore_patterns=['onnx/*'])
target.write_text(json.dumps({'repo':repo,'revision':info.sha,'local_path':str(root),'license':(info.card_data or {}).get('license'),'role':'published binary factual-consistency baseline; no four-state claim'},indent=2),encoding='utf-8')
print('Pinned MiniCheck:',info.sha)
