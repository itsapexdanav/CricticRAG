from collections import defaultdict
from statistics import mean, median

from evaluation.paired_metrics import bootstrap_paired, classification, ratio


def summarize_run(records):
    output = {"schema_version": "2.0", "planned_records": len(records), "datasets": {},
              "warning": "Smoke engineering validation; automated judgments are not human-validated research findings"}
    for dataset in sorted({r["dataset"] for r in records}):
        rows = [r for r in records if r["dataset"] == dataset]
        completed = [r for r in rows if r["status"] == "completed"]
        partial = [r for r in rows if r["status"] == "completed_with_verification_failures"]
        summary = {"records": len(rows), "successful_records": len(completed), "partial_records": len(partial),
                   "failed_records": sum(r["status"] == "error" for r in rows), "conditions": {}}
        conditions = sorted({c for r in rows for c in r.get("conditions", {})})
        for condition in conditions:
            branch_rows = [r["conditions"][condition] for r in rows if condition in r.get("conditions", {})]
            keys = sorted({k for r in branch_rows for k, v in r.get("metrics", {}).items() if isinstance(v, dict) and "value" in v})
            metrics = {}
            for key in keys:
                available = [r["metrics"][key] for r in branch_rows if key in r.get("metrics", {}) and r["metrics"][key]["value"] is not None]
                numer = sum(v["numerator"] for v in available)
                denom = sum(v["denominator"] for v in available)
                metrics[key] = {"micro": ratio(numer, denom), "macro": mean(v["value"] for v in available) if available else None,
                                "eligible_records": len(available), "planned_records": len(rows)}
            if any(r.get("metrics", {}).get("unjudged_removed", 0) for r in branch_rows):
                for key in ("removal_precision", "removal_f1"):
                    if key in metrics:
                        metrics[key]["micro"]["value"] = None
                        metrics[key]["reason"] = "Unjudged removed claims prevent complete removal scoring"
            summary["conditions"][condition] = {"coverage": ratio(len(branch_rows), len(rows)),
                "abstention_rate": ratio(sum(r.get("abstained", False) for r in branch_rows), len(branch_rows)),
                "empty_answers": sum(not r.get("answer", "").strip() for r in branch_rows),
                "original_claim_count": sum(r["metrics"]["original_claim_count"] for r in branch_rows),
                "retained_claim_count": sum(r["metrics"]["retained_claim_count"] for r in branch_rows), "metrics": metrics}
        differences = defaultdict(list)
        for row in rows:
            branches = row.get("conditions", {})
            if "E1" in branches and "E5" in branches:
                left, right = branches["E1"], branches["E5"]
                if left["draft_hash"] != right["draft_hash"] or left["initial_evidence_hash"] != right["initial_evidence_hash"]:
                    raise ValueError("Paired draft/evidence mismatch")
                a, b = left["metrics"]["fixed_denominator_residual_rate"]["value"], right["metrics"]["fixed_denominator_residual_rate"]["value"]
                if a is not None and b is not None:
                    differences[row.get("source_id") or row["id"]].append(b - a)
        summary["paired_fixed_denominator_difference"] = bootstrap_paired(differences)
        detection = [r["span_metrics"]["response_detection"] for r in rows if r.get("span_metrics")]
        if detection:
            summary["response_detection"] = classification([d["truth"] for d in detection], [d["predicted"] for d in detection])
            summary["detection_coverage"] = ratio(len(detection), len(rows))
        summary["claim_evaluation_coverage"] = ratio(sum((c.get("independent") or {}).get("verdict") in {"SUPPORTED", "UNSUPPORTED", "CONTRADICTED"} for r in rows for c in r.get("claims", [])), sum(len(r.get("claims", [])) for r in rows))
        latencies = [sum(e["latency_seconds"] for e in r.get("stage_events", []) if e.get("stage") not in {"independent", "answer_evaluation"}) for r in rows if r.get("stage_events")]
        summary["record_stage_latency"] = {"mean_seconds": mean(latencies) if latencies else None,
                                           "median_seconds": median(latencies) if latencies else None,
                                           "note": "Per-record task time, excludes amortized stage loading; see GPU stage telemetry for full wall cost"}
        output["datasets"][dataset] = summary
    return output
