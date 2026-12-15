from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import torch
from gpu.policy import adaptive_batches, release_cuda, require_cuda, stable_topk, verify_model
from pipeline.schemas import content_hash

class DenseSearch:
    """Pinned CUDA encoder with persistent host cache and chunked CUDA similarity."""
    def __init__(self, documents, model_name='BAAI/bge-base-en-v1.5', cache_dir='.cache/criticrag', device='cuda:0', revision=None, local_files_only=True, batch_size=16):
        from sentence_transformers import SentenceTransformer
        self.device = str(require_cuda(device))
        self.documents, self.model_name = documents, model_name
        self.retries = []
        artifact_path = Path('configs/model_artifacts/embedding.json')
        artifact = json.loads(artifact_path.read_text(encoding='utf-8')) if artifact_path.exists() else {}
        if artifact.get('repo') == model_name:
            revision, location = artifact['revision'], artifact['local_path']
        else:
            if revision is None:
                raise ValueError('Dense model requires pinned revision/artifact; no implicit download')
            location = model_name
        self.model = SentenceTransformer(location, device=self.device, revision=revision, local_files_only=local_files_only)
        self.model.half()
        verify_model(self.model, self.device)
        self.truncation_events = []
        key = content_hash({'model':model_name,'revision':revision,'max_sequence_length':self.model.max_seq_length,'normalization':True,'documents':[(d['chunk_id'],d['text']) for d in documents],'storage_dtype':'float32','inference_dtype':'float16'})
        path = Path(cache_dir) / f'dense-v2-{key}.npy'
        path.parent.mkdir(parents=True, exist_ok=True)
        self.batch_size = batch_size
        if path.exists():
            self.vectors = np.load(path, mmap_mode='r')
        else:
            temp = path.with_suffix('.partial.npy')
            vectors = np.lib.format.open_memmap(temp, mode='w+', dtype='float32', shape=(len(documents),self.model.get_sentence_embedding_dimension()))
            for offset in range(0,len(documents),512):
                texts = [d['text'] for d in documents[offset:offset+512]]
                encoded = adaptive_batches(texts,self._encode,batch_size,self.retries.append)
                vectors[offset:offset+len(texts)] = np.asarray(encoded)
                vectors.flush()
            del vectors
            temp.replace(path)
            self.vectors = np.load(path, mmap_mode='r')
            self.cache_metadata = {'model':model_name,'revision':revision,'max_sequence_length':self.model.max_seq_length,
                                   'storage_dtype':'float32','inference_dtype':'float16',
                                   'truncation_events':self.truncation_events,'note':'Encoder windows may truncate representations; complete passages remain stored and supplied unchanged'}
            path.with_suffix('.json').write_text(json.dumps(self.cache_metadata,indent=2),encoding='utf-8')
        if len(self.vectors) != len(documents):
            raise ValueError('Dense cache row count mismatch')
        if path.with_suffix('.json').exists():
            self.cache_metadata = json.loads(path.with_suffix('.json').read_text(encoding='utf-8'))

    def _encode(self,texts):
        verify_model(self.model,self.device)
        lengths = [len(row) for row in self.model.tokenizer(texts,add_special_tokens=True,truncation=False)['input_ids']]
        self.truncation_events.extend({'text_hash':content_hash(text),'tokens':length,'encoder_window':self.model.max_seq_length}
                                      for text,length in zip(texts,lengths) if length>self.model.max_seq_length)
        return list(np.asarray(self.model.encode(texts,normalize_embeddings=True,batch_size=len(texts),convert_to_numpy=True,show_progress_bar=False,device=self.device),dtype='float32'))

    def search(self,query,k=5,chunk_size=8192):
        q = torch.as_tensor(self._encode([query])[0],device=self.device)
        scores = torch.empty(len(self.documents),device=self.device)
        for start in range(0,len(self.documents),chunk_size):
            block = torch.tensor(np.asarray(self.vectors[start:start+chunk_size]),device=self.device)
            scores[start:start+len(block)] = block @ q
            del block
        ids = [d['chunk_id'] for d in self.documents]
        return [{'chunk_id':ids[i],'score':scores[i].item()} for i in stable_topk(scores,ids,k)]

    def close(self):
        self.model = None
        release_cuda()
