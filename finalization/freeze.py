"""Freeze selection, compute budget and held-out sizes before outcome access."""
from pathlib import Path
from collections import Counter
import hashlib,json,sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.storage import atomic_json
from pipeline.schemas import content_hash
ROOT=Path('results/finalization');ROOT.mkdir(parents=True,exist_ok=True)
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
target=ROOT/'protocol.json'
if target.exists():print('Frozen final protocol already exists; no changes');raise SystemExit(0)
rows=read('results/development/phase17/comparison-v1/result.json');counts={}
for name in ['E4','E8','E9','E11','E12','E12-source','E13','E16','MiniCheck-adapted']:
    cm=Counter()
    for r in rows:
        ref={j['claim_id']:j['verdict'] for j in r['development_reference']};answer=r['conditions'][name]['answer'];branch=r['conditions'][name]
        if branch.get('source_patch_projection'):
            present={c['claim_id'] for c in r['claims'] if not any(max(c['start'],a)<min(c['end'],b) for a,b in branch['removed_original_spans'])}
        else:present={c['claim_id'] for c in r['claims'] if ' '.join(c['text'].split()) in ' '.join(answer.split())}
        assert present==set(branch['actual_present_ids'])
        for c in r['claims']:
            supported=ref[c['claim_id']]=='SUPPORTED';kept=c['claim_id'] in present
            cm['tn' if supported and kept else 'fp' if supported else 'fn' if kept else 'tp']+=1
    counts[name]=dict(cm)
assert counts['E8']=={'tp':12,'fp':16,'fn':4,'tn':154} or all(counts['E8'].get(k,0)==v for k,v in {'tp':12,'fp':16,'fn':4,'tn':154}.items())
atomic_json(ROOT/'development-reconstruction.json',{'reference':'unchanged unvalidated Phase1.6 Gemma3','records':20,'claims':186,'conditions':counts})
old=read('results/development/phase16/dataset-v1/manifest.json')
def select(pool,allocation,seed):
    result=[]
    for task,n in allocation.items():
        candidates=sorted([r for r in pool if r['task_type']==task],key=lambda r:content_hash([seed,r['id']]))
        assert len(candidates)>=n;result.extend(candidates[:n])
    return sorted(result,key=lambda r:content_hash([seed,'order',r['id']]))
pilot=select(old['pilot_reserved_metadata_only'],{'QA':5,'Data2txt':5,'Summary':5},2026120701)
test=select(old['final_reserved_metadata_only'],{'QA':34,'Data2txt':33,'Summary':33},2026120702)
protocol={'version':'submission-exploratory-v1','authorization':'Latest final submission request supersedes no-pilot/no-final restriction; laboratory remains forbidden. Scientific gates remain unmet.',
 'methodology':{'primary':'E8 unchanged ordinary Qwen3','secondary':'E9 unchanged structured Qwen3','baseline':'MiniCheck-Flan-T5-Large pinned Phase1.7 artifact','ragtruth_baseline':'E1 original response','E4':'historical development only',
 'selection_rationale':'E8 strongest All20 automated-reference removalF1 with simpler contract; E9 competing preservation/localization. No Phase1.7 intervention met joint criteria.','optional_improvement':'Declined: no verified bounded fix demonstrates joint benefit; no new prompt/model sweep.'},
 'models':{n:read(p) for n,p in {'extractor':'configs/model_artifacts/extractor.json','E8':'configs/model_candidates/phase16-qwen3.json','E9':'configs/model_candidates/phase16-qwen3.json','reference':'configs/model_candidates/phase16-gemma3.json','MiniCheck':'configs/model_candidates/phase17-minicheck-t5.json'}.items()},
 'configuration':{'seed':17,'temperature':0,'top_p':1,'verifier_context':8192,'verifier_output':1024,'extractor_context':6656,'extractor_output':1536,'reference_context':12288,'reference_output':1024,'minicheck_context':2048,'minicheck_dtype':'bfloat16','minicheck_threshold':.5,
 'extraction':'unchanged audited_atomic_claims; failed/empty extraction -> versioned exact source-sentence fallback, mixed atomicity disclosed','correction':'unchanged selective_correction supported-only renderer; UNCERTAIN/INVALID withheld, explicit coverage/loss; not relabeled as factual errors','context_overflow':'INVALID technical prediction, preserve complete evidence and raw reason, include in all coverage/unsuccessful full accuracy; no cropping or new evidence selection'},
 'sampling':{'ragtruth_pilot':pilot,'ragtruth_final':test,'ragtruth_development_reused':old['development'],'ragtruth_full_reserved_target':'300=100/task remains reserved; evaluated subset100=34QA/33Data2txt/33Summary, not natural prevalence',
 'aggrefact_development':50,'aggrefact_test':300,'aggrefact_seed':2026120703,'aggrefact_sampling':'25/25dev and150/150test labels, near-even eligible dataset strata; exact document-group separation; exclude RAGTruth constituent and duplicate doc+claim; freeze manifest before prediction; sampled benchmark, not official leaderboard'},
 'binary_contract':{'SUPPORTED':'supported','UNSUPPORTED':'non-supported','CONTRADICTED':'non-supported','UNCERTAIN':'abstention','INVALID':'invalid','positive_class':'non-supported','forced_mapping':None,'full_accuracy':'abstentions/invalid unsuccessful; answered-case metrics and class-specific unclassified counts reported separately'},
 'evaluation':{'ragtruth_original_human':'response/character/exact/IoU/cleanFP by task; no old offsets transferred to corrected text','ragtruth_correction':'new Gemma3 independent diagnostic labels, separately identified as unvalidated; no genuine human labels fabricated','aggrefact_reference':'official labels only; no extraction/generation/retrieval/replacement labels','bootstrap':'2000 replicates seed20261207; source/doc groups; paired matched coverage; no significance claim'},
 'runtime_plan':{'deadline_context':'User says tomorrow evening; default planning cutoff2026-12-08T18:00:00+05:30, no guarantee of institutional deadline interpretation',
 'ragtruth_new_records':115,'expected_claims_per_record':186/20,'expected_ragtruth_claims':round(115*186/20),'expected_ragtruth_verification_calls':round(115*186/20)*3,
 'expected_aggrefact_verification_calls':700,'mean_saved_E8_seconds':532.7167754/187,'mean_saved_E9_seconds':791.9757891/186,'mean_saved_reference_seconds':545.8832701/186,
 'estimated_gpu_hours_with_extraction_overhead':4.0,'planning_allowance_gpu_hours':6,'reserved_packaging_hours':2,'reason_for100ratherthan300RAGTruth':'Bound new claim-level multi-model inference, retain time for two benchmark adapters, packaging, essential tests, figures and manuscript; sample size fixed now, never changed on performance.'},
 'scientific_readiness':False,'genuine_human_annotations':0,'laboratory_authorized':False,'source_code_freeze':'captured by run manifests before inference; changed code requires new version'}
atomic_json(target,protocol)
print('Frozen E8/E9/T5;RAGTruth15pilot+100heldout;AggreFact50dev+300test; no outcomes inspected')
