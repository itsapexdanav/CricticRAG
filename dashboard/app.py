from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import sqlite3

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.exports import csv, jsonl, latex
from dashboard.loaders import find_runs, flatten_claims, load_run
from evaluation.human_annotations import agreement, export_template, import_annotations,compare_to_human
from evaluation.run_summary import summarize_run

st.set_page_config(page_title="CriticRAG Research Observatory", page_icon=":material/science:", layout="wide")


@st.cache_data(ttl=5)
def cached_run(path, signature):
    return load_run(path)


def table(rows):
    if rows:
        st.dataframe(pd.json_normalize(rows), hide_index=True)
    else:
        st.info("No saved observations available for this selection.")


def value(metric):
    if metric is None:
        return "N/A"
    return f"{metric:.1%}" if isinstance(metric, (float, int)) else metric


def overview():
    if manifest.get('phase')=='phase17-development':
        reliability_view()
        return
    if manifest.get('phase')=='phase16-development':
        ragtruth_view()
        return
    if manifest.get('phase')=='development':
        from dashboard.development import policy_comparison
        policy_comparison(records)
        return
    st.caption("Engineering smoke validation and historical automated estimates. Dataset results are reported separately.")
    if manifest.get("phase") == "historical":
        st.warning("Historical artifacts lack immutable draft identity and original claim populations. Fixed-denominator comparisons are unavailable.")
        from evaluation.aggregate import aggregate_records
        st.json(aggregate_records(records, [3, 5, 10]))
        return
    summary = summarize_run(records)
    for dataset, info in summary["datasets"].items():
        st.subheader(dataset.upper())
        with st.container(horizontal=True):
            st.metric("Records", info["records"], border=True)
            st.metric("Successful", info["successful_records"], border=True)
            st.metric("Partial", info["partial_records"], border=True)
            st.metric("Failed", info["failed_records"], border=True)
            st.metric("Claim evaluation coverage", value(info["claim_evaluation_coverage"]["value"]), border=True)
        comparisons = []
        for condition, result in info["conditions"].items():
            with st.container(border=True):
                st.markdown(f"**{condition}**")
                with st.container(horizontal=True):
                    for key, label in (("draft_unsupported_rate", "Draft unsupported"), ("final_unsupported_rate", "Final unsupported"),
                                       ("fixed_denominator_residual_rate", "Residual / original claims"), ("supported_retention", "Supported retention"),
                                       ("removal_precision", "Removal precision"), ("removal_recall", "Removal recall"), ("removal_f1", "Removal F1")):
                        estimate = result["metrics"].get(key, {}).get("micro", {}).get("value")
                        st.metric(label, value(estimate), help="Automated independent reference estimates; raw numerators and denominators are available below.", border=True)
                        if key == "fixed_denominator_residual_rate" and estimate is not None:
                            comparisons.append({"condition": condition, "Residual unsupported / original": estimate})
                st.caption(f"Abstention: {value(result['abstention_rate']['value'])}; branch coverage: {value(result['coverage']['value'])}; empty answers: {result['empty_answers']}")
                scoped=[row for row in records if row['dataset']==dataset and condition in row.get('conditions',{})]
                cited_pairs=[]
                cited_claims=0
                sufficient=0
                for row in scoped:
                    kept=set(row['conditions'][condition].get('atomic_retained_claim_ids',row['conditions'][condition].get('retained_claim_ids',[])))
                    citation_result=row.get('citations') or {}
                    cited_pairs.extend(pair for pair in citation_result.get('pairs',[]) if pair['claim_id'] in kept)
                    sufficient+=sum(bool(item.get('joint_nli')) and item['joint_nli']['verdict']=='SUPPORTED' for item in citation_result.get('joint',[]) if item['claim_id'] in kept)
                    cited_claims+=len(kept)
                supporting=sum(bool(pair.get('nli')) and pair['nli']['verdict']=='SUPPORTED' for pair in cited_pairs)
                completeness_scores=[row['answer_evaluation'][condition]['completeness'] for row in scoped if row.get('answer_evaluation') and condition in row['answer_evaluation']]
                with st.container(horizontal=True):
                    st.metric('Citation precision',value(supporting/len(cited_pairs) if cited_pairs else None),border=True,help='Cited-only NLI estimate; not human ground truth.')
                    st.metric('Citation completeness',value(sufficient/cited_claims if cited_claims else None),border=True)
                    st.metric('Answer completeness / 4',f"{sum(completeness_scores)/len(completeness_scores):.2f}" if completeness_scores else 'N/A',border=True,help='Blinded automated context rubric; inspect per-record task limitations.')
                    st.metric('Factual answer correctness','N/A',border=True,help='An independent factual reference or actual human review is required.')
        if comparisons:
            st.plotly_chart(px.bar(pd.DataFrame(comparisons), x="condition", y="Residual unsupported / original", color="condition", color_discrete_sequence=["#4275a5", "#268b78"]), key=f"overview_{dataset}")
        with st.expander("Definitions, denominators, confidence intervals and latency"):
            st.json(info)
        confidence=info['paired_fixed_denominator_difference'].get('ci95')
        st.caption(f"Paired residual difference, 95% interval: {confidence if confidence is not None else 'N/A'} · small-sample engineering estimate")
        st.caption("Answer correctness requires independent reference validation. Automated completeness/rubric scores and citation estimates are available per record; unavailable values remain N/A.")


def query_explorer():
    row = selected_record()
    if row is None:
        return
    st.subheader(row["question"] or row["id"])
    st.caption(f"{row['dataset'].upper()} · {row['id']} · {row['status']}")
    with st.expander("Original response / immutable draft", expanded=True):
        st.write((row.get("draft") or {}).get("text", row.get("draft_answer", "N/A")))
        st.caption(f"Draft hash: {(row.get('draft') or {}).get('text_hash', 'Unavailable in historical data')}")
    branches = row.get("conditions", {})
    columns = st.columns(max(1, min(3, len(branches))))
    for i, (condition, result) in enumerate(branches.items()):
        with columns[i % len(columns)]:
            with st.container(border=True):
                st.markdown(f"**{condition}**")
                st.write(result.get("answer", "N/A"))
                st.json(result.get("metrics", {}), expanded=False)
    st.markdown("**Saved stage timings and answer rubric**")
    table(row.get("stage_events", []))
    st.json(row.get("answer_evaluation") or {"status": "N/A"}, expanded=False)
    st.markdown('**Original claim decisions**')
    for claim in row.get('claims',[]):
        action=(claim.get('decision') or {}).get('action','original')
        verdict=(claim.get('critic') or {}).get('verdict',claim.get('verdict','N/A'))
        color={'retained':'green','removed':'red','withheld':'orange'}.get(action,'blue')
        st.markdown(f":{color}[{action.upper()} · {verdict}] {claim['text']}")
    if row.get("errors"):
        st.error("This record has recorded failures. Inspect Error Analysis.")


def evidence_view():
    row = selected_record()
    if row is None:
        return
    if row["dataset"] == "ragtruth":
        st.markdown("**Original RAGTruth source context**")
        st.json(row.get("dataset_record", {}).get("source_context"))
        st.markdown("**Human hallucination annotations on original response**")
        table(row.get("dataset_record", {}).get("annotations", []))
        st.json({"predicted_spans": row.get("predicted_hallucination_spans"), "metrics": row.get("span_metrics")})
    else:
        docs = (row.get("retrieval") or {}).get("documents", [])
        table([{k: v for k, v in doc.items() if k != "text"} for doc in docs])
        for doc in docs:
            with st.expander(f"{doc['chunk_id']} · rank {doc.get('rank', 'N/A')} · supplied: {doc.get('supplied_to_generator', 'N/A')}"):
                st.write(doc["text"])
        if not docs:
            st.info("Full retrieved passages are unavailable in this saved artifact.")
        st.json((row.get("retrieval") or {}).get("metrics", {}), expanded=False)


def claims_view():
    rows = flatten_claims(records)
    verdict = st.selectbox("Verification verdict", ["All", "SUPPORTED", "UNSUPPORTED", "CONTRADICTED", "UNCERTAIN", "INVALID"])
    if verdict != "All":
        rows = [r for r in rows if r["critic"] == verdict]
    table(rows)
    row = selected_record()
    if row:
        for claim in row.get("claims", []):
            with st.expander(f"{claim['claim_id']} · {(claim.get('decision') or {}).get('action', 'N/A')} · {claim['text']}"):
                st.json(claim)
        st.caption("Retained, removed and withheld dispositions remain visible; UNCERTAIN/INVALID are never silently converted to unsupported labels.")


def citations_view():
    row = selected_record()
    if row:
        result = row.get("citations")
        if not result:
            st.info("Semantic citation results are N/A for this saved record.")
        else:
            with st.container(horizontal=True):
                for key, label in (("precision", "Citation precision"), ("completeness", "Citation completeness"), ("invalid_rate", "Invalid references"), ("coverage", "Citation coverage")):
                    st.metric(label, value(result[key]["value"]), border=True)
            st.caption(result["reference"])
            table(result["pairs"])
            with st.expander("Joint cited evidence and denominators"):
                st.json(result)


def models_view():
    if manifest.get('phase')=='phase16-development':
        from dashboard.phase16 import read
        st.json(read('results/development/phase16/capability-summary-v2.json',{}))
    metadata = manifest.get("models", {})
    table([{"role": role, "model": item.get("tag", item.get("repo")), "digest_or_revision": item.get("digest", item.get("revision")),
            "quantization": item.get("details", {}).get("quantization_level"), "family": item.get("details", {}).get("family")} for role, item in metadata.items()])
    reports = []
    for path in Path("results/qualification").glob("*.json"):
        report = json.loads(path.read_text(encoding="utf-8"))
        reports.append({"file": str(path), "role": report.get("role"), "passed": report.get("passed"), "error": report.get("error"),
                        "task_checks": report.get("checks"), "latency_seconds": [r["latency_seconds"] for r in report.get("responses", [])],
                        "tokens_per_second": [r["tokens_per_second"] for r in report.get("responses", [])],
                        "peak_vram_bytes": max((e["peak_device_used_bytes"] for e in report.get("lifecycle", [])), default=None)})
    table(reports)
    expanded=[]
    for saved in Path('results/development/phase15').glob('qualification-*/qualification.json'):
        item=json.loads(saved.read_text(encoding='utf-8'))
        expanded.append({'file':str(saved),'role':item.get('role'),'correct':item.get('passed'),
            'total':item.get('total'),'invalid':item.get('invalid'),'basic_capability_passed':item.get('basic_capability_passed'),
            'failed_cases':[r['name'] for r in item.get('cases',[]) if not r.get('passed')]})
    if expanded:
        st.markdown('**Expanded Phase 1.5 qualification, including failed and interrupted attempts**')
        table(expanded)
    st.caption("Passing a few deterministic fixtures does not establish domain accuracy. Failed qualification attempts remain visible.")


def ablations_view():
    rows = [{"record_id": r["id"], "dataset": r["dataset"], "condition": condition, **branch.get("metrics", {})}
            for r in records for condition, branch in r.get("conditions", {}).items()]
    table(rows)
    st.caption("Only executed conditions appear. E2/E3 use historical sentence extraction, E4 atomic extraction, E5 NLI assistance; E6 must explicitly record expanded evidence.")


def errors_view():
    failures = [{"record_id": r["id"], **error} for r in records for error in r.get("errors", [])]
    table(failures)
    table([r for r in flatten_claims(records) if r["critic"] in {"INVALID", "UNCERTAIN"} or r["independent"] == "INVALID"])
    table([{"record_id": r["id"], "condition": c, "abstained": b.get("abstained"), "empty": not b.get("answer", "").strip(),
            "incorrect_supported_removal": b.get("metrics", {}).get("incorrect_supported_removal"),
            "residual_unsupported": b.get("metrics", {}).get("residual_unsupported")} for r in records for c, b in r.get("conditions", {}).items()])


def gpu_view():
    st.info("Historical recorded telemetry. This page does not poll live devices or launch inference.")
    table([{k: v for k, v in row.items() if k != "samples"} for row in telemetry])
    samples = [{"stage": stage["stage"], **sample} for stage in telemetry for sample in stage.get("samples", [])]
    if samples:
        frame = pd.DataFrame(samples)
        st.plotly_chart(px.line(frame, x="timestamp", y="used_bytes", color="stage", labels={"used_bytes": "Device VRAM used (bytes)"}))
        st.plotly_chart(px.line(frame, x="timestamp", y="gpu_utilization_percent", color="stage"))
    st.json(manifest.get("hardware", {"status": "N/A"}), expanded=False)
    if st.button('Refresh local controller health'):
        import httpx,os
        token=os.getenv('CRITICRAG_WORKER_TOKEN')
        if not token:
            st.info('N/A: no authenticated local controller is configured.')
        else:
            try:
                response=httpx.get('http://127.0.0.1:8765/health',headers={'Authorization':'Bearer '+token},timeout=2)
                response.raise_for_status()
                st.caption('Live loopback controller snapshot · '+datetime.now(timezone.utc).isoformat())
                st.json(response.json())
            except httpx.HTTPError:
                st.info('N/A: the local controller is unavailable. No service was started.')


def human_view():
    st.caption("Human judgments remain pending until actual annotators supply them. Templates omit model verdicts and actions.")
    template = export_template(records)
    st.download_button("Download blinded annotation template", jsonl(template), file_name="annotation-template.jsonl", mime="application/jsonl")
    uploaded = st.file_uploader("Import completed human annotations", type=["jsonl", "json"])
    if uploaded:
        try:
            text = uploaded.getvalue().decode("utf-8-sig")
            rows = json.loads(text) if uploaded.name.endswith(".json") else [json.loads(line) for line in text.splitlines() if line.strip()]
            labels = import_annotations(rows, template)
            table(labels)
            annotators = sorted({r["annotator"] for r in labels})
            if len(annotators) >= 2:
                first, second = annotators[:2]
                st.json(agreement({r["item_id"]: r["verdict"] for r in labels if r["annotator"] == first},
                                  {r["item_id"]: r["verdict"] for r in labels if r["annotator"] == second}))
                disagreements=agreement({r['item_id']:r['verdict'] for r in labels if r['annotator']==first},
                                        {r['item_id']:r['verdict'] for r in labels if r['annotator']==second})['disagreements']
                st.download_button('Download adjudication template',jsonl([row for row in template if row['item_id'] in disagreements]),file_name='adjudication-template.jsonl')
            reference=st.selectbox('Reference annotator / adjudicator',annotators)
            human={row['item_id']:row['verdict'] for row in labels if row['annotator']==reference}
            lookup={(row['record_id'],row['claim_id']):row['item_id'] for row in template}
            for role in ['critic','independent']:
                automated={lookup[(record['id'],claim['claim_id'])]:(claim.get(role) or {}).get('verdict') for record in records for claim in record.get('claims',[]) if (record['id'],claim['claim_id']) in lookup}
                comparison=compare_to_human(human,automated)
                st.markdown('**'+('Critic' if role=='critic' else 'Independent evaluator')+' versus human reference**')
                st.json(comparison)
                if comparison['evaluable']:
                    matrix=comparison['confusion']
                    st.plotly_chart(px.imshow([[matrix['tn'],matrix['fp']],[matrix['fn'],matrix['tp']]],x=['Predicted supported','Predicted unsupported/conflicting'],y=['Human supported','Human unsupported/conflicting'],text_auto=True,color_continuous_scale='Blues'),key=f'human_{role}')
            st.download_button("Download validated annotations", jsonl(labels), file_name="validated-annotations.jsonl")
            if st.button('Save validated human annotations'):
                import uuid
                target=Path('results/human_annotations')/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:8]+'.jsonl')
                target.parent.mkdir(parents=True,exist_ok=True)
                with target.open('x',encoding='utf-8') as sink:
                    sink.write(jsonl(labels))
                st.success(f'Actual supplied annotations saved: {target}')
        except (ValueError, KeyError) as exc:
            st.error(f"Annotation validation failed: {exc}")
    else:
        st.metric("Human annotation coverage", "N/A", help="No actual human annotation file has been imported.")
    with st.expander("Human review guidance"):
        st.markdown("Judge each atomic proposition against the exact supplied passages. Missing information differs from contradiction. Preserve uncertainty. Review extraction completeness and qualifiers; assess citation support separately. Score answer completeness against the task and source, without giving an abstention automatic credit. Two annotators work independently before adjudicating disagreements.")


def export_view():
    claims = flatten_claims(records)
    st.download_button("Query results · JSON", json.dumps(records, indent=2, ensure_ascii=False), file_name="query-results.json", mime="application/json")
    st.download_button("Query results · JSONL", jsonl(records), file_name="query-results.jsonl")
    st.download_button("Query results · CSV", csv(records), file_name="query-results.csv", mime="text/csv")
    st.download_button("Claims · CSV", csv(claims), file_name="claims.csv", mime="text/csv")
    st.download_button("Claims · LaTeX", latex(claims), file_name="claims.tex")
    st.download_button("Experiment metadata", json.dumps(manifest, indent=2, ensure_ascii=False), file_name="manifest.json")
    st.caption("Exports preserve missing values. Statistical conclusions require the approved pilot/final protocol and human validation.")


def policy_view():
    if manifest.get('phase')=='phase17-development':
        reliability_view()
        return
    if manifest.get('phase')=='phase16-development':
        ragtruth_view()
        return
    from dashboard.development import policy_comparison
    policy_comparison(records)


def disagreement_view():
    if manifest.get('phase')=='phase17-development':
        reliability_view()
        return
    if manifest.get('phase')=='phase16-development':
        ragtruth_view()
        return
    from dashboard.development import disagreements
    disagreements(records)


def localization_view():
    if manifest.get('phase')=='phase17-development':
        reliability_view()
        return
    if manifest.get('phase')=='phase16-development':
        ragtruth_view()
        return
    from dashboard.development import localization
    localization(records)


def selected_record():
    if not records:
        st.info("No records match the current filters.")
        return None
    return next((r for r in records if r["id"] == record_id), records[0])


def ragtruth_view():
    if manifest.get('phase')=='phase17-development':
        reliability_view()
        return
    from dashboard.phase16 import render
    render(records,path,manifest)

def reliability_view():
    from dashboard.phase17 import render
    render(records,path,manifest)

runs = find_runs()
with st.sidebar:
    st.markdown("### CriticRAG\nResearch Observatory")
    phase = st.selectbox("Experiment phase", ["All"] + sorted({r["phase"] for r in runs}))
    available = [r for r in runs if phase == "All" or r["phase"] == phase]
    preferred=next((i for i,r in enumerate(available) if r['run_id']=='phase17-comparison-v1'),next((i for i,r in enumerate(available) if r['run_id']=='phase16-comparison-v1'),0))
    selected = st.selectbox("Saved experiment run", available,index=preferred, format_func=lambda r: f"{r['phase']} / {r['run_id']}") if available else None
if selected is None:
    st.title("CriticRAG Research Observatory")
    st.info("No saved runs yet. Completed and interrupted runs will appear here after their manifests are persisted.")
    st.stop()
try:
    path = Path(selected["path"])
    signature = (path.stat().st_mtime_ns, datetime.now(timezone.utc).timestamp() // 5)
    manifest, all_records, telemetry = cached_run(str(path), signature)
except (OSError, ValueError, sqlite3.Error) as exc:
    st.error(f"Cannot read saved artifact: {exc}")
    st.stop()
with st.sidebar:
    dataset = st.selectbox("Dataset", ["All"] + sorted({r["dataset"] for r in all_records}))
    records = [r for r in all_records if dataset == "All" or r["dataset"] == dataset]
    record_id = st.selectbox("Query / response ID", [r["id"] for r in records]) if records else None
    st.caption("Saved results only · no automatic inference")
navigation = st.navigation({
    'RAGTruth Phase 1.7': [st.Page(reliability_view,title='Scientific Reliability',icon=':material/biotech:')],
    'RAGTruth Phase 1.6': [st.Page(ragtruth_view,title='RAGTruth Development',icon=':material/science:')],
    'Development': [st.Page(policy_view,title='Policy Comparisons',icon=':material/compare_arrows:'),
                    st.Page(disagreement_view,title='Verification Disagreements',icon=':material/rule:'),
                    st.Page(localization_view,title='Hallucination Localization',icon=':material/highlight:')],
    "Research": [st.Page(overview, title="Research Overview", icon=":material/monitoring:"),
                 st.Page(query_explorer, title="Query Explorer", icon=":material/manage_search:"),
                 st.Page(evidence_view, title="Retrieved Documents and Evidence", icon=":material/library_books:"),
                 st.Page(claims_view, title="Claim-Level Analysis", icon=":material/fact_check:"),
                 st.Page(citations_view, title="Citation Analysis", icon=":material/format_quote:")],
    "Validation": [st.Page(models_view, title="Model Comparison", icon=":material/model_training:"),
                   st.Page(ablations_view, title="Ablation Studies", icon=":material/compare_arrows:"),
                   st.Page(errors_view, title="Error Analysis", icon=":material/error_outline:"),
                   st.Page(gpu_view, title="GPU Monitoring", icon=":material/memory:"),
                   st.Page(human_view, title="Human Evaluation", icon=":material/groups:")],
    "Export": [st.Page(export_view, title="Research Export", icon=":material/download:")],
})
st.title(navigation.title)
st.caption(f"{manifest['run_id']} · {manifest['phase']} · unavailable observations are N/A")
navigation.run()
