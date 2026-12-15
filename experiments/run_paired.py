"""Stage-batched, checkpointed primary experiments. Smoke execution is the current authorized phase."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.metadata
import json
from pathlib import Path
import sqlite3
import subprocess
import time
import zipfile

import yaml

from critic.correction import selective_correction
from critic.nli import NLIVerifier
from critic.verification import verify_claims
from evaluation.answer_metrics import score_answers
from evaluation.independent import evaluate_claims
from evaluation.paired_metrics import retrieval_metrics, span_metrics
from evaluation.semantic_citations import assess_citations
from experiments.sampling import prepare_manifests
from experiments.storage import RunStore, atomic_json
from generation.claim_extractor import atomic_claims, historical_claims
from generation.generator import StrictOllamaGenerator, answer_prompt,protocol_hash
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
from ingestion.fiqa import load_records as fiqa_records
from ingestion.ragtruth import load_records as ragtruth_records
from pipeline.paired import CONDITIONS, branch
from pipeline.schemas import Draft, Evidence, content_hash
from retrieval.bm25 import BM25
from retrieval.dense_search import DenseSearch
from retrieval.hybrid import hybrid_search
from retrieval.reranker import CrossEncoderReranker


def artifact(role):
    return json.loads((Path("configs/model_artifacts") / f"{role}.json").read_text(encoding="utf-8"))


def selected_records(manifests, phase):
    lookup = {}
    for split in ("dev", "test"):
        for row in fiqa_records(split=split):
            lookup[row["id"]] = {**row, "dataset": "fiqa", "split": split}
    lookup.update({row["id"]: row for row in ragtruth_records()})
    selected = []
    for dataset in ("fiqa", "ragtruth"):
        for row in manifests["phases"][phase][dataset]:
            selected.append(lookup[row["id"]])
    return selected


def qualification_required(roles,config):
    for role in roles:
        pinned = artifact(role)
        contract=Path('generation/claim_extractor.py' if role=='extractor' else 'generation/generator.py' if role=='generator' else 'critic/verification.py')
        contract_hash=protocol_hash(role)
        qualified = []
        for path in Path("results/qualification").glob(f"{role}-*.json"):
            report = json.loads(path.read_text(encoding="utf-8"))
            if report.get("passed") and report.get("artifact", {}).get("digest") == pinned.get("digest") and report.get('contract_hash')==contract_hash and report.get('context')==config['roles'][role]['context'] and report.get('max_tokens')==config['roles'][role]['max_tokens']:
                qualified.append(report)
        if not qualified:
            raise ValueError(f"Model role has not passed qualification: {role}")
    encoders={role:artifact(role) for role in ['embedding','reranker','nli']}
    if not any(report.get('passed') and report.get('artifacts')==encoders for report in
               [json.loads(path.read_text(encoding='utf-8')) for path in Path('results/qualification').glob('encoders-*.json')]):
        raise ValueError('Current encoder artifacts have not passed CUDA qualification')


def _run(config_path: Path, root: Path, resume=False, reuse: Path | None = None, _state=None,reuse_drafts_only=False):
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    phase = config["phase"]
    approvals_path=Path('configs/phase_approvals.json')
    approvals=json.loads(approvals_path.read_text(encoding='utf-8')) if approvals_path.exists() else {'allowed_phases':['smoke']}
    if phase not in approvals['allowed_phases']:
        raise PermissionError('This phase is not authorized; stop for explicit user approval')
    if phase not in {'smoke','pilot','final'}:
        raise ValueError('Unknown experiment phase')
    conditions = config.get("conditions", ["E1", "E5"])
    if "E6" in conditions:
        raise ValueError("E6 must use the separate targeted-retrieval runner and expanded-evidence evaluation protocol")
    if any(c not in CONDITIONS for c in conditions):
        raise ValueError("Unknown experimental condition")
    roles = {"generator", "extractor", "critic", "evaluator"} | ({'secondary'} if 'secondary' in config['roles'] else set())
    qualification_required(roles,config)
    metadata = {role: artifact(role) for role in roles | {"embedding", "reranker", "nli"}}
    families = [metadata[role]["details"]["family"] for role in ("generator", "extractor", "critic", "evaluator")]
    if len(set(families)) != len(families):
        raise ValueError("Primary model role families must differ")
    if 'secondary' in roles and metadata['secondary']['details']['family'] in families:
        raise ValueError('Secondary evaluator must use a distinct family')
    manifests = prepare_manifests()
    records = selected_records(manifests, phase)
    per_dataset={'smoke':5,'pilot':25,'final':150}[phase]
    if len(records) != 2*per_dataset or sum(r["dataset"] == "fiqa" for r in records) != per_dataset:
        raise ValueError(f'{phase} manifest must contain exactly {per_dataset} records from each dataset')
    hardware = discover()
    card = hardware["gpus"][int(config.get("device", "cuda:0").split(":")[1])]
    lifecycle = ModelLifecycle(config.get("device", "cuda:0"), card["uuid"])
    source_paths = [p for folder in ('critic','generation','gpu','ingestion','retrieval','pipeline','evaluation','experiments') for p in Path(folder).glob('*.py')]
    source_hashes = {p.as_posix(): content_hash(p.read_text(encoding='utf-8-sig')) for p in source_paths}
    environment={d.metadata['Name']:d.version for d in importlib.metadata.distributions()}
    backend_version=lifecycle.api('/api/version')
    if phase=='final':
        protocol=json.loads(Path(config['frozen_protocol']).read_text(encoding='utf-8'))
        experiment_config={k:v for k,v in config.items() if k!='frozen_protocol'}
        if protocol['config_hash']!=content_hash(experiment_config) or protocol['models_hash']!=content_hash(metadata) or protocol['source_hashes']!=source_hashes or protocol['dataset_manifest_checksum']!=manifests['checksum']:
            raise ValueError('Frozen final protocol differs from executable configuration/models/code/data')
    if resume:
        saved_manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        if content_hash(config) != saved_manifest["config_hash"] or content_hash(metadata) != saved_manifest["models_hash"]:
            raise ValueError("Cannot resume with changed config/model artifacts")
        if source_hashes != saved_manifest.get('source_hashes'):
            raise ValueError('Source code changed since run creation; preserve this run and use a new run ID')
        if environment!=saved_manifest['environment'] or backend_version!=saved_manifest['ollama_version']:
            raise ValueError('Runtime dependencies/backend changed; refusing to mix environments on resume')
        manifest = saved_manifest
    else:
        manifest = {"schema_version": "2.0", "run_id": root.name, "phase": phase,
                    "created_at": datetime.now(timezone.utc).isoformat(), "configuration": config,
                    "config_hash": content_hash(config), "models": metadata, "models_hash": content_hash(metadata),
                    "dataset_manifest": manifests, "hardware": hardware,
                    'ollama_version':backend_version,
                    "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                    "git_diff_sha256": content_hash(subprocess.check_output(["git", "diff"], text=True)),
                    "environment": environment,
                    "records": [{"id": r["id"], "dataset": r["dataset"], "source_id": r.get("source_id")} for r in records],
                    "prompt_versions": {"generation": "grounded-v2", "extraction": "atomic-v2.3-source-anchors", "critic": "verification-v2.3-source-anchors", "evaluator": "independent-v2.3-source-anchors"},
                    "human_annotations": "pending actual annotator judgments", "reuse_run": str(reuse) if reuse else None}
        manifest['reused_stages']=['retrieval','draft'] if reuse_drafts_only else ['retrieval','draft','atomic','sentence'] if reuse else []
        manifest['source_hashes'] = source_hashes
    store = RunStore(root, manifest, resume=resume)
    if _state is not None:
        _state['started']=True
    if not resume:
        with zipfile.ZipFile(root/'source.zip','x',compression=zipfile.ZIP_DEFLATED) as archive:
            for path in source_paths:
                archive.write(path,path.as_posix())
    failed = set()
    for record in records:
        store.put(record["id"], "dataset", record)
    if reuse:
        source_manifest=json.loads((reuse/'manifest.json').read_text(encoding='utf-8'))
        if source_manifest['configuration']['roles']['generator']!=config['roles']['generator'] or source_manifest['models']['generator']!=metadata['generator'] or source_manifest['configuration']['retrieval']!=config['retrieval']:
            raise ValueError('Cannot reuse drafts with different generation or retrieval provenance')
        connection = sqlite3.connect(f"file:{reuse.as_posix()}/state.sqlite?mode=ro", uri=True)
        for record in records:
            for stage in (['retrieval','draft'] if reuse_drafts_only else ['retrieval','draft','atomic','sentence']):
                saved = connection.execute("SELECT payload FROM stages WHERE record_id=? AND stage=?", (record["id"], stage)).fetchone()
                if saved:
                    payload = json.loads(saved[0])
                    if stage == "draft":
                        Draft.model_validate(payload["draft"])
                    store.put(record["id"], stage, payload)
        connection.close()

    def process(stage, operation, predicate=lambda _: True):
        for record in records:
            rid = record["id"]
            if rid in failed or not predicate(record) or store.get(rid, stage) is not None:
                continue
            started = time.perf_counter()
            try:
                value = operation(record)
                store.put(rid, stage, value)
                store.event(rid, stage, {"status": "completed", "latency_seconds": time.perf_counter() - started})
            except Exception as exc:
                failed.add(rid)
                store.event(rid, stage, {"status": "error", "error_type": type(exc).__name__, "error": str(exc), "latency_seconds": time.perf_counter() - started})
            print(f"{stage}: {rid}: {'error' if rid in failed else 'completed'}", flush=True)

    def model_stage(role, stage_name, operation):
        pending = [r for r in records if r["id"] not in failed and store.get(r["id"], stage_name) is None]
        if not pending:
            return
        try:
            with lifecycle.stage(stage_name):
                role_config = config["roles"][role]
                client = StrictOllamaGenerator(metadata[role], lifecycle, **role_config)
                store.event('__run__',stage_name,{'model_warmup':client.warm_result})
                def apply(record):
                    # Raw response is durably recorded before parse/correction.
                    client.audit = lambda response: store.event(record["id"], stage_name, {"raw_model_response": response})
                    return operation(record, client)
                process(stage_name, apply)
        except Exception as exc:
            for record in pending:
                failed.add(record["id"])
                store.event(record["id"], stage_name, {"status": "error", "error_type": type(exc).__name__, "error": str(exc)})
        finally:
            atomic_json(root / "gpu_telemetry.json", lifecycle.events)

    fiqa = lambda r: r["dataset"] == "fiqa"
    need_retrieval = any(fiqa(r) and store.get(r["id"], "retrieval") is None for r in records)
    if need_retrieval:
        documents = []
        with Path(config["fiqa_root"], "corpus.jsonl").open(encoding="utf-8") as source:
            for line in source:
                row = json.loads(line)
                documents.append({"chunk_id": row["_id"], "title": row.get("title", ""), "text": (row.get("title", "") + " " + row["text"]).strip()})
        with lifecycle.stage("retrieval"):
            method=config['retrieval'].get('method','hybrid_rerank')
            if method not in {'bm25','dense','hybrid','hybrid_rerank'}:
                raise ValueError('Unknown retrieval ablation method')
            lexical = BM25(documents, device=lifecycle.device) if method!='dense' else None
            dense = DenseSearch(documents, model_name=metadata["embedding"]["repo"], device=lifecycle.device) if method!='bm25' else None
            by_id={d['chunk_id']:d for d in documents}
            try:
                def candidates(record):
                    depth=config['retrieval']['candidate_k']
                    if method in {'bm25','dense'}:
                        retriever=lexical if method=='bm25' else dense
                        ranked=[{**by_id[row['chunk_id']],'retrieval_score':row['score'],f'{method}_score':row['score'],
                                  'source_ranks':{method:rank}} for rank,row in enumerate(retriever.search(record['question'],depth),1)]
                    else:
                        ranked=hybrid_search(record['question'],lexical,dense,documents,k=depth,candidate_k=depth,
                                             rrf_constant=config['retrieval'].get('rrf_constant',60))
                    return {'documents':ranked,'embedding_retries':dense.retries if dense else [],
                            'embedding_cache_metadata':dense.cache_metadata if dense else None,'method':method}
                process('candidates',candidates,fiqa)
            finally:
                if dense:
                    dense.close()
            del dense, lexical, documents
        with lifecycle.stage("reranking"):
            reranker = CrossEncoderReranker(metadata["reranker"]["repo"], device=lifecycle.device) if method=='hybrid_rerank' else None
            try:
                def rank(record):
                    candidate_rows=store.get(record['id'],'candidates')['documents']
                    ranked = reranker.rerank(record["question"], candidate_rows) if reranker else candidate_rows
                    depth = max(10, config["retrieval"]["evaluation_k"], config["retrieval"]["context_k"])
                    for i, doc in enumerate(ranked, 1):
                        doc["rank"] = i
                        doc["supplied_to_generator"] = i <= config["retrieval"]["context_k"]
                    return {"documents": ranked[:depth], "context_ids": [d["chunk_id"] for d in ranked[:config["retrieval"]["context_k"]]],
                            "metrics": retrieval_metrics([d["chunk_id"] for d in ranked[:depth]], record["relevance"]),
                            "reranker_retries": reranker.retries if reranker else [],'reranker_truncation_events':reranker.truncation_events if reranker else [],'method':method}
                process("retrieval", rank, fiqa)
            finally:
                if reranker:
                    reranker.close()
        atomic_json(root / "gpu_telemetry.json", lifecycle.events)

    for record in records:
        if record["dataset"] == "ragtruth" and store.get(record["id"], "draft") is None:
            draft = Draft(dataset="ragtruth", record_id=record["id"], question=record["question"], text=record["original_response"],
                          evidence=tuple(Evidence.model_validate(e) for e in record["evidence"]),
                          generator_config_hash=content_hash(record["generation_metadata"]), prompt_version="ragtruth-original-response")
            store.put(record["id"], "draft", {"draft": draft.model_dump(mode="json"), "source": "original dataset response"})

    def generate(record, client):
        if record["dataset"] == "ragtruth":
            return store.get(record["id"], "draft")
        retrieved = store.get(record["id"], "retrieval")
        evidence = [e for e in retrieved["documents"] if e["chunk_id"] in retrieved["context_ids"]]
        prior=[event['raw_model_response'] for event in store.errors(record['id'])
               if event['stage']=='draft' and 'raw_model_response' in event
               and event['raw_model_response'].get('text','').strip() and event['raw_model_response'].get('done_reason')!='length']
        result = prior[0] if prior else client.complete(answer_prompt(record["question"], evidence))
        draft = Draft(dataset="fiqa", record_id=record["id"], question=record["question"], text=result["text"],
                      evidence=tuple(Evidence(chunk_id=e["chunk_id"], text=e["text"], title=e.get("title", "")) for e in evidence),
                      generator_config_hash=content_hash({"artifact": metadata["generator"], "role": config["roles"]["generator"]}), prompt_version="grounded-v2")
        return {"draft": draft.model_dump(mode="json"), "generation": result}
    model_stage("generator", "draft", generate)

    def get_draft(record):
        return Draft.model_validate(store.get(record["id"], "draft")["draft"])
    def extract(record, client):
        claims, meta = atomic_claims(get_draft(record), client)
        return {"claims": claims, **meta}
    model_stage("extractor", "atomic", extract)
    process("sentence", lambda r: {"claims": historical_claims(get_draft(r))})

    def action_claims(record, condition):
        return store.get(record["id"], CONDITIONS[condition]["extraction"])["claims"]
    def condition_review(record,client,condition):
        if condition != 'E0':
            return verify_claims(client,get_draft(record).question,get_draft(record).evidence,action_claims(record,condition))
        from critic.verifier import review_claims
        draft=get_draft(record)
        old=review_claims(client,draft.question,[e.model_dump() for e in draft.evidence],draft.text,action_claims(record,condition))
        by_id={e.chunk_id:e.text for e in draft.evidence}
        return {'judgments':[{'claim_id':j['claim_id'],'verdict':j['verdict'],'rationale':j['rationale'],
                    'supporting':[{'evidence_id':cid,'quote':by_id[cid]} for cid in j['evidence_chunk_ids']] if j['verdict']=='SUPPORTED' else [],
                    'conflicting':[{'evidence_id':cid,'quote':by_id[cid]} for cid in j['evidence_chunk_ids']] if j['verdict']=='CONTRADICTED' else []} for j in old['verdicts']],
                'historical_algorithm_replay':True,'raw':old}
    for condition in conditions:
        role = CONDITIONS[condition]["critic_role"]
        if role:
            model_stage(role, f"critic_{condition}", lambda r, client, c=condition: condition_review(r,client,c))

    if any(CONDITIONS[c]["nli"] for c in conditions) and any(r["id"] not in failed and store.get(r["id"], "nli") is None for r in records):
        with lifecycle.stage("nli_and_citations"):
            nli = NLIVerifier(device=lifecycle.device, threshold=config["nli_threshold"])
            try:
                def nli_record(record):
                    claims = store.get(record["id"], "atomic")["claims"]
                    evidence = [e.model_dump() for e in get_draft(record).evidence]
                    return {"claims": {c["claim_id"]: nli.predict(c["text"], evidence) for c in claims},
                            'extraction_alignment':{c['claim_id']:nli.predict(c['text'],[{'chunk_id':'draft_source','text':c['source_sentence']}]) for c in claims},
                            "citations": assess_citations(claims, evidence, nli), "retries": nli.retries}
                process("nli", nli_record)
            finally:
                nli.close()
        atomic_json(root / "gpu_telemetry.json", lifecycle.events)

    def correct(record,independent):
        rid = record["id"]
        claims = store.get(rid, "atomic")["claims"]
        nli = store.get(rid, "nli")
        if nli and any(value['verdict']=='CONTRADICTED' for value in nli.get('extraction_alignment',{}).values()):
            raise ValueError('Extraction source alignment conflict: record requires review; no hallucination-mitigation credit')
        return {c: branch(get_draft(record), claims, action_claims(record, c),
                          store.get(rid, f"critic_{c}")["judgments"] if c != "E1" else [],
                          independent, c, nli["claims"] if nli else None) for c in conditions}
    process('correction_decisions',lambda r:correct(r,[]))
    model_stage("evaluator", "independent", lambda r, client: evaluate_claims(client, get_draft(r), store.get(r["id"], "atomic")["claims"]))
    if 'secondary' in roles:
        model_stage('secondary','secondary_independent',lambda r,client:evaluate_claims(client,get_draft(r),store.get(r['id'],'atomic')['claims']))
    def score_correction(record):
        scored=correct(record,store.get(record['id'],'independent')['judgments'])
        decisions=store.get(record['id'],'correction_decisions')
        for condition,value in scored.items():
            if value['answer']!=decisions[condition]['answer'] or value['retained_claim_ids']!=decisions[condition]['retained_claim_ids']:
                raise ValueError('Independent labels changed correction decisions')
        return scored
    process("correction", score_correction)
    model_stage("evaluator", "answer_evaluation", lambda r, client: score_answers(client, get_draft(r),
                    {c: row["answer"] for c, row in store.get(r["id"], "correction").items()}))

    def assemble(record):
        rid = record["id"]
        draft_stage, atomic_stage = store.get(rid, "draft"), store.get(rid, "atomic")
        nli, corrections = store.get(rid, "nli"), store.get(rid, "correction")
        judgments = store.get(rid, "critic_E5") or store.get(rid, "critic_E4") or {"judgments": []}
        verdicts = {j["claim_id"]: j for j in judgments["judgments"]}
        independent = store.get(rid, "independent") or {"judgments": []}
        labels = {j["claim_id"]: j for j in independent["judgments"]}
        actions = {j["claim_id"]: j for j in (corrections or {}).get("E5", {}).get("ledger", [])}
        claims = [{**c, "critic": verdicts.get(c["claim_id"]), "independent": labels.get(c["claim_id"]),
                   "nli": nli["claims"].get(c["claim_id"]) if nli else None, "decision": actions.get(c["claim_id"])} for c in (atomic_stage or {}).get("claims", [])]
        for claim in claims:
            claim['extraction_alignment']=(nli or {}).get('extraction_alignment',{}).get(claim['claim_id'])
        errors = [e for e in store.errors(rid) if e.get("status") == "error"]
        span_result = None
        if record["dataset"] == "ragtruth" and claims:
            predicted = [(c["start"], c["end"]) for c in claims if (c["critic"] or {}).get("verdict") in {"UNSUPPORTED", "CONTRADICTED"}]
            span_result = span_metrics(record["original_response"], record["annotations"], predicted)
        return {"schema_version": "2.0", "id": rid, "dataset": record["dataset"], "source_id": record.get("source_id"),
                "question": record["question"], "status": "error" if rid in failed else "completed_with_verification_failures" if any((c["critic"] or {}).get("verdict") == "INVALID" or (c["independent"] or {}).get("verdict") == "INVALID" for c in claims) else "completed",
                "dataset_record": record, "draft": draft_stage["draft"] if draft_stage else None,
                "retrieval": store.get(rid, "retrieval"), "claims": claims, "conditions": corrections or {},
                "citations": nli["citations"] if nli else None, "answer_evaluation": store.get(rid, "answer_evaluation"),
                'secondary_evaluation':store.get(rid,'secondary_independent'),
                "span_metrics": span_result, "predicted_hallucination_spans": predicted if span_result else None,
                "errors": errors, "stage_events": [e for e in store.errors(rid) if "latency_seconds" in e],
                "model_configuration_hash": manifest["models_hash"]}
    # Result is a derived snapshot: errors may be repaired on resume, so do not checkpoint it as immutable inference.
    results = [assemble(r) for r in records]
    atomic_json(root / "result.json", results)
    atomic_json(root / "events.json", store.errors())
    from evaluation.run_summary import summarize_run
    summary = summarize_run(results)
    atomic_json(root / "summary.json", summary)
    from experiments.export_run import export_run
    export_run(root,results,summary)
    store.close()
    print(json.dumps(summary, indent=2), flush=True)
    return results


def run(config_path: Path, root: Path, resume=False, reuse: Path | None = None,reuse_drafts_only=False):
    state={'started':False}
    try:
        return _run(config_path,root,resume,reuse,_state=state,reuse_drafts_only=reuse_drafts_only)
    except Exception as exc:
        # Account for every planned record even when model construction fails between tasks.
        if state['started'] and (root/'manifest.json').exists():
            recovery=RunStore(root,resume=True)
            records=[]
            for identity in recovery.manifest['records']:
                rid=identity['id']
                recovery.event(rid,'run_abort',{'status':'error','error_type':type(exc).__name__,'error':str(exc)})
                draft=recovery.get(rid,'draft') or {}
                dataset=recovery.get(rid,'dataset') or {}
                records.append({**identity,'schema_version':'2.0','status':'error','question':dataset.get('question',''),
                                'dataset_record':dataset,'draft':draft.get('draft'),'retrieval':recovery.get(rid,'retrieval'),
                                'claims':(recovery.get(rid,'atomic') or {}).get('claims',[]),'conditions':recovery.get(rid,'correction') or {},
                                'errors':[e for e in recovery.errors(rid) if e.get('status')=='error']})
            atomic_json(root/'result.json',records)
            atomic_json(root/'events.json',recovery.errors())
            from evaluation.run_summary import summarize_run
            atomic_json(root/'summary.json',summarize_run(records))
            recovery.close()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/smoke-v2.yaml"))
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--reuse-run", type=Path)
    parser.add_argument('--reuse-drafts-only',action='store_true')
    args = parser.parse_args()
    run(args.config, args.run_dir, args.resume, args.reuse_run,args.reuse_drafts_only)


if __name__ == "__main__":
    main()
