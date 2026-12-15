"""Pinned MiniCheck runtime shared by both benchmark adapters."""
from pathlib import Path
import time,math,os
import torch
from transformers import AutoTokenizer,AutoModelForSeq2SeqLM
from gpu.policy import verify_model
from .data import sha
class MiniCheck:
    def __init__(self,artifact):
        def local(p):
            path=Path(p)
            return path if path.exists() else Path(os.environ.get('CRITICRAG_ARTIFACT_ROOT','.'))/path
        assert all(sha(local(p))==h for p,h in artifact['files_sha256'].items()),'Pinned MiniCheck files changed'
        self.tokenizer=AutoTokenizer.from_pretrained(local(artifact['local_path']),local_files_only=True)
        self.model=AutoModelForSeq2SeqLM.from_pretrained(local(artifact['local_path']),local_files_only=True,torch_dtype=torch.bfloat16).to('cuda:0').eval()
        verify_model(self.model)
    def assess(self,document,claim):
        started=time.perf_counter();tok=self.tokenizer;doc=tok.encode(document,add_special_tokens=False);hyp=tok.encode(claim,add_special_tokens=False);budget=2048-len(hyp)-32
        if budget<64:return {'supported':None,'status':'INVALID','reason':'Claim exceeds frozen2048context; no truncation','windows':[]}
        windows=[]
        for i in range(0,max(1,len(doc)),budget-64):
            part=doc[i:i+budget];text='predict: '+tok.decode(part,skip_special_tokens=True)+tok.eos_token+claim
            batch=tok(text,truncation=False,return_tensors='pt')
            if batch['input_ids'].shape[1]>2048:return {'supported':None,'status':'INVALID','reason':'Re-encoded window exceeds budget; no crop','windows':windows}
            batch={k:v.to('cuda:0') for k,v in batch.items()};verify_model(self.model)
            with torch.inference_mode():
                logits=self.model(**batch,decoder_input_ids=torch.zeros((1,1),dtype=torch.long,device='cuda:0')).logits[0,0]
                scores=logits[torch.tensor([3,209],device='cuda:0')].float().softmax(-1);assert scores.device.type=='cuda';probability=scores[1].item()
            verify_model(self.model)
            if not math.isfinite(probability):raise ValueError('Nonfinite CUDA score')
            windows.append({'token_start':i,'token_end':i+len(part),'input_tokens':batch['input_ids'].shape[1],'support_score_uncalibrated':probability})
            if i+budget>=len(doc):break
        score=max(w['support_score_uncalibrated'] for w in windows)
        return {'supported':score>.5,'score':score,'status':'completed','windows':windows,'document_tokens':len(doc),'seconds':time.perf_counter()-started,
          'parameters_cuda':all(p.device.type=='cuda' for p in self.model.parameters()),'buffers_cuda':all(p.device.type=='cuda' for p in self.model.buffers()),'calibrated':False}
    def close(self):
        del self.model;torch.cuda.empty_cache()
