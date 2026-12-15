from __future__ import annotations

from evaluation.paired_metrics import ratio


def assess_citations(claims, evidence, nli):
    by_id = {e["chunk_id"]: e for e in evidence}
    pairs, joint = [], []
    for claim in claims:
        cited = claim.get("citations", [])
        valid = [by_id[cid] for cid in cited if cid in by_id]
        for citation in cited:
            result = nli.predict(claim["text"], [by_id[citation]]) if citation in by_id else None
            pairs.append({"claim_id": claim["claim_id"], "citation_id": citation,
                          "valid": citation in by_id, "nli": result})
        joint.append({"claim_id": claim["claim_id"], "joint_nli": nli.predict(claim["text"], valid) if valid else None})
    supported = sum(p["nli"] is not None and p["nli"]["verdict"] == "SUPPORTED" for p in pairs)
    sufficient = sum(p["joint_nli"] is not None and p["joint_nli"]["verdict"] == "SUPPORTED" for p in joint)
    return {"pairs": pairs, "joint": joint, "precision": ratio(supported, len(pairs)),
            "completeness": ratio(sufficient, len(claims)),
            "invalid_rate": ratio(sum(not p["valid"] for p in pairs), len(pairs)),
            "coverage": ratio(sum(bool(c.get("citations")) for c in claims), len(claims)),
            "reference": "automated cited-only NLI estimate; not human ground truth"}
