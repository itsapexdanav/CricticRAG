from __future__ import annotations

import json
from pathlib import Path

import torch

from gpu.policy import adaptive_batches, release_cuda, require_cuda, verify_model


class NLIVerifier:
    """Windowed CUDA NLI assist; domain accuracy is not assumed from model-card scores."""
    def __init__(self, device="cuda:0", threshold=0.8, batch_size=8):
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        self.artifact = json.loads(Path("configs/model_artifacts/nli.json").read_text(encoding="utf-8"))
        self.device = str(require_cuda(device))
        self.tokenizer = AutoTokenizer.from_pretrained(self.artifact["local_path"], local_files_only=True, use_fast=True)
        self.model = AutoModelForSequenceClassification.from_pretrained(self.artifact["local_path"], local_files_only=True).to(self.device).eval()
        verify_model(self.model, self.device)
        mapping = {int(k): v.lower() for k, v in self.model.config.id2label.items()}
        # This checkpoint's published ordering; verify config rather than assuming all NLI models agree.
        if mapping != {0: "contradiction", 1: "entailment", 2: "neutral"}:
            raise ValueError(f"Unexpected NLI label mapping: {mapping}")
        self.threshold, self.batch_size, self.retries = threshold, batch_size, []
        self.max_length = min(512, self.model.config.max_position_embeddings)

    def predict(self, claim: str, passages: list[dict]) -> dict:
        if not passages:
            return {"verdict": "UNCERTAIN", "reason": "No context supplied", "windows": []}
        # Joint windows can span evidence boundaries. Every input token is covered; no silent truncation.
        premise = "\n\n".join(p["text"] for p in passages)
        encoded = self.tokenizer(premise, add_special_tokens=False, return_offsets_mapping=True)
        hypothesis = self.tokenizer.encode(claim, add_special_tokens=False)
        budget = self.max_length - len(hypothesis) - self.tokenizer.num_special_tokens_to_add(pair=True)
        if budget < 32:
            raise ValueError("NLI hypothesis too long; no truncation permitted")
        inputs, spans = [], []
        tokens, offsets = encoded["input_ids"], encoded["offset_mapping"]
        step = max(1, budget - 64)
        for start in range(0, len(tokens), step):
            stop = min(start + budget, len(tokens))
            inputs.append(self.tokenizer.prepare_for_model(tokens[start:stop], pair_ids=hypothesis,
                                                           add_special_tokens=True, truncation=False, return_attention_mask=True))
            spans.append({"token_start": start, "token_end": stop, "quote": premise[offsets[start][0]:offsets[stop - 1][1]]})
            if stop == len(tokens):
                break
        if not inputs:
            return {"verdict": "UNCERTAIN", "reason": "Empty tokenized context", "windows": []}

        def infer(batch):
            verify_model(self.model, self.device)
            batch = self.tokenizer.pad(batch, padding=True, return_tensors="pt").to(self.device)
            with torch.inference_mode():
                return self.model(**batch).logits.softmax(-1).cpu().tolist()

        scores = adaptive_batches(inputs, infer, self.batch_size, self.retries.append)
        windows = [{**span, "contradiction": p[0], "entailment": p[1], "neutral": p[2]} for span, p in zip(spans, scores)]
        ent = max(p[1] for p in scores)
        con = max(p[0] for p in scores)
        if ent >= self.threshold and con < 1 - self.threshold:
            verdict = "SUPPORTED"
        elif con >= self.threshold and ent < 1 - self.threshold:
            verdict = "CONTRADICTED"
        elif ent < 1 - self.threshold and con < 1 - self.threshold:
            verdict = "UNSUPPORTED"
        else:
            verdict = "UNCERTAIN"
        return {"verdict": verdict, "max_entailment": ent, "max_contradiction": con,
                "threshold": self.threshold, "windows": windows,
                "evidence_ids": [p["chunk_id"] for p in passages],
                "limitation": "Windowed NLI may miss long-distance joint support; automated assist, not ground truth"}

    def close(self):
        self.model = None
        release_cuda()
