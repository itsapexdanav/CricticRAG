"""Convert only pinned GGUF tokenizer metadata; no model architecture conversion."""
from pathlib import Path
import json,re,sys,urllib.request
from gguf import GGUFReader
from transformers.modeling_gguf_pytorch_utils import _gguf_parse_value
from transformers.integrations.ggml import GGUF_TOKENIZER_MAPPING,convert_gguf_tokenizer
for name in ['qwen3','gemma3']:
    a=json.loads(Path(f'configs/model_candidates/phase16-{name}.json').read_text(encoding='utf-8'))
    cache=Path('.cache/tokenizers')/(a['digest']+'.json')
    if cache.exists():continue
    req=urllib.request.Request('http://127.0.0.1:11434/api/show',data=json.dumps({'model':a['tag']}).encode(),headers={'Content-Type':'application/json'})
    shown=json.load(urllib.request.urlopen(req));path=re.search(r'^FROM\s+(.+)$',shown['modelfile'],re.M).group(1).strip().strip('"')
    reader=GGUFReader(path);metadata={}
    for key,dest in GGUF_TOKENIZER_MAPPING['tokenizer'].items():
        field=reader.fields.get('tokenizer.'+key)
        if field is None:continue
        values=[_gguf_parse_value(field.parts[i],field.types) for i in field.data]
        metadata[dest]=values[0] if len(values)==1 else values
    architecture='qwen2' if name=='qwen3' else 'gemma2'
    # These are tokenizer converters, not weight/config conversions. Vocabulary and merges come from this exact GGUF.
    tokenizer,_=convert_gguf_tokenizer(architecture,metadata);tokenizer.save(str(cache))
    out=Path('results/development/phase16/start')/(name+'-tokenizer.json')
    out.write_text(json.dumps({'digest':a['digest'],'gguf_tokenizer_model':metadata['tokenizer_type'],'converter':architecture,
      'vocabulary_size':tokenizer.get_vocab_size(),'source':'exact installed GGUF tokenizer metadata','runtime_check':'Every call checks backend prompt tokens against bound; no truncation permitted'},indent=2),encoding='utf-8')
    print(name,'tokenizer cached',tokenizer.get_vocab_size(),flush=True)
