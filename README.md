# Cyberspace Presales AI Co-Pilot

I built a local prototype that turns a short presales brief into a draft technical proposal. An ERP brief might call for a rollout plan, while a network brief needs an architecture and a bill of quantities. The goal was to preserve those differences and give a solutions engineer a draft to check.

**22 April 2026** · The [qualitative evaluation](evaluation/test_prompts.md) recorded **8/8 passes for Qwen2.5 7B**, with no unwanted template prefixes observed. This small evaluation did not measure factual accuracy. Current inference and retrieval remain unverified.

**Access** · The training data, company documents, LoRA adapters and GGUF weights are private. This repository provides code, configuration and a [sanitized evidence record](evaluation/evidence.md).

## What I built

I prepared the training examples, fine-tuned both models, exported GGUF weights, configured local inference and retrieval, and evaluated the drafts. I used fine-tuning to teach proposal structure and style. Retrieval supplied reference material for a particular brief.

1. An engineer submitted a brief to one of four AnythingLLM workspaces covering general proposals, education and computer-based testing (CBT), ERP, or infrastructure and security.
2. AnythingLLM retrieved passages from LanceDB and combined them with the brief and workspace instructions.
3. Ollama served a local GGUF model. The resulting draft required an engineer to verify claims, specifications, references and pricing.

## Training and export

The successful v2 runs used **132 training examples** each. The [training history](evaluation/evidence.md#training-history) explains the earlier 93-example reference and the separate failed v1 run.

I used Unsloth QLoRA with 4-bit base weights, model-specific chat templates and loss masking on assistant responses. Each script saves a merged 16-bit model. GGUF conversion was a separate manual step.

| Instruct model and script | LoRA rank | Recorded training loss | Ollama configuration |
|---|---:|---:|---|
| [Qwen2.5 7B](training/v2/train_runpod_qwen25.py) | 16 | [1.4795](training_runs/qwen25_2026-04-22/README.md) | [Q4_K_M](deployment/v2/Modelfile-qwen-v2) |
| [Llama 3.2 3B](training/v2/train_runpod_llama32.py) | 8 | [1.6964](training_runs/llama32_2026-04-22/README.md) | [Q5_K_M](deployment/v2/Modelfile-llama-v2) |

## What worked and what failed

**Template bleed.** Early drafts repeated input labels such as `Category:`. The v2 changes included chat-formatted examples, response-only loss masking, category-specific instructions and varied wording. The changes were evaluated together. The April log reports that Llama passed the three tasks attempted. Only Qwen was evaluated on all eight.

**Retrieval.** A separate [restriction benchmark](evaluation/benchmark_results.md) compared four settings. Unrestricted retrieval led CBT (46/50), while medium restriction led ERP/HRM (66/80). Reported failures included invented testimonials, missing references and underpricing. The [score check](evaluation/evidence.md#retrieval-benchmark) documents a discrepancy in one total.

## Review status · 14 December 2026

| Status | Scope |
|---|---|
| Historically completed | April training and evaluation, GGUF export, local Ollama serving and four retrieval workspaces documented by July 2026. |
| Checked during review | Training configuration, private artifact metadata, published file sizes, model settings and benchmark arithmetic. No model outputs were regenerated. |
| Unverified today | Original workspace prompts and index, the exact settings used for each response, live inference, retrieval and performance. |
| Future work | Preserve approved, redacted output and source traces. A production VM, vLLM concurrency testing and colocation remain proposals. |

To audit the project without weights, compare each script with its linked run summary, read the [evaluation criteria](evaluation/test_prompts.md) and add the benchmark rows. A faithful replay requires the original model and prompts, plus the original index and workspace settings for retrieval.
