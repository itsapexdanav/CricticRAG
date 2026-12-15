"""Verify access without displaying authentication material."""
from pathlib import Path
import json
from huggingface_hub import HfApi,get_token,hf_hub_download
root=Path('results/finalization');root.mkdir(parents=True,exist_ok=True)
token=get_token()
if not token:
    (root/'aggrefact-access.json').write_text(json.dumps({'accessible':False,'reason':'No Hugging Face token found by the project Python environment; account acceptance alone is insufficient for authenticated download.'},indent=2),encoding='utf-8')
    print('AUTHENTICATION_NOT_FOUND: project Python cannot find a local Hugging Face token.');raise SystemExit(2)
try:
    info=HfApi().dataset_info('lytang/LLM-AggreFact',token=token,files_metadata=True)
    candidates=[s.rfilename for s in info.siblings if s.rfilename.endswith('.parquet')]
    assert candidates,'No parquet files in official repository'
    selected=next((p for p in candidates if 'dev' in p),candidates[0])
    path=hf_hub_download('lytang/LLM-AggreFact',selected,repo_type='dataset',revision=info.sha,token=token,local_dir='.cache/datasets/llm-aggrefact')
    for filename in candidates:
        hf_hub_download('lytang/LLM-AggreFact',filename,repo_type='dataset',revision=info.sha,token=token,local_dir='.cache/datasets/llm-aggrefact')
    (root/'aggrefact-access.json').write_text(json.dumps({'accessible':True,'repo':'lytang/LLM-AggreFact','revision':info.sha,'files':candidates,'first_file':selected,'local_path':path,'license':'cc-by-nd-4.0','usage':'evaluation only; no pretraining/fine-tuning'},indent=2),encoding='utf-8')
    print('Official gated dataset access verified; revision',info.sha)
except Exception as e:
    # Error type and HTTP status only: never log request headers or tokens.
    status=getattr(getattr(e,'response',None),'status_code',None)
    print('ACCESS_FAILED',type(e).__name__,'HTTP',status);raise SystemExit(3)
