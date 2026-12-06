from __future__ import annotations

from critic.correction import selective_correction
from evaluation.paired_metrics import paired_claim_metrics
from pipeline.schemas import Draft

CONDITIONS = {
    "E0": {"extraction": "sentence", "critic_role": "critic", "nli": False, "historical": True},
    "E1": {"extraction": "atomic", "critic_role": None, "nli": False},
    "E2": {"extraction": "sentence", "critic_role": "generator", "nli": False},
    "E3": {"extraction": "sentence", "critic_role": "critic", "nli": False},
    "E4": {"extraction": "atomic", "critic_role": "critic", "nli": False},
    "E5": {"extraction": "atomic", "critic_role": "critic", "nli": True},
    "E6": {"extraction": "atomic", "critic_role": "critic", "nli": True, "additional_retrieval": True},
}


def branch(draft: Draft, atomic: list[dict], actions: list[dict], judgments: list[dict],
           independent: list[dict], condition: str, nli: dict | None = None) -> dict:
    spec = CONDITIONS[condition]
    if not draft.text.strip():
        raise ValueError('Cannot branch an empty draft; record a technical generation failure')
    if condition == "E1":
        kept = [c["claim_id"] for c in atomic]
        result = {"answer": draft.text, "abstained": not bool(atomic), "retained_claim_ids": kept,
                  "ledger": [{"claim_id": c["claim_id"], "action": "retained", "reason": "Immutable baseline draft"} for c in atomic],
                  "removed_claim_ids": [], "withheld_claim_ids": [], "technical_failures": 0}
    else:
        result = selective_correction(actions, judgments, nli if spec["nli"] else None)
        if spec["extraction"] == "sentence":
            retained_sentences = [c for c in actions if c["claim_id"] in result["retained_claim_ids"]]
            kept = [c["claim_id"] for c in atomic if any(s["start"] <= c["start"] and s["end"] >= c["end"] for s in retained_sentences)]
            result["atomic_retained_claim_ids"] = kept
        else:
            kept = result["retained_claim_ids"]
    return {**result, "condition": condition, "draft_id": draft.draft_id,
            "draft_hash": draft.text_hash, "initial_evidence_hash": draft.evidence_hash,
            "original_claim_ids": [c["claim_id"] for c in atomic],
            "metrics": paired_claim_metrics(atomic, independent, kept),
            "status": "technical_failure" if result["technical_failures"] else "abstained" if result["abstained"] else "completed"}
