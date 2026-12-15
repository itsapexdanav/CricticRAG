from __future__ import annotations

def filter_claims(claims: list[dict], verdicts: list[dict], regenerate: bool=False) -> dict:
    """No unsupported statement is rewritten from model invention; correction suggestions are returned separately."""
    lookup={v["claim_id"]:v for v in verdicts}; kept=[]; removed=[]; suggestions=[]
    for claim in claims:
        v=lookup[claim["claim_id"]]
        if v["verdict"] == "SUPPORTED": kept.append(claim)
        else:
            removed.append(claim)
            if v.get("correction"): suggestions.append({"claim_id":claim["claim_id"],"suggestion":v["correction"]})
    answer=" ".join(c["text"]+((" "+" ".join(f"[{x}]" for x in c.get("citations",[]))) if c.get("citations") else "") for c in kept)
    return {"claims":kept,"removed_claims":removed,"correction_suggestions":suggestions,"regeneration_requested":regenerate,
            "answer":answer or "I cannot provide a reliable answer from the supplied evidence.","abstained":not bool(answer)}


def selective_correction(claims: list[dict], judgments: list[dict], nli: dict | None = None) -> dict:
    """No regeneration. Withheld uncertainty/technical failures remain explicit in the ledger."""
    lookup = {row["claim_id"]: row for row in judgments}
    if len(lookup) != len(judgments) or set(lookup) != {c["claim_id"] for c in claims}:
        raise ValueError("Correction requires exactly one judgment for every original claim")
    ledger, kept = [], []
    for claim in claims:
        judgment = lookup[claim["claim_id"]]
        verdict = judgment["verdict"]
        assist = nli.get(claim["claim_id"], {}).get("verdict") if nli is not None else None
        if verdict == "SUPPORTED" and (nli is None or assist == "SUPPORTED"):
            action, reason = "retained", "Primary support established under configured NLI agreement policy"
            kept.append(claim)
        elif verdict == "CONTRADICTED" and judgment.get("conflicting") and assist != "SUPPORTED":
            action, reason = "removed", "Explicit conflicting evidence recorded"
        elif verdict == "UNSUPPORTED" and (nli is None or assist == "UNSUPPORTED"):
            action, reason = "removed", "Insufficient evidence under configured removal policy"
        else:
            action, reason = "withheld", f"Unresolved {verdict}/NLI={assist}; not relabeled as unsupported"
        ledger.append({"claim_id": claim["claim_id"], "action": action, "reason": reason,
                       "critic_verdict": verdict, "nli_verdict": assist,
                       "technical_failure": verdict == "INVALID"})
    answer = "\n".join(c["text"] + (" " + " ".join(f"[{x}]" for x in c.get("citations", [])) if c.get("citations") else "") for c in kept)
    abstained = not bool(answer.strip())
    if abstained:
        answer = "I cannot provide a reliable answer from the supplied evidence."
    return {"answer": answer, "abstained": abstained, "ledger": ledger,
            "retained_claim_ids": [c["claim_id"] for c in kept],
            "removed_claim_ids": [d["claim_id"] for d in ledger if d["action"] == "removed"],
            "withheld_claim_ids": [d["claim_id"] for d in ledger if d["action"] == "withheld"],
            "technical_failures": sum(d["technical_failure"] for d in ledger),
            "rendering": "verified normalized propositions only; no answer regeneration"}
