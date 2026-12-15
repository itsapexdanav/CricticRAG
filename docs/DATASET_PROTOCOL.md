> Historical Phase1/1.5 document. Active Phase1.6 research uses RAGTruth only; see RAGTRUTH_EXPERIMENTAL_PROTOCOL.md and METHODOLOGY_V3.md. Pilot/final execution remains unauthorized.

# Dataset protocol and manifests

Date: 2026-12-06. Dataset acquisition/validation completed; final outcomes must not be used for tuning.

FiQA source is the official BEIR distribution. Local archive MD5 is `17918ed23cd04fb15047f73e6c3bd9d9`; counts are 57,638 corpus records, 6,648 queries and 5,500/500/648 train/dev/test qrel queries. Full corpus remains available for every retrieval condition. Missing qrel IDs now fail validation. Qrels denote retrieval relevance, not answer or claim truth.

RAGTruth was acquired from `ParticleMedia/RAGTruth` at revision `c103204b9ce28d6bbad859304bf30de72b8ed8fe`. Its local `data/raw/ragtruth/manifest.json` records SHA-256 hashes of the original response/source files, README and repository MIT license. Underlying source-text rights remain distinct. Validation found 17,790 responses, 2,965 sources, 14,289 hallucination spans, 15,090 train and 2,700 test responses, no annotation-substring mismatches and no source group crossing official splits. QA, Summary and Data2txt are included; original quality, `implicit_true`, `due_to_null`, generation metadata and annotation types are preserved. These labels concern source faithfulness and must not all be described as factual falsehood.

`data/manifests/phases-v2.1.json` is the active deterministic manifest: sorted IDs, seed 17, source-group selection with round-robin task stratification. FiQA smoke/pilot use disjoint dev queries; final uses test queries excluding historically inspected IDs. RAGTruth smoke/pilot use disjoint train source groups and final uses test source groups. Select one response per chosen RAGTruth source group. Dataset content hashes, sampling method, record/group IDs, splits and checksum are recorded. The earlier v2 manifest is preserved as acquisition history; it is not a second experiment population.

Exact sizes per dataset are smoke 5, pilot 25 and final 150: 360 planned unique records in total. Failed/difficult records must not be silently replaced. The approved human-review subset is **50 FiQA and 50 RAGTruth final records**, selected reproducibly in the manifest before final outcomes. This supersedes the earlier Phase 0 proposal of 30 final FiQA reviews. Actual human labels remain pending.

RAGTruth predictions map to original-response character spans, never to fresh generated answers. Span metrics use interval unions and exact matches separately. Atomic propositions sharing a sentence can share a source span, so span predictions can be broader than the annotated hallucination; this limitation must be measured, not hidden. Source/offset validity is necessary but does not prove extraction completeness or semantic fidelity.

Sources: [BEIR](https://github.com/beir-cellar/beir), [RAGTruth schema](https://github.com/ParticleMedia/RAGTruth), [repository license](https://github.com/ParticleMedia/RAGTruth/blob/main/LICENSE).
