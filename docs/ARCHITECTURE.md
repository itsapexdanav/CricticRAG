# Phase 1 architecture

```mermaid
flowchart TD
  M[Seeded, checksummed phase manifests] --> D[Dataset adapter]
  D -->|FiQA| R[CUDA BM25 + BGE embeddings/search + CUDA RRF]
  R --> K[Sequential CUDA reranker]
  K --> G[One immutable generated draft]
  D -->|RAGTruth| O[Original response and source context]
  G --> S[Transactional stage store]
  O --> S
  S --> X[Semantic atomic extraction and source offsets]
  X --> C[Primary evidence critic]
  C --> N[Windowed CUDA NLI and semantic citations]
  N --> A[Saved correction decisions or explicit abstention]
  X --> B[Original baseline answer]
  A --> E[Blinded independent claim and answer evaluation]
  B --> E
  E --> P[Paired metrics, dataset-separated exports and figures]
  P --> U[Saved-result Streamlit dashboard]
```

`gpu/` owns device checks, model lifecycle and sampled NVML evidence. A single lifecycle stage owns one large model at a time; LLM stages are grouped across records and unload before the next model. `experiments/storage.py` commits immutable stage payloads to SQLite with checksums, full synchronization and per-attempt events. Raw model requests/responses are stored before parsing. Derived JSON/JSONL/CSV/LaTeX/figures are separate from inference checkpoints.

`pipeline/schemas.py` validates frozen drafts, evidence, source-aligned claims and five-state judgments. Existing retrieval modules were upgraded directly. `critic/verifier.py` preserves historical three-state behavior; `critic/verification.py` implements the v2 contract. `pipeline/paired.py` centralizes branch and population mapping. CLI `experiments.run_rag` selects the paired runner unless historical execution is explicitly requested.

`distributed/` provides an authenticated, loopback controller and persistent leased queue plus opt-in worker tasks. It is an interface for future deployment; the smoke run does not depend on it. `dashboard/` imports saved-data and analysis helpers only and never starts inference from navigation.
