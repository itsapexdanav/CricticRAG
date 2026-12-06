from __future__ import annotations
import json
from pathlib import Path
from gpu.policy import adaptive_batches, release_cuda, require_cuda, verify_model

class CrossEncoderReranker:
    def __init__(self, model_name='BAAI/bge-reranker-base',device='cuda:0',batch_size=8):
        from sentence_transformers import CrossEncoder
        self.device = str(require_cuda(device))
        artifact = json.loads(Path('configs/model_artifacts/reranker.json').read_text(encoding='utf-8'))
        if artifact['repo'] != model_name:
            raise ValueError('Reranker differs from pinned artifact')
        self.model = CrossEncoder(artifact['local_path'],device=self.device,local_files_only=True)
        verify_model(self.model.model,self.device)
        self.batch_size,self.retries = batch_size,[]
        self.truncation_events=[]

    def rerank(self,question,candidates):
        if not candidates:
            return []
        verify_model(self.model.model,self.device)
        pairs = [(question,item['text']) for item in candidates]
        window=min(self.model.tokenizer.model_max_length,self.model.model.config.max_position_embeddings)
        lengths=[len(self.model.tokenizer(a,b,truncation=False)['input_ids']) for a,b in pairs]
        self.truncation_events.extend({'chunk_id':item['chunk_id'],'tokens':length,'encoder_window':window}
                                      for item,length in zip(candidates,lengths) if length>window)
        scores = adaptive_batches(pairs,lambda batch:list(self.model.predict(batch,batch_size=len(batch),show_progress_bar=False)),self.batch_size,self.retries.append)
        ranked = [{**item,'reranker_score':float(score),'retrieval_score':float(score),'rrf_score':item.get('rrf_score',item['retrieval_score'])} for item,score in zip(candidates,scores)]
        return sorted(ranked,key=lambda item:(-item['retrieval_score'],item['chunk_id']))

    def close(self):
        self.model = None
        release_cuda()
