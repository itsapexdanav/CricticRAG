from __future__ import annotations

def fuse(rankings: list[list[dict]], k: int=60, device: str="cuda:0") -> list[dict]:
    if k < 1:
        raise ValueError("RRF constant must be positive")
    if device != "cpu":
        import torch
        from gpu.policy import require_cuda, stable_topk
        selected = require_cuda(device)
        ids = sorted({item["chunk_id"] for ranking in rankings for item in ranking})
        positions = {cid: i for i, cid in enumerate(ids)}
        scores = torch.zeros(len(ids), device=selected, dtype=torch.float64)
        ranks = {cid: {} for cid in ids}
        for name, ranking in enumerate(rankings):
            if len({x["chunk_id"] for x in ranking}) != len(ranking):
                raise ValueError("Duplicate ID within ranking")
            idx = torch.tensor([positions[x["chunk_id"]] for x in ranking], device=selected, dtype=torch.long)
            values = 1 / (k + torch.arange(1, len(ranking) + 1, device=selected, dtype=torch.float64))
            scores.index_add_(0, idx, values)
            for rank, item in enumerate(ranking, 1):
                ranks[item["chunk_id"]][str(name)] = rank
        if not ids:
            return []
        return [{"chunk_id": ids[i], "score": scores[i].item(), "source_ranks": ranks[ids[i]]}
                for i in stable_topk(scores, ids, len(ids))]
    scores={}; ranks={}
    for name, ranking in enumerate(rankings):
        for rank,item in enumerate(ranking,1):
            cid=item["chunk_id"]; scores[cid]=scores.get(cid,0)+1/(k+rank); ranks.setdefault(cid,{})[str(name)]=rank
    return [{"chunk_id":cid,"score":score,"source_ranks":ranks[cid]} for cid,score in sorted(scores.items(),key=lambda x:(-x[1],x[0]))]
