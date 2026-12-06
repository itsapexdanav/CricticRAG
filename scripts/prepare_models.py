"""Explicit, progressive model acquisition. No inference or automatic candidate sweep."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import urllib.request

LLMS = {
    "generator": "qwen2.5:3b-instruct-q4_K_M",
    "extractor": "phi3.5:3.8b-mini-instruct-q4_K_M",
    "critic": "llama3.2:3b-instruct-q4_K_M",
    "evaluator": "gemma2:2b-instruct-q4_K_M",
    "secondary": "mistral:7b-instruct-v0.3-q4_K_M",
}
ENCODERS = {
    "embedding": "BAAI/bge-base-en-v1.5",
    "reranker": "BAAI/bge-reranker-base",
    "nli": "cross-encoder/nli-deberta-v3-base",
}


def request(path: str, body: dict | None = None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request("http://127.0.0.1:11434" + path, data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=3600) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--role", required=True, choices=list(LLMS) + list(ENCODERS))
    parser.add_argument("--tag", help="Explicit alternative Ollama candidate tag; latest is prohibited")
    parser.add_argument("--output", type=Path, help="Separate candidate metadata path")
    args = parser.parse_args()
    root = Path("configs/model_artifacts")
    root.mkdir(parents=True, exist_ok=True)
    target = args.output or root / f"{args.role}.json"
    if not target.resolve().is_relative_to((Path.cwd()/'configs').resolve()):
        raise ValueError('Artifact metadata must remain inside project configs/')
    target.parent.mkdir(parents=True, exist_ok=True)
    existing=json.loads(target.read_text(encoding='utf-8')) if target.exists() else None
    if args.role in LLMS:
        tag = args.tag or (existing['tag'] if existing else LLMS[args.role])
        if ':' not in tag or tag.endswith(':latest'):
            raise ValueError('Use an explicit version/quantization tag')
        print(f"Explicitly acquiring {args.role}: {tag}", flush=True)
        installed=next((model for model in request('/api/tags')['models'] if model['name']==tag),None)
        if installed is None:
            request("/api/pull", {"model": tag, "stream": False})
        item = next(m for m in request("/api/tags")["models"] if m["name"] == tag)
        if existing and existing.get('digest')!=item['digest']:
            raise ValueError('Installed/pulled digest differs from pinned artifact; review upstream drift')
        show = request("/api/show", {"model": tag})
        record = {"role": args.role, "tag": tag, "digest": item["digest"],
                  "details": item["details"], "model_info": show["model_info"],
                  "license": show.get("license"), "parameters": show.get("parameters"),
                  "template": show.get("template"), "size_bytes": item["size"]}
    else:
        from huggingface_hub import HfApi, snapshot_download
        repo = ENCODERS[args.role]
        info = HfApi().model_info(repo,revision=existing['revision'] if existing else None)
        destination=Path(existing['local_path']) if existing else Path('.cache/checkpoints')/args.role/info.sha
        if not destination.resolve().is_relative_to((Path.cwd()/'.cache').resolve()):
            raise ValueError('Model download must remain in the project cache')
        path = snapshot_download(repo, revision=info.sha, local_dir=destination,
                                 max_workers=1,
                                 allow_patterns=["*.json", "*.txt", "*.model", "*.safetensors", "*.md", "LICENSE*"],
                                 ignore_patterns=["onnx/*", "openvino/*"])
        record = {"role": args.role, "repo": repo, "revision": info.sha,
                  "license": (info.card_data or {}).get("license"),
                  "local_path": existing['local_path'] if existing else str(Path(path).relative_to(Path.cwd())) if Path(path).is_absolute() else path}
    if target.exists() and json.loads(target.read_text(encoding="utf-8")) != record:
        raise FileExistsError(f"Artifact changed; review before replacing {target}")
    target.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in record.items() if k not in {"license", "template", "model_info"}}, indent=2))


if __name__ == "__main__":
    main()
