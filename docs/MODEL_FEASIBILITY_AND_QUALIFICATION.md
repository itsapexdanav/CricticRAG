# Model feasibility and qualification — Phase 1.7


## Bounded candidate rationale

The one new candidate is MiniCheck-Flan-T5-Large, motivated by unsupported synthesis and instruction-verifier/DeBERTa disagreements. The [original paper](https://aclanthology.org/2024.emnlp-main.499/) evaluates a compact specialized grounding model; those published results are not reproduced by this development experiment. Its [official model card](https://huggingface.co/lytang/MiniCheck-Flan-T5-Large) specifies binary sentence support and an MIT license. Local revision is96eafd01cee2d16cf81aaa2fb226b14f422a37b3; downloaded file hashes are pinned. Actual loaded parameters:783,150,080. No package upgrades were installed.

The [official implementation](https://github.com/Liyan06/MiniCheck/blob/main/minicheck/inference.py) supplies the predict-prefix, document/EOS/claim convention and decoder class-token comparison. This project computes both logits and softmax on CUDA, uses bfloat16/batch1 and explicit2048-token covering windows with 64-token overlap, rejecting any budget overflow. All 234 pairs needed only one window in this population. Fixed support>.5is uncalibrated; binary non-support cannot distinguish contradiction, missing information or uncertainty.


## Hardware feasibility matrix

| Configuration | Residency/context | Status and limits |

|---|---|---|

|Qwen3 4B Q4_K_M / Gemma3 4B Q4_K_M|One model at a time;8192context/1024output (answer768)|Measured fullGPU before/after all 200 new LLM calls; upstream advertised context is not locally qualified|

|MiniCheck T5,783M bfloat16|About1.46 GiB parameter storage plus activations;2048input,batch1|Measured all CUDA parameters/buffers;234forwards; sampled device peak3.14 GiB|

|Previous DeBERTa MiniCheck|SingleGPU sequential|Phase 1.6 measurements reused; no repeated inference|

|Bespoke MiniCheck7B/roughly8B card size, BF16|Weights alone roughly15 GiB before runtime/KV|Not feasible unquantized on 6 GiB; not downloaded or executed|

|Quantized larger verifier|4-bit weight arithmetic is only a lower-bound estimate|Runtime/backend support, KV and fullGPU placement unverified; no forced CPU offload|

|Several independent6 GiB GPUs|Data-parallel independent requests may fit one model per device|Memory does not automatically pool; topology/hosts unverified, laboratory execution forbidden|

|Tensor/pipeline parallelism|Needs compatible kernels/model partitioning, host RAM and adequate interconnect|No implementation or throughput claim; multiple GPUs alone establish none of these requirements|

Bespoke’s [official card](https://huggingface.co/bespokelabs/Bespoke-MiniCheck-7B) lists CC BY-NC4.0 and a32Kdocument regime; its published throughput uses different hardware. No local feasibility or superiority is inferred. Current RTX3050Laptop has6 GiB; independent GPUs cannot be treated as one large device. CPU remains for tokenization/I/O/orchestration/bookkeeping; computational model tensors stay on CUDA.


## Fresh frozen qualification

Sixteen development and32 qualification cases use different scenarios and constructions across16categories, rather than merely changed names/numbers. Expected labels and critical definitions were frozen before inference; independent review is unavailable and all labels remain provisional. The four-state gate is>=95%accuracy, zero critical errors, zero invalid. Binary T5 receives a separate collapsed support test and cannot meet a four-state contract.

|Candidate/contract|Development|Qualification|Critical errors|Invalid|Numerical gate|

|---|---|---|---|---|---|

|qwen-qualification/four_state|8/16|24/32|7|0|False|

|gemma-qualification/four_state|10/16|24/32|6|0|False|

|E16/binary_support_non_support|12/16|26/32|1|0|False|


All tested candidates fail. No prompt tuning follows these failures, no larger-model sweep is run, and binary confidence is not a calibrated probability. Independent fixture reviewers have48 semantic and30 answer review items prepared, with zero actual reviews. Further capability development requires independently reviewed criteria and a justified new mechanism or hardware configuration, not indefinite local optimization.
