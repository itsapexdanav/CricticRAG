"""Acquire official RAGTruth artifacts at an immutable Git revision; never overwrite."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import urllib.request


def acquire(root: Path, revision: str | None = None) -> dict:
    manifest = root / "manifest.json"
    if manifest.exists():
        saved = json.loads(manifest.read_text(encoding="utf-8"))
        for name, digest in saved["sha256"].items():
            if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
                raise ValueError(f"Dataset checksum mismatch: {name}")
        return saved
    if revision is None:
        with urllib.request.urlopen("https://api.github.com/repos/ParticleMedia/RAGTruth/commits/main", timeout=60) as response:
            revision = json.load(response)["sha"]
    if len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
        raise ValueError("Expected immutable 40-character Git revision")
    root.mkdir(parents=True, exist_ok=True)
    hashes = {}
    for name in ("response.jsonl", "source_info.jsonl", "LICENSE", "README.md"):
        remote = f"dataset/{name}" if name.endswith(".jsonl") else name
        url = f"https://raw.githubusercontent.com/ParticleMedia/RAGTruth/{revision}/{remote}"
        print(f"Acquiring {url}", flush=True)
        with urllib.request.urlopen(url, timeout=180) as response:
            content = response.read()
        path = root / name
        if path.exists() and path.read_bytes() != content:
            raise FileExistsError(f"Refusing to overwrite different artifact: {path}")
        if not path.exists():
            with path.open("xb") as sink:
                sink.write(content)
                sink.flush()
                os.fsync(sink.fileno())
        hashes[name] = hashlib.sha256(content).hexdigest()
    saved = {"dataset": "RAGTruth", "repository": "https://github.com/ParticleMedia/RAGTruth",
             "revision": revision, "sha256": hashes,
             "license": "Repository MIT; underlying source material retains its own terms"}
    with manifest.open("x", encoding="utf-8") as sink:
        json.dump(saved, sink, indent=2)
    return saved


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("data/raw/ragtruth"))
    parser.add_argument("--revision")
    args = parser.parse_args()
    print(json.dumps(acquire(args.root, args.revision), indent=2))
