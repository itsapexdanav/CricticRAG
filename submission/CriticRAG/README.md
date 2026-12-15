# CriticRAG

Evidence-grounded atomic verification for exploratory hallucination detection and mitigation.

E8 (ordinary Qwen3) is the primary frozen method; E9 is the structured comparison. The pinned MiniCheck T5 specialist is the external grounding baseline. Results are exploratory: semantic qualification failed and genuine human adjudication remains pending.

## Setup

Use Python3.11, a working NVIDIA CUDA driver, Ollama, and the pinned available models. The original experiment used an RTX3050Laptop6GiB, CUDA12.8/PyTorch2.7.1. Install dependencies with:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Installation on a fresh host has not been tested. Model weights are deliberately excluded. Reuse the exact artifacts recorded in results/finalization/protocol.json. For this local export, set `CRITICRAG_ARTIFACT_ROOT` to the original workspace when using its MiniCheck cache; exact tokenizer metadata is bundled. Hugging Face authentication and evaluation-only acceptance are required for official LLM-AggreFact downloads. Never store credentials in this project.

## Commands

Run from this directory with its Python environment:

```powershell
python main.py check-gpu
python main.py prepare-data --dataset ragtruth
python main.py prepare-data --dataset llm-aggrefact
python main.py evaluate --dataset ragtruth --population pilot --method all
python main.py evaluate --dataset ragtruth --population final --method all
python main.py evaluate --dataset llm-aggrefact --population development --method all
python main.py evaluate --dataset llm-aggrefact --population test --method all
python main.py aggregate --dataset all
python main.py report
python main.py dashboard
python main.py test
```

These entry points are implemented. Evaluation uses exact manifests and skips completed claims; it never silently changes populations or crops source evidence. Completed-run resume is validated separately from a clean-host installation. Original RAGTruth inputs/annotations and official LLM-AggreFact labels are already frozen in the bundled manifests and selected data artifacts. Methods may also be selected individually with `--method E8`, `E9` or `MiniCheck`; `reference` is RAGTruth-only.

## Reading results

`results/finalization/evaluations` separates RAGTruth pilot/final and LLM-AggreFact development/test. The latter excludes RAGTruth and is a balanced sample, not an official leaderboard run. Original-human span metrics and unvalidated automated-reference correction metrics are labelled separately. LLM-AggreFact directly evaluates verification; it does not validate corrected-answer preservation. Abstention and invalid predictions count as unsuccessful in full-population accuracy and remain explicit in selective coverage.

The simple methodology/metrics PDF and editable source are in docs/. The six-page dashboard reads saved results only. Historical FiQA, rejected phases, raw outputs and source snapshots remain in the separate research archive, outside this clean project. Full recovery backups also retain the original local runtime; they are not part of the submission ZIP.
