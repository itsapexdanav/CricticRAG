from __future__ import annotations

import math
import random

VALID = {"SUPPORTED", "UNSUPPORTED", "CONTRADICTED"}
BAD = {"UNSUPPORTED", "CONTRADICTED"}


def ratio(numerator: int | float, denominator: int | float) -> dict:
    return {"numerator": numerator, "denominator": denominator,
            "value": numerator / denominator if denominator else None}


def classification(truth: list[bool], predicted: list[bool]) -> dict:
    if len(truth) != len(predicted):
        raise ValueError("Prediction/reference population mismatch")
    tp = sum(t and p for t, p in zip(truth, predicted))
    fp = sum(not t and p for t, p in zip(truth, predicted))
    fn = sum(t and not p for t, p in zip(truth, predicted))
    tn = len(truth) - tp - fp - fn
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "precision": ratio(tp, tp + fp), "recall": ratio(tp, tp + fn), "f1": ratio(2 * tp, 2 * tp + fp + fn)}


def paired_claim_metrics(claims: list[dict], independent: list[dict], retained: list[str]) -> dict:
    ids = {c["claim_id"] for c in claims}
    labels = {c["claim_id"]: c["verdict"] for c in independent}
    if len(ids) != len(claims) or len(labels) != len(independent) or set(labels) - ids or set(retained) - ids:
        raise ValueError("Duplicate/unknown claim population")
    evaluated = {cid for cid in ids if labels.get(cid) in VALID}
    supported = {cid for cid in evaluated if labels[cid] == "SUPPORTED"}
    bad = evaluated - supported
    retained = set(retained)
    removed = ids - retained  # Includes withholding: it still causes information loss.
    evaluable_removed = removed & evaluated
    unjudged_removed = removed - evaluated
    confusion = classification([cid in bad for cid in sorted(evaluated)], [cid in removed for cid in sorted(evaluated)])
    return {"original_claim_count": len(ids), "retained_claim_count": len(retained), "removed_or_withheld_count": len(removed),
            "evaluation_coverage": ratio(len(evaluated), len(ids)), "draft_unsupported_rate": ratio(len(bad), len(evaluated)),
            "final_unsupported_rate": ratio(len(bad & retained), len(evaluated & retained)),
            "fixed_denominator_residual_rate": ratio(len(bad & retained), len(evaluated)),
            "supported_retention": ratio(len(supported & retained), len(supported)),
            "supported_loss": ratio(len(supported & removed), len(supported)),
            "incorrect_supported_removal": len(supported & removed), "residual_unsupported": len(bad & retained),
            "unsupported_removal": ratio(len(bad & removed), len(bad)),
            "removal_precision": ratio(len(bad & removed), len(evaluable_removed)) if not unjudged_removed else {"numerator": len(bad & removed), "denominator": len(removed), "value": None},
            "removal_recall": confusion["recall"], "removal_f1": confusion["f1"] if not unjudged_removed else {"numerator": None, "denominator": None, "value": None},
            "unjudged_removed": len(unjudged_removed), "removal_confusion_on_evaluable_claims": confusion,
            "reference": "independent automated evidence judgments; human validation pending"}


def retrieval_metrics(ids: list[str], relevance: dict[str, int], ks=(3, 5, 10)) -> dict:
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate retrieval document IDs")
    gold = {doc for doc, score in relevance.items() if score > 0}
    output = {}
    for k in ks:
        if len(ids) < k:
            output[str(k)] = {"eligible": False, "reason": "Saved ranking depth below requested k"}
            continue
        found = sum(doc in gold for doc in ids[:k])
        gains = [2 ** max(0, relevance.get(doc, 0)) - 1 for doc in ids[:k]]
        ideal = sorted((2 ** max(0, v) - 1 for v in relevance.values()), reverse=True)[:k]
        dcg = sum(g / math.log2(i + 2) for i, g in enumerate(gains))
        idcg = sum(g / math.log2(i + 2) for i, g in enumerate(ideal))
        output[str(k)] = {"eligible": bool(gold), "precision": ratio(found, k) if gold else ratio(0, 0),
                          "recall": ratio(found, len(gold)), "hit": ratio(int(found > 0), int(bool(gold))),
                          "ndcg": ratio(dcg, idcg)}
    ranks = [i for i, doc in enumerate(ids, 1) if doc in gold]
    output["mrr"] = ratio(1 / ranks[0] if ranks else 0, int(bool(gold)))
    return output


def span_metrics(text: str, gold: list[dict], predictions: list[tuple[int, int]]) -> dict:
    def positions(spans):
        out = set()
        for start, end in spans:
            if not (0 <= start < end <= len(text)):
                raise ValueError("Span outside original response")
            out.update(range(start, end))
        return out
    gold_spans = [(g["start"], g["end"]) for g in gold]
    expected, predicted = positions(gold_spans), positions(predictions)
    overlap = len(expected & predicted)
    precision, recall = ratio(overlap, len(predicted)), ratio(overlap, len(expected))
    exact = len(set(gold_spans) & set(predictions))
    return {"character_precision": precision, "character_recall": recall,
            "character_f1": ratio(2 * overlap, len(expected) + len(predicted)),
            "exact_span_precision": ratio(exact, len(set(predictions))),
            "exact_span_recall": ratio(exact, len(set(gold_spans))),
            "response_detection": {"truth": bool(gold), "predicted": bool(predictions)},
            "definition": "union of character intervals on the original response; no double counting"}


def bootstrap_paired(differences: dict[str, list[float]], seed=17, repetitions=2000):
    """Resample query/source clusters, not individual nested claims."""
    if len(differences) < 2:
        return {"estimate": None, "ci95": None, "groups": len(differences)}
    groups = [sum(values) / len(values) for values in differences.values() if values]
    if len(groups) < 2:
        return {"estimate": None, "ci95": None, "groups": len(groups)}
    rng = random.Random(seed)
    values = sorted(sum(rng.choices(groups, k=len(groups))) / len(groups) for _ in range(repetitions))
    return {"estimate": sum(groups) / len(groups), "ci95": [values[int(0.025 * repetitions)], values[min(repetitions - 1, int(0.975 * repetitions))]],
            "groups": len(groups), "seed": seed, "repetitions": repetitions,
            "warning": "Small smoke samples do not establish research effectiveness"}
