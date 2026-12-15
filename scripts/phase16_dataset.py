"""Metadata-only sampling then selected-only materialization; source-disjoint partitions."""
from pathlib import Path
from collections import Counter,defaultdict
import hashlib,json,random,subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.storage import atomic_json
from pipeline.schemas import content_hash

root=Path('results/development/phase16/dataset-v1')
if root.exists(): raise FileExistsError('Frozen dataset already exists')
raw=Path('data/raw/ragtruth');read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
provenance=read(raw/'manifest.json')
assert all(hashlib.sha256((raw/n).read_bytes()).hexdigest()==h for n,h in provenance['sha256'].items())
old=read('data/manifests/phases-v2.1.json')
original=[r for r in read('results/smoke/paired/smoke-20261206-v2r2/result.json') if r['dataset']=='ragtruth']
keep={r['id'] for r in original};reserved={x['source_id'] for phase in ['pilot','final'] for x in old['phases'][phase]['ragtruth']}
# Only task identifiers are retained for unselected sources; no source evidence is exposed.
tasks={s['source_id']:s['task_type'] for line in (raw/'source_info.jsonl').open(encoding='utf-8') if (s:=json.loads(line))}
metadata=[]
for line in (raw/'response.jsonl').open(encoding='utf-8'):
    r=json.loads(line)
    m={k:r[k] for k in ['id','source_id','model','split']};m['task_type']=tasks[r['source_id']]
    # The only annotation field used for sampling is clean/bad status in eligible TRAIN development groups.
    if r['split']=='train' and r['source_id'] not in reserved: m['development_bad']=bool(r['labels'])
    metadata.append(m)
rng=random.Random(16017);pool=[m for m in metadata if m['split']=='train' and m['source_id'] not in reserved and 'ragtruth_'+str(m['id']) not in keep]
rng.shuffle(pool);selected=[next(m for m in metadata if 'ragtruth_'+str(m['id'])==r['id']) for r in original]
used={m['source_id'] for m in selected};counts=Counter(m['task_type'] for m in selected);strata=Counter((m['task_type'],m.get('development_bad'),m['model']) for m in selected)
while len(selected)<20:
    candidates=[m for m in pool if m['source_id'] not in used]
    chosen=min(candidates,key=lambda m:(counts[m['task_type']],strata[(m['task_type'],m.get('development_bad'),m['model'])]))
    selected.append(chosen);used.add(chosen['source_id']);counts[chosen['task_type']]+=1;strata[(chosen['task_type'],chosen.get('development_bad'),chosen['model'])]+=1
pilot=[]
for m in sorted(metadata,key=lambda m:content_hash([16018,m['id']])):
    if m['split']=='train' and m['source_id'] not in used and m['source_id'] not in {v['source_id'] for v in pilot}:
        pilot.append(m)
        if len(pilot)==50:break
final=[];fc=Counter()
for m in sorted(metadata,key=lambda m:content_hash([16019,m['id']])):
    if m['split']=='test' and m['source_id'] not in used and m['source_id'] not in {v['source_id'] for v in final} and fc[m['task_type']]<100:
        final.append(m);fc[m['task_type']]+=1
assert len(pilot)==50 and len(final)==300,(len(pilot),len(final),fc)
assert not (used&{m['source_id'] for m in pilot}) and not (used&{m['source_id'] for m in final})
assert not ({m['source_id'] for m in pilot}&{m['source_id'] for m in final})
ids={m['id'] for m in selected};source_ids={m['source_id'] for m in selected}
sources={s['source_id']:s for line in (raw/'source_info.jsonl').open(encoding='utf-8') if (s:=json.loads(line))['source_id'] in source_ids}
public=[];gold=[]
for line in (raw/'response.jsonl').open(encoding='utf-8'):
    r=json.loads(line)
    if r['id'] not in ids:continue
    s=sources[r['source_id']];ctx=s['source_info'];text=ctx if isinstance(ctx,str) else json.dumps(ctx,ensure_ascii=False,sort_keys=True)
    item={'id':'ragtruth_'+str(r['id']),'response_id':r['id'],'dataset':'ragtruth','source_id':r['source_id'],'task_type':s['task_type'],'split':r['split'],
      'original_prompt':s['prompt'],'original_response':r['response'],'source_context':ctx,'evidence':[{'chunk_id':'source_'+s['source_id'],'text':text}],
      'generating_model':r['model'],'temperature':r['temperature'],'dataset_revision':provenance['revision']}
    for label in r['labels']:assert item['original_response'][label['start']:label['end']]==label['text']
    public.append(item);gold.append({'id':item['id'],'annotations':r['labels'],'quality':r['quality'],'original_source_record':{k:v for k,v in s.items() if k not in ['source_info','prompt']}})
public.sort(key=lambda r:next(i for i,m in enumerate(selected) if m['id']==r['response_id']))
root.mkdir(parents=True)
def safe(ms):return [{k:v for k,v in m.items() if k!='development_bad'} for m in ms]
manifest={'schema_version':'phase16-dataset-v1','seed':16017,'provenance':provenance,'development':safe(selected),'pilot_reserved_metadata_only':safe(pilot),'final_reserved_metadata_only':safe(final),
 'retained_original_ids':sorted(keep),'development_strata':[{'task':k[0],'bad':k[1],'model':k[2],'count':v} for k,v in strata.items()],
 'old_reserved_groups_excluded_from_development':sorted(reserved),'source_group_disjoint':True,'sampling':'20 train groups; task/model/clean status greedy balance; seeded tie order; final100/task nonrepresentative balanced test sample',
 'git_checkpoint':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'public_hash':content_hash(public),'evaluation_only_hash':content_hash(gold)}
atomic_json(root/'manifest.json',manifest);atomic_json(root/'inference-records.json',public);atomic_json(root/'evaluation-only.json',gold)
atomic_json(Path('configs/phase16-development.json'),{'phase':'phase16-development','dataset':'ragtruth','allowed_record_ids':[r['id'] for r in public],'manifest':str(root/'manifest.json'),'pilot':False,'final':False,'lab':False})
print('Frozen20 development:',dict(counts),'generators:',dict(Counter(r['generating_model'] for r in public)),'bad:',sum(bool(g['annotations']) for g in gold),'reserved metadata:',len(pilot),len(final))
