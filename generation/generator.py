from __future__ import annotations
import json, os, time, urllib.request


def protocol_hash(role):
    from pathlib import Path
    from pipeline.schemas import content_hash
    files=['generation/generator.py','generation/token_budget.py']
    files+=['generation/claim_extractor.py','pipeline/spans.py'] if role=='extractor' else []
    files+=['critic/verification.py','pipeline/spans.py'] if role not in {'generator','extractor'} else []
    return content_hash({path:Path(path).read_text(encoding='utf-8-sig') for path in files})

class OpenAICompatibleGenerator:
    """Minimal chat-completions adapter; explicitly configured endpoint, no hidden fallback."""
    def __init__(self, model: str | None=None, base_url: str | None=None, api_key: str | None=None):
        self.model=model or os.getenv("CRITICRAG_MODEL")
        self.base=(base_url or os.getenv("CRITICRAG_API_BASE", "https://api.openai.com/v1")).rstrip("/")
        self.key=api_key or os.getenv("CRITICRAG_API_KEY")
        if not self.model or not self.key: raise RuntimeError("Set CRITICRAG_MODEL and CRITICRAG_API_KEY before inference")
    def complete(self, messages, temperature=0, json_mode=False):
        payload={"model":self.model,"messages":messages,"temperature":temperature}
        if json_mode: payload["response_format"]={"type":"json_object"}
        body=json.dumps(payload).encode()
        req=urllib.request.Request(self.base+"/chat/completions",data=body,headers={"Authorization":"Bearer "+self.key,"Content-Type":"application/json"})
        start=time.perf_counter()
        with urllib.request.urlopen(req,timeout=120) as response: payload=json.load(response)
        return {"text":payload["choices"][0]["message"]["content"],"usage":payload.get("usage",{}),"latency_seconds":time.perf_counter()-start,"model":payload.get("model",self.model)}

class OllamaGenerator:
    """Local chat adapter for Ollama's native /api/chat endpoint."""
    def __init__(self, model: str, base_url: str | None=None):
        self.model=model
        self.base=(base_url or os.getenv("OLLAMA_HOST", "http://localhost:11434")).rstrip("/")
        if not self.model: raise RuntimeError("Set a local Ollama model in configs/models.yaml")
    def complete(self, messages, temperature=0, json_mode=False):
        payload={"model":self.model,"messages":messages,"stream":False,"options":{"temperature":temperature}}
        if json_mode: payload["format"]="json"
        body=json.dumps(payload).encode()
        req=urllib.request.Request(self.base+"/api/chat",data=body,headers={"Content-Type":"application/json"})
        start=time.perf_counter()
        try:
            with urllib.request.urlopen(req,timeout=600) as response: payload=json.load(response)
        except Exception as exc:
            raise RuntimeError(f"Ollama request failed at {self.base}. Ensure Ollama is running and model '{self.model}' is installed: {exc}") from exc
        usage={"prompt_tokens":payload.get("prompt_eval_count"),"completion_tokens":payload.get("eval_count")}
        return {"text":payload["message"]["content"],"usage":usage,"latency_seconds":time.perf_counter()-start,"model":payload.get("model",self.model)}

def create_chat_model(backend: str, model: str | None, base_url: str | None=None):
    """Construct a provider client from experiment config."""
    if backend == "ollama": return OllamaGenerator(model=model or "",base_url=base_url)
    if backend == "openai_compatible": return OpenAICompatibleGenerator(model=model,base_url=base_url)
    raise ValueError(f"Unsupported inference backend: {backend}")

def answer_prompt(question: str, chunks: list[dict]) -> list[dict]:
    evidence="\n\n".join(f"[{c['chunk_id']}] {c['text']}" for c in chunks)
    return [{"role":"system","content":"Answer only from supplied evidence. Cite every factual claim with its exact chunk ID. Say when evidence is insufficient."},{"role":"user","content":f"Question: {question}\n\nEvidence:\n{evidence}"}]


class StrictOllamaGenerator(OllamaGenerator):
    """Digest-pinned backend; explicit full-residency checks and no context truncation."""
    def __init__(self, artifact: dict, lifecycle, context: int, max_tokens: int = 1024,
                 seed: int = 17, audit=None):
        super().__init__(artifact["tag"], lifecycle.base_url)
        self.artifact, self.lifecycle = artifact, lifecycle
        self.context, self.max_tokens, self.seed = context, max_tokens, seed
        self.audit = audit
        self.warm_result = lifecycle.warm(artifact, context)
        from generation.token_budget import TokenBudget
        self.token_budget=TokenBudget(artifact,lifecycle)

    def complete(self, messages, temperature=0, json_mode=False):
        from gpu.policy import GPUExecutionError
        # Conservative UTF-8 byte-token upper bound plus explicit template reserve.
        # Reject oversized tasks; never let Ollama silently crop source evidence.
        byte_bound = sum(len(m["content"].encode("utf-8")) for m in messages) + 256
        bound = self.token_budget.count_bound(messages,json_mode)
        if bound + self.max_tokens > self.context:
            raise GPUExecutionError(f"CONTEXT_BUDGET: conservative input bound {bound} + output {self.max_tokens} > {self.context}; evidence was not truncated")
        before = self.lifecycle.placement(self.artifact)
        payload = {"model": self.model, "messages": messages, "stream": False, "keep_alive": "30m",
                   "options": {"temperature": temperature, "seed": self.seed, "top_p": 1,
                               "num_ctx": self.context, "num_predict": self.max_tokens,
                               "num_gpu": 999, "main_gpu": int(self.lifecycle.device.split(":")[1])}}
        if json_mode:
            payload["format"] = json_mode if isinstance(json_mode, dict) else "json"
        started = time.perf_counter()
        from gpu.telemetry import Monitor
        with Monitor(self.lifecycle.uuid) as monitor:
            result = self.lifecycle.api("/api/chat", payload)
        elapsed = time.perf_counter() - started
        after = self.lifecycle.placement(self.artifact)
        response = {"text": result["message"]["content"], "latency_seconds": elapsed,
                    "model": self.model, "digest": self.artifact["digest"],
                    "usage": {"prompt_tokens": result.get("prompt_eval_count"), "completion_tokens": result.get("eval_count")},
                    "load_seconds": result.get("load_duration", 0) / 1e9,
                    "tokens_per_second": result.get("eval_count", 0) / (result.get("eval_duration", 0) / 1e9) if result.get("eval_duration") else None,
                    "placement_before": before, "placement_after": after, "context": self.context,
                    "input_byte_bound": byte_bound,'input_token_bound':bound,'token_budget_method':self.token_budget.method,
                    "done_reason": result.get("done_reason"), "backend": result,
                    "request": payload, "gpu_telemetry": monitor.summary()}
        if self.audit:
            self.audit(response)
        if result.get('prompt_eval_count',0)>bound:
            raise GPUExecutionError('Backend prompt count exceeds validated token budget; task stopped')
        if not response['text'].strip():
            raise ValueError('EMPTY_MODEL_RESPONSE: raw output preserved; task failed')
        if result.get("done_reason") == "length":
            raise ValueError("OUTPUT_TRUNCATED: output token budget exhausted; raw response preserved")
        return response


class StructuredOutputError(ValueError):
    def __init__(self,errors,attempts):
        self.errors,self.attempts=errors,attempts
        super().__init__(f'INVALID_STRUCTURED_OUTPUT after {attempts} attempts: {errors}')


def structured_call(client, messages, validate, attempts=2, schema=None):
    """Bounded JSON/schema recovery. Invalid outputs are technical failures."""
    if attempts < 1 or attempts > 3:
        raise ValueError("Structured recovery permits 1-3 attempts")
    history, errors = list(messages), []
    for attempt in range(attempts):
        try:
            response = client.complete(history, temperature=0, json_mode=schema or True)
            return validate(json.loads(response["text"])), {"attempts": attempt + 1, "parse_errors": errors}
        except (ValueError, TypeError, KeyError) as exc:
            errors.append(f"{type(exc).__name__}: {exc}")
            # A compact repair request avoids repeating an invalid answer/evidence.
            history = list(messages) + [{"role": "user", "content": f"Your previous output failed validation: {str(exc)[:400]}. Return the complete corrected JSON only."}]
    raise StructuredOutputError(errors,attempts)
