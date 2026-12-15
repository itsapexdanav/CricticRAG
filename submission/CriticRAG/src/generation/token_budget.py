"""CPU tokenization from the actual pinned GGUF metadata; never CPU model inference."""
from __future__ import annotations
import re
import json
from pathlib import Path


class TokenBudget:
    def __init__(self,artifact,lifecycle):
        self.digest=artifact['digest']
        self.method='Pinned GGUF tokenization including schema plus 256-token chat-template reserve'
        cache=Path('.cache/tokenizers')/(self.digest+'.json')
        if cache.exists():
            from tokenizers import Tokenizer
            self.tokenizer=Tokenizer.from_file(str(cache))
            return
        from transformers.modeling_gguf_pytorch_utils import load_gguf_checkpoint
        from transformers.integrations.ggml import convert_gguf_tokenizer
        shown=lifecycle.api('/api/show',{'model':artifact['tag']})
        modelfile=shown.get('modelfile','')
        matched=re.search(r'^FROM\s+(.+)$',modelfile,flags=re.MULTILINE)
        if matched is None:
            raise ValueError('Ollama did not expose the local GGUF artifact for verified tokenization')
        path=Path(matched.group(1).strip().strip('"'))
        if not path.is_file():
            raise FileNotFoundError('Local GGUF file is not readable; no approximate truncation is allowed')
        metadata=load_gguf_checkpoint(str(path),return_tensors=False)
        architecture=shown['model_info']['general.architecture']
        self.tokenizer,_=convert_gguf_tokenizer(architecture,metadata['tokenizer'])
        cache.parent.mkdir(parents=True,exist_ok=True)
        self.tokenizer.save(str(cache))

    def count_bound(self,messages,schema=None):
        # No tools, images or injected schemas are placed in the message text.
        # The reserved overhead is checked against actual backend prompt counts.
        tokens=sum(len(self.tokenizer.encode(message['content'],add_special_tokens=False).ids) for message in messages)
        if isinstance(schema,dict):
            tokens+=len(self.tokenizer.encode(json.dumps(schema,ensure_ascii=False,indent=2),add_special_tokens=False).ids)
        return tokens+256
