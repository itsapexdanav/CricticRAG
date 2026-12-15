from __future__ import annotations

import json
from pathlib import Path
import xml.etree.ElementTree as ET

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "results" / "finalization"
RAGTRUTH_CSV = FINAL / "ragtruth-results.csv"
AGGREFact_CSV = FINAL / "aggrefact-results.csv"
PHASE17_CSV = ROOT / "results" / "development" / "phase17" / "comparison-v1" / "policy-metrics.csv"
PHASE16_CSV = ROOT / "results" / "development" / "phase16" / "comparison-v1" / "policy-metrics.csv"

METHOD_ORDER = ["E1", "E11", "E12", "E12-source", "E13", "E14", "E16", "E4", "E5", "E8", "E9", "MiniCheck", "MiniCheck-adapted"]
METHOD_NAMES = {
    "E1": "E1 · no correction",
    "E4": "E4 · critic only",
    "E5": "E5 · critic + NLI gate",
    "E8": "E8 · ordinary Qwen verifier",
    "E9": "E9 · structured Qwen verifier",
    "E11": "E11 · development control",
    "E12": "E12 · selective correction",
    "E12-source": "E12-source · source protection",
    "E13": "E13 · evidence ordering",
    "E14": "E14 · localization alignment",
    "E16": "E16 · MiniCheck T5 policy",
    "MiniCheck": "MiniCheck · grounding baseline",
    "MiniCheck-adapted": "MiniCheck · development adaptation",
}
RAGTRUTH_FINAL_INTERVALS = {
    "E8": {"retention": "84.55%–90.30%", "removal F1": "27.78%–45.75%", "human character F1": "16.34%–37.62%"},
    "E9": {"retention": "91.96%–95.94%", "removal F1": "35.66%–58.27%", "human character F1": "20.63%–45.99%"},
    "MiniCheck": {"retention": "67.48%–78.42%", "removal F1": "18.72%–31.10%", "human character F1": "10.09%–22.74%"},
}
AGGREFact_TEST_INTERVALS = {
    "E8": "49.68%–61.46%",
    "E9": "45.97%–57.00%",
    "MiniCheck": "73.97%–83.22%",
}

st.set_page_config(
    page_title="CriticRAG | Research dashboard",
    page_icon=":material/analytics:",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner=False)
def read_csv_cached(path: str, modified_ns: int) -> pd.DataFrame:
    del modified_ns
    return pd.read_csv(path)


@st.cache_data(show_spinner=False)
def read_json_cached(path: str, modified_ns: int) -> dict:
    del modified_ns
    with open(path, encoding="utf-8") as source:
        return json.load(source)


def load_csv(path: Path) -> pd.DataFrame:
    return read_csv_cached(str(path), path.stat().st_mtime_ns)


def load_json(path: Path, fallback: dict | None = None) -> dict:
    if not path.exists():
        return fallback or {}
    return read_json_cached(str(path), path.stat().st_mtime_ns)


def display_pct(value: object) -> str:
    if value is None or pd.isna(value):
        return "N/A"
    return f"{float(value):.1%}"


def display_count(value: object) -> str:
    if value is None or pd.isna(value):
        return "N/A"
    return f"{int(float(value)):,}"


def ordered_methods(frame: pd.DataFrame, column: str = "method") -> pd.DataFrame:
    frame = frame.copy()
    order = {method: index for index, method in enumerate(METHOD_ORDER)}
    frame["_method_order"] = frame[column].map(order).fillna(len(order))
    return frame.sort_values(["_method_order", column]).drop(columns="_method_order")


def method_choices(frame: pd.DataFrame, column: str = "method") -> list[str]:
    present = frame[column].dropna().astype(str).unique().tolist()
    known = [method for method in METHOD_ORDER if method in present]
    return known + sorted(method for method in present if method not in known)


def normalize_correction(frame: pd.DataFrame, method_col: str, records_col: str, claims_col: str | None = None) -> pd.DataFrame:
    """Give legacy and final result summaries a common set of column names."""
    data = frame.copy().rename(
        columns={
            method_col: "method",
            records_col: "records",
            "supported_retention": "retention",
            "removal_precision_evaluable": "removal_precision",
            "removal_recall_evaluable": "removal_recall",
            "removal_f1_evaluable": "removal_f1",
            "fixed_denominator_residual_rate": "residual_rate",
            "baseline_unsupported_rate": "baseline_bad_rate",
            "final_unsupported_rate": "final_bad_rate",
            "evaluation_coverage": "reference_coverage",
            "character_f1": "character_f1",
            "human_response_f1": "response_f1",
            "human_IoU_0.5_f1": "iou_f1",
        }
    )
    if claims_col and claims_col in data:
        data["claims"] = pd.to_numeric(data[claims_col], errors="coerce")
    elif "claims" not in data:
        counts = [column for column in ["tp", "fp", "fn", "tn"] if column in data]
        data["claims"] = data[counts].apply(pd.to_numeric, errors="coerce").fillna(0).sum(axis=1)
    if "supported_loss" not in data and "retention" in data:
        data["supported_loss"] = 1 - pd.to_numeric(data["retention"], errors="coerce")
    return data


def get_correction_source(source: str, group: str) -> tuple[pd.DataFrame, str]:
    if source == "Final RAGTruth · held-out":
        frame = load_csv(RAGTRUTH_CSV)
        frame = frame[(frame.population == "final") & (frame.task == group)]
        return normalize_correction(frame, "method", "records", "claims"), "Held-out test · official test split · automated correction reference"
    if source == "RAGTruth · pilot":
        frame = load_csv(RAGTRUTH_CSV)
        frame = frame[(frame.population == "pilot") & (frame.task == group)]
        return normalize_correction(frame, "method", "records", "claims"), "Pilot · official train split · automated correction reference"
    if source == "Phase 1.7 · development":
        frame = load_csv(PHASE17_CSV)
        frame = frame[frame.group == group]
        frame = frame.rename(columns={"policy": "method", "planned": "records", "evaluation_coverage": "reference_coverage"})
        frame["claims"] = frame[["tp", "fp", "fn", "tn"]].fillna(0).sum(axis=1)
        return normalize_correction(frame, "method", "records"), "20 fixed development source groups · unvalidated Gemma3 automated reference"
    if source == "Phase 1.6 · development controls":
        frame = load_csv(PHASE16_CSV)
        frame = frame[frame.group == group]
        frame = frame.rename(columns={"policy": "method", "coverage": "records"})
        frame["claims"] = frame[["tp", "fp", "fn", "tn"]].fillna(0).sum(axis=1)
        return normalize_correction(frame, "method", "records"), "20 fixed development source groups · historical control comparison"

    version, dataset = source.split(" · ")
    compare = "comparison-v1" if "v1" in version else "comparison-v2"
    result_file = ROOT / "results" / "development" / "phase15" / compare / dataset.lower() / "policy-metrics.csv"
    frame = load_csv(result_file)
    frame = frame.rename(columns={"condition": "method", "residual_original_rate": "residual_rate"})
    frame["records"] = 5
    frame["claims"] = frame[["tp", "fp", "fn", "tn"]].fillna(0).sum(axis=1)
    tp = pd.to_numeric(frame["tp"], errors="coerce").fillna(0)
    fp = pd.to_numeric(frame["fp"], errors="coerce").fillna(0)
    fn = pd.to_numeric(frame["fn"], errors="coerce").fillna(0)
    frame["removal_precision_evaluable"] = (tp / (tp + fp)).where((tp + fp) > 0)
    frame["removal_recall_evaluable"] = (tp / (tp + fn)).where((tp + fn) > 0)
    precision = frame["removal_precision_evaluable"]
    recall = frame["removal_recall_evaluable"]
    frame["removal_f1_evaluable"] = (2 * precision * recall / (precision + recall)).where((precision + recall) > 0, 0)
    frame["reference_coverage"] = 1.0
    return normalize_correction(frame, "method", "records"), "Phase 1.5 engineering smoke · five records · historical automated estimate"


def correction_table(frame: pd.DataFrame) -> pd.DataFrame:
    columns = [
        "method", "records", "claims", "tp", "fp", "fn", "tn", "retention", "supported_loss",
        "removal_precision", "removal_recall", "removal_f1", "baseline_bad_rate", "final_bad_rate",
        "residual_rate", "reference_coverage", "abstention",
    ]
    available = [column for column in columns if column in frame]
    view = ordered_methods(frame[available])
    view["method"] = view["method"].astype(str).map(lambda key: METHOD_NAMES.get(key, key))
    view = view.rename(
        columns={
            "method": "Method", "records": "Records", "claims": "Propositions",
            "tp": "Unsupported removed", "fp": "Supported removed", "fn": "Unsupported retained",
            "tn": "Supported retained", "retention": "Supported retention",
            "supported_loss": "Supported loss",
            "removal_precision": "Removal precision", "removal_recall": "Removal recall",
            "removal_f1": "Removal F1", "residual_rate": "Residual / original",
            "baseline_bad_rate": "Original unsupported rate", "final_bad_rate": "Final unsupported rate",
            "reference_coverage": "Reference coverage", "abstention": "Abstention",
        }
    )
    for column in ["Supported retention", "Supported loss", "Removal precision", "Removal recall", "Removal F1", "Original unsupported rate", "Final unsupported rate", "Residual / original", "Reference coverage", "Abstention"]:
        if column in view:
            view[column] = view[column].map(display_pct)
    for column in ["Records", "Propositions", "Unsupported removed", "Supported removed", "Unsupported retained", "Supported retained"]:
        if column in view:
            view[column] = view[column].map(display_count)
    return view


def download_csv(frame: pd.DataFrame, filename: str, label: str = "Download filtered CSV") -> None:
    st.download_button(label, frame.to_csv(index=False).encode("utf-8"), filename, "text/csv")


def overview_page() -> None:
    st.title("CriticRAG research dashboard")
    st.caption("Evidence-grounded claim verification · preservation and mitigation · exploratory evaluation")
    st.info(
        "This dashboard brings together controlled development, RAGTruth pilot and held-out results, "
        "human-span localization, and direct claim verification on LLM-AggreFact. Select a section in the sidebar to filter and inspect saved results."
    )

    rag = load_csv(RAGTRUTH_CSV)
    agg = load_csv(AGGREFact_CSV)
    final = rag[(rag.population == "final") & (rag.task == "All")].set_index("method")
    e8, e9, mini = final.loc["E8"], final.loc["E9"], final.loc["MiniCheck"]
    e9_ret_delta = (e9.supported_retention - e8.supported_retention) * 100
    e9_f1_delta = (e9.removal_f1_evaluable - e8.removal_f1_evaluable) * 100
    agg_test = agg[agg.population == "test"].set_index("method")

    with st.container(horizontal=True):
        st.metric("RAGTruth held-out", "100 responses", "100 source groups", border=True)
        st.metric("Propositions", "862", "856 automated references available", border=True)
        st.metric("E9 vs E8 · supported retention", f"+{e9_ret_delta:.2f} pp", border=True)
        st.metric("AggreFact test · MiniCheck accuracy", display_pct(agg_test.loc["MiniCheck", "accuracy_full"]), "300 claims", border=True)

    st.subheader("Final RAGTruth held-out comparison")
    summary = final.reset_index()[["method", "supported_retention", "removal_f1_evaluable", "fixed_denominator_residual_rate", "character_f1"]]
    summary = summary[summary.method.isin(["E1", "E8", "E9", "MiniCheck"])].copy()
    summary["method"] = summary.method.map(lambda key: METHOD_NAMES.get(key, key))
    for column in ["supported_retention", "removal_f1_evaluable", "fixed_denominator_residual_rate", "character_f1"]:
        summary[column] = summary[column].map(display_pct)
    summary = summary.rename(
        columns={"method": "Method", "supported_retention": "Supported retention", "removal_f1_evaluable": "Removal F1*", "fixed_denominator_residual_rate": "Residual / original", "character_f1": "Original-human character F1†"}
    )
    st.dataframe(summary, hide_index=True, width="stretch")
    st.caption(
        f"On this sample E9 is +{e9_f1_delta:.2f} percentage points in evaluable removal F1 over E8. "
        "MiniCheck has the lowest residual rate but also substantially lower supported retention. "
        "* Correction scores use an unvalidated automated reference. † Detection/localization on original human spans."
    )

    left, right = st.columns(2)
    with left:
        st.subheader("Research status")
        st.write("**Outcome:** exploratory results complete; scientific readiness remains unmet.")
        st.write("**Primary correction method:** E8, frozen before held-out outcomes.")
        st.write("**Competing method:** E9, a structured preservation/localization comparison.")
        st.write("**Human validation:** original benchmark spans are available; new claim and answer adjudication is pending.")
    with right:
        st.subheader("How to read the dashboard")
        st.write("1. Compare preservation and removal together.")
        st.write("2. Select populations, tasks, methods, and metrics to inspect subgroup results.")
        st.write("3. Keep original-human detection separate from automated correction estimates.")
        st.write("4. Use the reliability and provenance section for limitations and execution evidence.")


def ragtruth_page() -> None:
    st.title("RAGTruth correction results")
    st.caption("Compare preservation, removal performance, residual unsupported content, and coverage across populations and tasks.")

    sources = [
        "Final RAGTruth · held-out", "RAGTruth · pilot", "Phase 1.7 · development",
        "Phase 1.6 · development controls", "Phase 1.5 v2 · RAGTruth", "Phase 1.5 v1 · RAGTruth",
        "Phase 1.5 v2 · FiQA", "Phase 1.5 v1 · FiQA",
    ]
    source = st.selectbox("Study population", sources, key="correction_source")
    if source == "Phase 1.7 · development":
        available_groups = sorted(load_csv(PHASE17_CSV).group.unique(), key=lambda x: (x != "All", str(x)))
        group = st.selectbox("Task / subgroup", available_groups, key="phase17_group")
    elif source == "Phase 1.6 · development controls":
        available_groups = sorted(load_csv(PHASE16_CSV).group.unique(), key=lambda x: (x != "All", str(x)))
        group = st.selectbox("Task / subgroup", available_groups, key="phase16_group")
    elif source.startswith("Phase 1.5"):
        group = "All records"
    else:
        frame = load_csv(RAGTRUTH_CSV)
        population = "final" if "held-out" in source else "pilot"
        available_groups = sorted(frame.loc[frame.population == population, "task"].unique(), key=lambda x: (x != "All", str(x)))
        group = st.selectbox("Task / subgroup", available_groups, key="ragtruth_group")

    try:
        frame, provenance = get_correction_source(source, group)
    except (OSError, ValueError, KeyError, pd.errors.ParserError) as exc:
        st.error(f"Could not load this result set: {exc}")
        return
    if frame.empty:
        st.warning("No saved result rows are available for this selection.")
        return

    st.caption(provenance)
    method_options = method_choices(frame)
    selected_methods = st.multiselect("Methods", method_options, default=method_options, format_func=lambda m: METHOD_NAMES.get(m, m))
    selected = frame[frame.method.astype(str).isin(selected_methods)].copy()
    if selected.empty:
        st.info("Select at least one method to display results.")
        return

    totals_claims = int(pd.to_numeric(selected.get("claims", 0), errors="coerce").max())
    totals_records = int(pd.to_numeric(selected.get("records", 0), errors="coerce").max())
    ref_coverage = selected.get("reference_coverage", pd.Series(dtype=float)).dropna()
    with st.container(horizontal=True):
        st.metric("Records / groups", display_count(totals_records), border=True)
        st.metric("Propositions", display_count(totals_claims), border=True)
        st.metric("Methods shown", str(len(selected)), border=True)
        st.metric("Reference coverage", display_pct(ref_coverage.min()) if not ref_coverage.empty else "Not reported", border=True)

    chart_col, metric_col = st.columns([3, 1])
    with metric_col:
        x_metric = st.selectbox("Horizontal axis", ["retention", "removal_precision", "removal_recall", "removal_f1", "residual_rate"], index=0, format_func=lambda x: {
            "retention": "Supported retention", "removal_precision": "Removal precision", "removal_recall": "Removal recall", "removal_f1": "Removal F1", "residual_rate": "Residual / original"
        }[x])
        y_metric = st.selectbox("Vertical axis", ["removal_f1", "residual_rate", "retention", "removal_precision", "removal_recall"], index=0, format_func=lambda x: {
            "retention": "Supported retention", "removal_precision": "Removal precision", "removal_recall": "Removal recall", "removal_f1": "Removal F1", "residual_rate": "Residual / original"
        }[x])
    with chart_col:
        plot = selected.dropna(subset=[x_metric, y_metric]).copy()
        if len(plot):
            plot["method_label"] = plot.method.astype(str).map(lambda m: METHOD_NAMES.get(m, m))
            fig = px.scatter(
                plot, x=x_metric, y=y_metric, color="method_label", text="method",
                hover_data={"tp": True, "fp": True, "fn": True, "tn": True, x_metric: ":.1%", y_metric: ":.1%"},
                labels={x_metric: x_metric.replace("_", " ").title(), y_metric: y_metric.replace("_", " ").title(), "method_label": "Method"},
                color_discrete_sequence=px.colors.qualitative.Safe,
            )
            fig.update_traces(marker={"size": 15}, textposition="top center")
            fig.update_layout(height=420, margin={"l": 12, "r": 12, "t": 20, "b": 20}, xaxis_tickformat=".0%", yaxis_tickformat=".0%")
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("The selected metric is not available for this study population.")

    st.subheader("Correction metrics")
    st.dataframe(correction_table(selected), hide_index=True, width="stretch")
    download_csv(selected, "criticrag-correction-results.csv")
    if source == "Final RAGTruth · held-out" and group == "All":
        with st.expander("Grouped bootstrap 95% intervals · held-out population"):
            intervals = pd.DataFrame.from_dict(RAGTRUTH_FINAL_INTERVALS, orient="index").rename_axis("Method").reset_index()
            intervals["Method"] = intervals.Method.map(lambda key: METHOD_NAMES.get(key, key))
            st.dataframe(intervals, hide_index=True, width="stretch")
            st.caption("2,000 source-group bootstrap replicates; seed 20261207. Descriptive intervals do not establish general superiority.")
    with st.expander("Metric definitions and interpretation"):
        st.markdown(
            "- **Supported retention** = supported propositions retained / evaluable supported propositions. "
            "- **Removal precision / recall / F1** evaluate removal of propositions labelled unsupported or contradicted. "
            "- **Residual / original** uses the fixed original evaluable population denominator. "
            "- **TP / FP / FN / TN** = unsupported removed / supported removed / unsupported retained / supported retained."
        )
        st.warning("Correction reference labels are automated and not independently human-adjudicated. Unknown labels are excluded from evaluable rates and shown through reference coverage.")


def localization_page() -> None:
    st.title("Original-response detection and localization")
    st.caption("RAGTruth human spans are used here to score model predictions on the original responses only.")
    frame = load_csv(RAGTRUTH_CSV)
    population = st.selectbox("Population", ["final", "pilot"], format_func=lambda x: "Held-out test · 100 responses" if x == "final" else "Pilot · 15 responses")
    available_tasks = sorted(frame.loc[frame.population == population, "task"].unique(), key=lambda x: (x != "All", str(x)))
    task = st.selectbox("Task / subgroup", available_tasks)
    data = frame[(frame.population == population) & (frame.task == task)].copy()
    data = data[data.method.isin(["E8", "E9", "MiniCheck"])]
    metric_names = {
        "human_response_f1": "Response-level F1",
        "character_f1": "Character-level F1",
        "exact_span_f1": "Exact-span F1",
        "human_IoU_0.5_f1": "Span F1 at IoU 0.5",
        "clean_false_positive_rate": "Clean-response false-positive rate",
    }
    metric = st.selectbox("Metric", list(metric_names), format_func=lambda x: metric_names[x])
    plot = data[["method", metric]].dropna().copy()
    plot["method"] = plot.method.map(lambda key: METHOD_NAMES.get(key, key))
    if not plot.empty:
        plot[metric] = plot[metric] * 100
        fig = px.bar(plot, x="method", y=metric, color="method", text=plot[metric].map(lambda v: f"{v:.1f}%"), labels={"method": "Method", metric: metric_names[metric]}, color_discrete_sequence=px.colors.qualitative.Safe)
        fig.update_layout(height=400, showlegend=False, yaxis_title=metric_names[metric], margin={"l": 12, "r": 12, "t": 20, "b": 20})
        st.plotly_chart(fig, width="stretch")
    table = data[["method", "human_response_precision", "human_response_recall", "human_response_f1", "character_precision", "character_recall", "character_f1", "exact_span_f1", "human_IoU_0.5_f1", "clean_false_positive_rate"]].copy()
    table["method"] = table.method.map(lambda key: METHOD_NAMES.get(key, key))
    table = table.rename(columns={"method": "Method", "human_response_precision": "Response precision", "human_response_recall": "Response recall", "human_response_f1": "Response F1", "character_precision": "Character precision", "character_recall": "Character recall", "character_f1": "Character F1", "exact_span_f1": "Exact-span F1", "human_IoU_0.5_f1": "IoU 0.5 F1", "clean_false_positive_rate": "Clean-response FP rate"})
    for column in table.columns[1:]:
        table[column] = table[column].map(display_pct)
    st.subheader("Detection and localization results")
    st.dataframe(table, hide_index=True, width="stretch")
    download_csv(data, "criticrag-ragtruth-localization.csv")
    st.info("These metrics evaluate spans in original benchmark responses. They do not validate proposition-level correction or corrected-answer fidelity.")


def aggreFact_page() -> None:
    st.title("LLM-AggreFact direct verification")
    st.caption("Supplied document and claim are classified against official supported / non-supported labels; no answer generation or correction is part of this evaluation.")
    frame = load_csv(AGGREFact_CSV)
    population = st.selectbox("Population", ["test", "development"], format_func=lambda x: "Test sample · 300 claims" if x == "test" else "Development sample · 50 claims")
    data = frame[frame.population == population].copy()
    method_options = data.method.tolist()
    methods = st.multiselect("Methods", method_options, default=method_options, format_func=lambda m: METHOD_NAMES.get(m, m))
    data = data[data.method.isin(methods)]
    if data.empty:
        st.info("Select at least one method to display results.")
        return
    with st.container(horizontal=True):
        st.metric("Claims", display_count(data.records.max()), border=True)
        st.metric("Methods", str(len(data)), border=True)
        mini = data.loc[data.method == "MiniCheck", "accuracy_full"]
        st.metric("MiniCheck full accuracy", display_pct(mini.iloc[0]) if len(mini) else "Not selected", border=True)
        st.metric("E8 full accuracy", display_pct(data.loc[data.method == "E8", "accuracy_full"].iloc[0]) if (data.method == "E8").any() else "Not selected", border=True)

    plot_metrics = ["accuracy_full", "balanced_accuracy_full", "answered_f1", "classification_coverage"]
    plot_metric = st.selectbox("Compare metric", plot_metrics, format_func=lambda x: {
        "accuracy_full": "Full accuracy · abstentions and invalids count as unsuccessful",
        "balanced_accuracy_full": "Full balanced accuracy",
        "answered_f1": "Answered-case F1 · coverage shown separately",
        "classification_coverage": "Classification coverage",
    }[x])
    plot = data[["method", plot_metric]].copy()
    plot["method"] = plot.method.map(lambda key: METHOD_NAMES.get(key, key))
    plot[plot_metric] = plot[plot_metric] * 100
    fig = px.bar(plot, x="method", y=plot_metric, color="method", text=plot[plot_metric].map(lambda v: f"{v:.1f}%"), labels={"method": "Method", plot_metric: plot_metric.replace("_", " ").title()}, color_discrete_sequence=px.colors.qualitative.Safe)
    fig.update_layout(height=400, showlegend=False, yaxis_title=plot_metric.replace("_", " ").title(), margin={"l": 12, "r": 12, "t": 20, "b": 20})
    st.plotly_chart(fig, width="stretch")

    table = data[["method", "records", "accuracy_full", "balanced_accuracy_full", "answered_precision", "answered_recall", "answered_f1", "answered_specificity", "classification_coverage", "abstention_rate", "invalid_rate"]].copy()
    table["method"] = table.method.map(lambda key: METHOD_NAMES.get(key, key))
    table = table.rename(columns={"method": "Method", "records": "Claims", "accuracy_full": "Full accuracy", "balanced_accuracy_full": "Full balanced accuracy", "answered_precision": "Answered precision", "answered_recall": "Answered recall", "answered_f1": "Answered F1", "answered_specificity": "Answered specificity", "classification_coverage": "Coverage", "abstention_rate": "Abstention", "invalid_rate": "Invalid"})
    for column in table.columns[2:]:
        table[column] = table[column].map(display_pct)
    st.subheader("Verification metrics")
    st.dataframe(table, hide_index=True, width="stretch")
    download_csv(data, "criticrag-aggreFact-results.csv")
    if population == "test":
        with st.expander("Grouped bootstrap 95% intervals · test sample"):
            intervals = pd.DataFrame([{"Method": METHOD_NAMES.get(method, method), "Full accuracy 95% interval": interval} for method, interval in AGGREFact_TEST_INTERVALS.items() if method in methods])
            st.dataframe(intervals, hide_index=True, width="stretch")
            st.caption("2,000 document-group bootstrap replicates; seed 20261207. E9−E8 paired accuracy difference: −4.33 pp (−10.07 to 1.35); MiniCheck−E8: +23.00 pp (+16.72 to +29.67).")
    st.warning("This balanced sampled evaluation is exploratory and is not the complete official leaderboard. E8/E9 abstentions and invalid predictions count as unsuccessful in full accuracy.")


def engineering_smoke_page() -> None:
    st.title("Paired engineering smoke results")
    st.caption("Small paired runs are useful for validating execution and inspecting failure patterns; they are not efficacy studies.")
    root = ROOT / "results" / "smoke" / "paired"
    runs = sorted([path for path in root.iterdir() if path.is_dir()]) if root.exists() else []
    if not runs:
        st.info("No paired smoke runs are available.")
        return
    run_path = st.selectbox("Saved smoke run", runs, format_func=lambda p: p.name)
    datasets = sorted([path for path in run_path.iterdir() if path.is_dir() and (path / "summary.json").exists()])
    if not datasets:
        st.warning("This run has no dataset summary files.")
        return
    dataset_path = st.selectbox("Dataset", datasets, format_func=lambda p: p.name.upper())
    summary = load_json(dataset_path / "summary.json")
    conditions = summary.get("conditions", {})
    if not conditions:
        st.warning("The selected artifact has no condition summaries.")
        return

    metric_keys = sorted({key for condition in conditions.values() for key in condition.get("metrics", {})})
    metric_keys = [key for key in metric_keys if key.endswith(("_rate", "_retention", "_loss", "_precision", "_recall", "_f1", "_coverage"))]
    preferred = ["fixed_denominator_residual_rate", "supported_retention", "removal_f1", "removal_precision", "removal_recall", "draft_unsupported_rate", "citation_faithfulness"]
    metric_keys = [key for key in preferred if key in metric_keys] + [key for key in metric_keys if key not in preferred]
    selected_metric = st.selectbox("Metric to compare", metric_keys, format_func=lambda key: key.replace("_", " ").title())

    rows = []
    for condition_name, condition in conditions.items():
        metric = condition.get("metrics", {}).get(selected_metric, {})
        metric_data = metric if isinstance(metric, dict) else {}
        micro = metric_data.get("micro", {})
        rows.append(
            {
                "Condition": condition_name,
                "Record coverage": f"{condition.get('coverage', {}).get('numerator', 'N/A')} / {condition.get('coverage', {}).get('denominator', 'N/A')}",
                "Selected metric": micro.get("value", metric_data.get("value", metric if isinstance(metric, (int, float)) else None)),
                "Metric numerator": micro.get("numerator"),
                "Metric denominator": micro.get("denominator"),
                "Abstention": condition.get("abstention_rate", {}).get("value"),
                "Empty answers": condition.get("empty_answers"),
                "Original claims": condition.get("original_claim_count"),
                "Retained claims": condition.get("retained_claim_count"),
            }
        )
    table = pd.DataFrame(rows)
    chart = table.dropna(subset=["Selected metric"]).copy()
    if not chart.empty:
        chart["Selected metric"] = chart["Selected metric"] * 100
        fig = px.bar(chart, x="Condition", y="Selected metric", color="Condition", text=chart["Selected metric"].map(lambda v: f"{v:.1f}%"), labels={"Selected metric": selected_metric.replace("_", " ").title()}, color_discrete_sequence=px.colors.qualitative.Safe)
        fig.update_layout(height=380, showlegend=False, yaxis_title=selected_metric.replace("_", " ").title(), margin={"l": 12, "r": 12, "t": 20, "b": 20})
        st.plotly_chart(fig, width="stretch")
    shown = table.copy()
    if "Selected metric" in shown:
        shown["Selected metric"] = shown["Selected metric"].map(display_pct)
    shown["Abstention"] = shown["Abstention"].map(display_pct)
    st.dataframe(shown, hide_index=True, width="stretch")
    st.caption(f"Run status: {summary.get('successful_records', 0)} successful · {summary.get('partial_records', 0)} partial · {summary.get('failed_records', 0)} failed records.")
    metric_file = dataset_path / "metrics.csv"
    if metric_file.exists():
        raw_metrics = load_csv(metric_file)
        with st.expander("All saved per-condition smoke metrics"):
            st.dataframe(raw_metrics, hide_index=True, width="stretch")
        download_csv(raw_metrics, f"{run_path.name}-{dataset_path.name}-smoke-metrics.csv")


def retrieval_page() -> None:
    st.title("Historical FiQA retrieval and answer metrics")
    st.caption("This is a historical retrieval pilot and automated answer evaluation; it is not the primary RAGTruth contribution.")
    directory = ROOT / "results" / "metrics"
    files = sorted(directory.glob("*.json")) if directory.exists() else []
    if not files:
        st.info("No saved FiQA metric summaries are available.")
        return
    selected_file = st.selectbox("Saved metric artifact", files, format_func=lambda p: p.name)
    data = load_json(selected_file)
    retrieval = data.get("retrieval", {})
    retrieval_summary = retrieval
    if isinstance(retrieval, dict) and retrieval and all(str(key).isdigit() for key in retrieval):
        k = st.selectbox("Retrieval cutoff k", sorted(retrieval, key=lambda value: int(value)))
        retrieval_summary = retrieval[k]
    claims = data.get("claims", {})
    citations = data.get("citation_faithfulness")
    with st.container(horizontal=True):
        st.metric("Examples / processed queries", display_count(data.get("examples", data.get("processed"))), border=True)
        st.metric("Evidence-set recall@k", display_pct(retrieval_summary.get("evidence_set_recall")), border=True)
        st.metric("Query-level evidence hit rate", display_pct(retrieval_summary.get("query_level_hit_rate", data.get("question_level_evidence_hit_rate"))), border=True)
        st.metric("Claim hallucination rate", display_pct(claims.get("hallucination_rate")), border=True)
        st.metric("Cited-claim faithfulness", display_pct(citations), border=True)
    st.subheader("Saved summary")
    summary = {key: value for key, value in data.items() if key not in {"per_example", "limitations"}}
    st.json(summary, expanded=True)
    if data.get("limitations"):
        st.warning("Recorded limitations: " + "; ".join(str(item) for item in data["limitations"]))
    if data.get("per_example"):
        with st.expander("Per-query retrieval evidence"):
            rows = []
            for row in data["per_example"]:
                rows.append({"Query ID": row.get("id"), "Question": row.get("question"), "Retrieved passage count": len(row.get("retrieved_ids", [])), "Relevant passage count": len(row.get("relevant_ids", []))})
            st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
            choice = st.selectbox("Inspect query", [row.get("id") for row in data["per_example"]])
            selected_query = next(row for row in data["per_example"] if row.get("id") == choice)
            st.write(selected_query.get("question", ""))
            st.dataframe(pd.DataFrame(selected_query.get("retrieval_details", [])), hide_index=True, width="stretch")


def historical_page() -> None:
    st.title("Development comparisons and ablations")
    st.caption("Inspect earlier controls and exploratory interventions. These results inform the method but are not the final held-out evaluation.")
    source = st.selectbox("Development study", ["Phase 1.7 policy comparison", "Phase 1.6 control comparison", "Phase 1.5 comparison v2 · RAGTruth", "Phase 1.5 comparison v2 · FiQA", "Phase 1.5 comparison v1 · RAGTruth", "Phase 1.5 comparison v1 · FiQA"])
    if source == "Phase 1.7 policy comparison":
        file = PHASE17_CSV
        frame = load_csv(file)
        groups = sorted(frame.group.unique(), key=lambda x: (x != "All", str(x)))
        group = st.selectbox("Task / subset", groups)
        data = frame[frame.group == group].rename(columns={"policy": "method", "planned": "records"})
        data["claims"] = data[["tp", "fp", "fn", "tn"]].fillna(0).sum(axis=1)
        data = normalize_correction(data, "method", "records")
        provenance = "Phase 1.7 re-analysis · 20 fixed source groups · unvalidated automated reference"
    elif source == "Phase 1.6 control comparison":
        frame = load_csv(PHASE16_CSV)
        groups = sorted(frame.group.unique(), key=lambda x: (x != "All", str(x)))
        group = st.selectbox("Task / subset", groups)
        data = frame[frame.group == group].rename(columns={"policy": "method", "coverage": "records"})
        data["claims"] = data[["tp", "fp", "fn", "tn"]].fillna(0).sum(axis=1)
        data = normalize_correction(data, "method", "records")
        provenance = "Phase 1.6 controlled development · same 20 source groups · historical control analysis"
    else:
        version, dataset = source.split(" · ")
        compare = "comparison-v1" if "v1" in version else "comparison-v2"
        file = ROOT / "results" / "development" / "phase15" / compare / dataset.split(" · ")[-1].lower() / "policy-metrics.csv"
        data = load_csv(file).rename(columns={"condition": "method", "residual_original_rate": "residual_rate"})
        data["records"] = 5
        data["claims"] = data[["tp", "fp", "fn", "tn"]].fillna(0).sum(axis=1)
        tp = pd.to_numeric(data["tp"], errors="coerce").fillna(0)
        fp = pd.to_numeric(data["fp"], errors="coerce").fillna(0)
        fn = pd.to_numeric(data["fn"], errors="coerce").fillna(0)
        precision = (tp / (tp + fp)).where((tp + fp) > 0)
        recall = (tp / (tp + fn)).where((tp + fn) > 0)
        data["removal_precision_evaluable"] = precision
        data["removal_recall_evaluable"] = recall
        data["removal_f1_evaluable"] = (2 * precision * recall / (precision + recall)).where((precision + recall) > 0, 0)
        data["reference_coverage"] = 1.0
        data = normalize_correction(data, "method", "records")
        provenance = "Phase 1.5 engineering smoke · five records · historical automated estimate"

    st.caption(provenance)
    methods = method_choices(data)
    selected_methods = st.multiselect("Conditions", methods, default=methods, format_func=lambda m: METHOD_NAMES.get(m, m), key="historical_methods")
    selected = data[data.method.astype(str).isin(selected_methods)].copy()
    if selected.empty:
        st.info("Select at least one condition.")
        return
    plot = selected.dropna(subset=["retention", "removal_f1"]).copy()
    if not plot.empty:
        plot["method_label"] = plot.method.astype(str).map(lambda key: METHOD_NAMES.get(key, key))
        fig = px.scatter(plot, x="retention", y="removal_f1", color="method_label", text="method", hover_data=["tp", "fp", "fn", "tn"], labels={"retention": "Supported information retained", "removal_f1": "Unsupported removal F1", "method_label": "Condition"}, color_discrete_sequence=px.colors.qualitative.Safe)
        fig.update_traces(marker={"size": 14}, textposition="top center")
        fig.update_layout(height=420, xaxis_tickformat=".0%", yaxis_tickformat=".0%", margin={"l": 12, "r": 12, "t": 20, "b": 20})
        st.plotly_chart(fig, width="stretch")
    st.dataframe(correction_table(selected), hide_index=True, width="stretch")
    download_csv(selected, "criticrag-development-ablation-results.csv")
    st.warning("Some Phase 1.5 runs contain a small smoke sample and use older metric definitions. Phase 1.6/1.7 corrections use an automated Gemma reference and remain unvalidated.")


def failure_analysis_page() -> None:
    st.title("Failure analysis and human-review status")
    st.caption("Phase 1.7 forensic review separates structural evidence from provisional semantic diagnoses.")
    base = ROOT / "results" / "development" / "phase17"
    ledger = load_json(base / "audit-v2" / "failure-ledger.json", [])
    diagnoses = load_json(base / "audit-v2" / "provisional-diagnoses.json", [])
    spans = load_json(base / "audit-v2" / "human-span-traces.json", [])
    status = load_json(base / "human-v1" / "status.json")
    answer_status = load_json(base / "answer-human-v1" / "status.json")

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.metric("Claims in forensic ledger", display_count(len(ledger)), border=True)
    with col_b:
        st.metric("Genuine claim annotations", display_count(status.get("genuine_annotations", 0)), border=True)
    with col_c:
        st.metric("Adjudicated claim items", display_count(status.get("adjudicated", 0)), border=True)

    task_options = ["All"] + sorted({str(item.get("task_type", "Unknown")) for item in ledger})
    task = st.selectbox("Task family", task_options)
    selected_ledger = [item for item in ledger if task == "All" or item.get("task_type") == task]
    selected_ids = {item.get("record_id") for item in selected_ledger}
    selected_diagnoses = [item for item in diagnoses if item.get("record_id") in selected_ids]

    if selected_diagnoses:
        cause_rows = []
        for diagnosis in selected_diagnoses:
            for cause in diagnosis.get("causes", []):
                cause_rows.append({"Provisional cause": cause, "Record": diagnosis.get("record_id"), "Claim": diagnosis.get("claim_id"), "Authority": diagnosis.get("authority")})
        if cause_rows:
            cause_frame = pd.DataFrame(cause_rows)
            summary = cause_frame.groupby("Provisional cause", as_index=False).agg(Occurrences=("Claim", "count"), Records=("Record", "nunique")).sort_values("Occurrences", ascending=False)
            st.subheader("Provisional cause categories")
            cause_chart = px.bar(summary, x="Occurrences", y="Provisional cause", orientation="h", color="Occurrences", color_continuous_scale="Teal")
            cause_chart.update_layout(height=max(280, 38 * len(summary)), coloraxis_showscale=False, margin={"l": 12, "r": 12, "t": 15, "b": 15})
            st.plotly_chart(cause_chart, width="stretch")
            st.caption("Categories can overlap and were not adjudicated as causal ground truth.")

    st.subheader("Inspect ledger items")
    if selected_ledger:
        labels = [f"{item.get('record_id')} · {item.get('claim_id')} · {item.get('proposition', '')[:90]}" for item in selected_ledger]
        selected_label = st.selectbox("Record / proposition", labels)
        item = selected_ledger[labels.index(selected_label)]
        st.markdown(f"**Task:** {item.get('task_type', 'N/A')} · **Source:** {item.get('source_id', 'N/A')}")
        st.markdown("**Proposition**")
        st.write(item.get("proposition", "N/A"))
        st.markdown("**Automated judgments and policy decisions**")
        st.json({"judgments": item.get("judgments"), "decisions": item.get("decisions"), "priority_reasons": item.get("priority_reasons")}, expanded=False)
        st.markdown("**Structural findings**")
        st.json(item.get("verified_structural_findings", []), expanded=False)
        st.markdown("**Semantic review features and source anchor**")
        st.json({"semantic_review_features": item.get("semantic_review_features"), "semantic_diagnosis": item.get("semantic_diagnosis"), "source_anchor": item.get("source_anchor")}, expanded=False)
    else:
        st.info("No ledger entries are available for this task filter.")

    with st.expander("Summarization span traces"):
        summary_spans = [item for item in spans if task == "All" or item.get("task_type") == task]
        if summary_spans:
            span_labels = [f"{item.get('record_id')} · {item.get('human_annotation', {}).get('text', '')[:100]}" for item in summary_spans]
            choice = st.selectbox("Annotated span", span_labels, key="failure_span_choice")
            trace = summary_spans[span_labels.index(choice)]
            st.json(trace, expanded=False)
        else:
            st.caption("No span traces match this selection.")
    with st.expander("Human review progress"):
        st.write("**Claim review**")
        st.json(status)
        st.write("**Answer / fidelity review**")
        st.json(answer_status)
        st.warning("Prepared forms are not human results. Genuine independent responses and adjudications remain pending.")


def reliability_page() -> None:
    st.title("Reliability, compute, and reproducibility")
    protocol = load_json(FINAL / "protocol.json")
    progress = load_json(FINAL / "progress.json")
    validation = load_json(FINAL / "validation.json")
    dashboard_validation = load_json(FINAL / "dashboard-validation.json")
    qualification = load_json(ROOT / "results" / "development" / "phase17" / "qualification-summary.json")

    with st.container(horizontal=True):
        st.metric("New LLM calls", "3,780", border=True)
        st.metric("Full-GPU placement checks", "3,780 / 3,780 passed", border=True)
        st.metric("Full project tests", "93 passed", border=True)
        st.metric("Dashboard validation", "48 checks passed", border=True)
    st.subheader("Frozen comparison roles")
    methods = pd.DataFrame(
        [
            {"Method": "E8", "Role": "Frozen primary", "Description": "Ordinary Qwen3-4B-Instruct-2507 verification"},
            {"Method": "E9", "Role": "Competing control", "Description": "Same verifier with structured component alignment"},
            {"Method": "MiniCheck", "Role": "Specialized baseline", "Description": "Pinned MiniCheck-Flan-T5-Large adaptation; uncalibrated threshold"},
            {"Method": "E1", "Role": "No-correction baseline", "Description": "Original response retained unchanged"},
        ]
    )
    st.dataframe(methods, hide_index=True, width="stretch")
    st.subheader("Execution checks")
    checks = []
    for name, data in [("Final validation", validation), ("Dashboard validation", dashboard_validation)]:
        for item in data.get("checks", []):
            checks.append({"Suite": name, "Check": item.get("name", "unnamed"), "Passed": item.get("passed", False)})
    if checks:
        st.dataframe(pd.DataFrame(checks), hide_index=True, width="stretch")
    qualification_rows = []
    for model_name, model_result in qualification.items():
        if not isinstance(model_result, dict):
            continue
        for split_name, split_result in model_result.get("splits", {}).items():
            qualification_rows.append(
                {
                    "Model / role": model_name,
                    "Fixture split": split_name,
                    "Accuracy": split_result.get("accuracy"),
                    "Correct / total": f"{split_result.get('correct', 'N/A')} / {split_result.get('total', 'N/A')}",
                    "Critical errors": split_result.get("critical_errors"),
                    "Invalid outputs": split_result.get("invalid"),
                    "Gate passed": split_result.get("gate_numerically_passed"),
                }
            )
    if qualification_rows:
        st.subheader("Semantic qualification results")
        qual_frame = pd.DataFrame(qualification_rows)
        qual_frame["Accuracy"] = qual_frame.Accuracy.map(display_pct)
        st.dataframe(qual_frame, hide_index=True, width="stretch")
        st.caption("Fixture qualification is a separate deterministic capability check; passing a fixture set would not establish natural-domain accuracy.")
    st.subheader("Scientific limitations")
    st.warning(
        "Scientific readiness is not established. Critical semantic qualification failed; the automated correction reference has known reliability concerns; "
        "genuine independent human adjudication remains pending; extraction and source alignment can omit or distort information; and the adapted MiniCheck "
        "threshold is uncalibrated. Results are exploratory and do not support a general superiority claim."
    )
    with st.expander("Open protocol summary"):
        st.write(protocol.get("methodology", {}))
        st.write("Completed population definitions:", progress.get("completed", []))
        st.write("Scientific follow-up:", progress.get("scientific_followup", []))


NAV = {
    "Overview": ":material/space_dashboard:",
    "RAGTruth correction": ":material/compare_arrows:",
    "Detection & localization": ":material/highlight:",
    "LLM-AggreFact verification": ":material/fact_check:",
    "Paired engineering smoke": ":material/experiment:",
    "FiQA retrieval history": ":material/manage_search:",
    "Development & ablations": ":material/science:",
    "Failure analysis & human review": ":material/troubleshoot:",
    "Reliability & reproducibility": ":material/verified:",
}

with st.sidebar:
    st.markdown("## CriticRAG")
    st.caption("Interactive research results")
    page = st.radio("Dashboard section", list(NAV), format_func=lambda name: f"{name}")
    st.markdown("---")
    st.caption("Exploratory evaluation · saved data only · no inference runs from this dashboard")

if page == "Overview":
    overview_page()
elif page == "RAGTruth correction":
    ragtruth_page()
elif page == "Detection & localization":
    localization_page()
elif page == "LLM-AggreFact verification":
    aggreFact_page()
elif page == "Paired engineering smoke":
    engineering_smoke_page()
elif page == "FiQA retrieval history":
    retrieval_page()
elif page == "Development & ablations":
    historical_page()
elif page == "Failure analysis & human review":
    failure_analysis_page()
else:
    reliability_page()

st.caption("CriticRAG · exploratory research results · unavailable or undefined values are reported as N/A")
