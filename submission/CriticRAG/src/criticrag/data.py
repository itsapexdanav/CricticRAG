"""Frozen benchmark adapters; reference annotations are stored separately."""
from pathlib import Path
from collections import Counter,defaultdict
import json,hashlib,re
from experiments.storage import atomic_json
from pipeline.schemas import content_hash
ROOT=Path('results/finalization')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):
    p=Path(p)
    if p.exists():
        if read(p)!=v:raise ValueError('Immutable output differs; use a new run: '+str(p))
    else:atomic_json(p,v)
def prepare_ragtruth():
    target=ROOT/'datasets/ragtruth'
    if (target/'manifest.json').exists():return read(target/'manifest.json')
    protocol=read(ROOT/'protocol.json');selected={str(r['id']):('pilot' if phase=='ragtruth_pilot' else 'final') for phase in ['ragtruth_pilot','ragtruth_final'] for r in protocol['sampling'][phase]}
    chosen={str(r['id']):r for phase in ['ragtruth_pilot','ragtruth_final'] for r in protocol['sampling'][phase]}
    raw=Path('data/raw/ragtruth');provenance=read(raw/'manifest.json')
    assert provenance['revision']=='c103204b9ce28d6bbad859304bf30de72b8ed8fe'
    assert all(sha(raw/p)==h for p,h in provenance['sha256'].items())
    source_ids={r['source_id'] for r in chosen.values()}
    sources={r['source_id']:r for line in (raw/'source_info.jsonl').open(encoding='utf-8') if (r:=json.loads(line))['source_id'] in source_ids}
    public=[];gold=[]
    for line in (raw/'response.jsonl').open(encoding='utf-8'):
        r=json.loads(line);key=str(r['id'])
        if key not in selected:continue
        s=sources[r['source_id']];assert r['source_id']==chosen[key]['source_id'];ctx=s['source_info'];text=ctx if isinstance(ctx,str) else json.dumps(ctx,ensure_ascii=False,sort_keys=True)
        public.append({'id':'ragtruth_'+key,'dataset':'ragtruth','population':selected[key],'source_id':r['source_id'],'task_type':s['task_type'],
          'split':r['split'],'original_prompt':s['prompt'],'original_response':r['response'],'evidence':[{'chunk_id':'source_'+r['source_id'],'text':text}],'dataset_revision':provenance['revision']})
        assert all(r['response'][g['start']:g['end']]==g['text'] for g in r['labels'])
        gold.append({'id':'ragtruth_'+key,'annotations':r['labels']})
    public.sort(key=lambda r:content_hash([2026120704,r['id']]))
    assert len(public)==115 and len({r['source_id'] for r in public})==115
    dev_sources={r['source_id'] for r in protocol['sampling']['ragtruth_development_reused']};assert not dev_sources&{r['source_id'] for r in public}
    for pop,count in [('pilot',15),('final',100)]:assert sum(r['population']==pop for r in public)==count
    manifest={'dataset':'ragtruth','revision':provenance['revision'],'raw_sha256':provenance['sha256'],'protocol_sha256':sha(ROOT/'protocol.json'),'records':[{'id':r['id'],'population':r['population'],'source_id':r['source_id'],'task_type':r['task_type']} for r in public],
      'public_hash':content_hash(public),'evaluation_hash':content_hash(gold),'strata':{pop:dict(Counter(r['task_type'] for r in public if r['population']==pop)) for pop in ['pilot','final']},'sampling':'Fixed reserved metadata selection before outcomes; no replacements'}
    save(target/'public.json',public);save(target/'evaluation-only.json',gold);save(target/'manifest.json',manifest)
    return manifest
def prepare_aggrefact():
    target=ROOT/'datasets/llm-aggrefact'
    if (target/'manifest.json').exists():return read(target/'manifest.json')
    access=read(ROOT/'aggrefact-access.json')
    if not access['accessible']:raise ValueError('Official gated access remains unavailable; no substitute dataset used')
    from huggingface_hub import hf_hub_download,get_token
    import pandas as pd
    repo=access['repo'];revision=access['revision'];groups={};files={};allrows={}
    for split in ['dev','test']:
        paths=[f for f in access['files'] if '/'+split+'-' in f or '/'+split+'/' in f or f.startswith(split+'-')]
        if not paths:raise ValueError('Official split filename not recognized: '+split)
        records=[]
        for filename in paths:
            local=Path('.cache/datasets/llm-aggrefact')/filename
            if not local.exists():local=Path(hf_hub_download(repo,filename,repo_type='dataset',revision=revision,token=get_token(),local_dir='.cache/datasets/llm-aggrefact'))
            files[filename]=sha(local);frame=pd.read_parquet(local)
            assert {'dataset','doc','claim','label','contamination_identifier'}<=set(frame.columns)
            for r in frame.to_dict('records'):
                if 'ragtruth' in re.sub(r'[^a-z]','',str(r['dataset']).lower()):continue
                if int(r['label']) not in {0,1} or not isinstance(r['doc'],str) or not isinstance(r['claim'],str):raise ValueError('Invalid official row')
                # Source hashing removes superficial whitespace differences for grouping only.
                r['source_group']=content_hash(' '.join(r['doc'].split()));r['pair_hash']=content_hash([r['source_group'],' '.join(r['claim'].split())])
                r['split']=split;records.append(r)
        allrows[split]=records
    # Prevent repeated document groups crossing our dev/test samples, including
    # official-split duplicates. This exclusion is frozen before any predictions.
    test_groups={r['source_group'] for r in allrows['test']}
    eligible_dev=[r for r in allrows['dev'] if r['source_group'] not in test_groups]
    protocol=read(ROOT/'protocol.json');seed=protocol['sampling']['aggrefact_seed'];selected=[]
    for split,n,records in [('dev',50,eligible_dev),('test',300,allrows['test'])]:
        strata=defaultdict(list)
        for r in records:strata[(r['dataset'],int(r['label']))].append(r)
        for key in strata:strata[key].sort(key=lambda r:content_hash([seed,split,r['pair_hash'],r['contamination_identifier']]))
        chosen=[];seen_pairs=set();counts=Counter();datasets=sorted({r['dataset'] for r in records})
        # Round-robin constituent allocation within each class, with deterministic ties.
        for label in [0,1]:
            while sum(int(r['label'])==label for r in chosen)<n//2:
                candidates=[d for d in datasets if strata[(d,label)]]
                if not candidates:raise ValueError('Insufficient eligible class population')
                d=min(candidates,key=lambda d:(counts[(d,label)],content_hash([seed,d,label])))
                r=strata[(d,label)].pop(0)
                if r['pair_hash'] in seen_pairs:continue
                chosen.append(r);seen_pairs.add(r['pair_hash']);counts[(d,label)]+=1
        assert len(chosen)==n;selected.extend(chosen)
    public=[];gold=[];metadata=[]
    for r in selected:
        key='aggrefact_'+content_hash([revision,r['split'],r['dataset'],r['pair_hash'],r['contamination_identifier']])[:24]
        public.append({'id':key,'dataset':'llm-aggrefact','population':'development' if r['split']=='dev' else 'test','source_id':r['source_group'],'task_type':r['dataset'],'split':r['split'],
          'original_prompt':'Judge the single claim against the supplied source.','claim':r['claim'],'evidence':[{'chunk_id':'document','text':r['doc']}],'dataset_revision':revision})
        gold.append({'id':key,'official_support_label':int(r['label']),'constituent':r['dataset'],'contamination_identifier':r['contamination_identifier']})
        metadata.append({'id':key,'source_id':r['source_group'],'pair_hash':r['pair_hash'],'population':public[-1]['population'],'constituent':r['dataset'],'official_label_for_sampling':int(r['label'])})
    public.sort(key=lambda r:content_hash([seed,'order',r['id']]))
    assert not {r['source_id'] for r in public if r['population']=='development'}&{r['source_id'] for r in public if r['population']=='test'}
    manifest={'dataset':'llm-aggrefact','repo':repo,'revision':revision,'license':'cc-by-nd-4.0','usage':'evaluation only; not for training','protocol_sha256':sha(ROOT/'protocol.json'),
      'raw_sha256':files,'public_hash':content_hash(public),'evaluation_hash':content_hash(gold),'records':metadata,'excluded':'RAGTruth constituent; duplicate doc/claim; dev documents present anywhere in official test',
      'scope':'50balanceddev+300balancedtest; approximately equal constituent allocation; sampled evaluation, not official leaderboard','contamination':'Identifiers retained for audit. MiniCheck authors state training excludes this benchmark; exact upstream model-pretraining overlap unknown; no guaranteed contamination-free claim.'}
    save(target/'public.json',public);save(target/'evaluation-only.json',gold);save(target/'manifest.json',manifest);return manifest
def load_public(dataset):
    root=ROOT/'datasets'/dataset;manifest=read(root/'manifest.json');values=read(root/'public.json')
    if content_hash(values)!=manifest['public_hash']:raise ValueError('Public data hash mismatch')
    allowed={'id','dataset','population','source_id','task_type','split','original_prompt','original_response','claim','evidence','dataset_revision'}
    if any(set(v)-allowed or any(set(e)!={'chunk_id','text'} for e in v['evidence']) for v in values):raise ValueError('Unexpected field in inference public schema')
    if {v['id'] for v in values}!={v['id'] for v in manifest['records']}:raise ValueError('Frozen allowlist mismatch')
    return values
