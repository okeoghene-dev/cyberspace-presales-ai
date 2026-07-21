# Cyberspace Presales AI Co-Pilot

A vertical AI system that generates long-form technical proposals (1,000–3,000 words)
in Cyberspace Limited's authentic company voice. Built on fine-tuned LLMs + RAG,
deployed locally via Ollama and AnythingLLM.

## Current State (July 2026)

Both models fine-tuned, exported, and deployed. RAG layer live with 4 category-specific
workspaces. Zero template bleed confirmed across all 8 qualitative test prompts.

## Architecture

User submits presales brief
↓
AnythingLLM (RAG layer + Chat UI)
4 workspaces: General | EdTech/CBT | ERP | Infrastructure/Security
↓
LanceDB vector store (40 documents, 491 chunks)
↓
Ollama (local inference engine)
↓
Fine-tuned GGUF models
├── cyberspace-qwen25-7b:v2 (Q4_K_M, 4.7GB) ← primary
└── cyberspace-llama32-3b:v2 (Q5_K_M, 2.3GB) ← speed/agent
↓
Proposal output (1,000–3,000 words)


## Tech Stack

| Component | Tool |
|---|---|
| Base models | Qwen 2.5 7B Instruct + Llama 3.2 3B Instruct |
| Fine-tuning | Unsloth LoRA (QLoRA 4-bit) |
| Training environment | RunPod A100-SXM4-80GB |
| Local inference | Ollama (CPU-only on ThinkPad) |
| RAG | AnythingLLM Desktop v1.11.2 + LanceDB |
| Model format | GGUF Q4_K_M (7B) / Q5_K_M (3B) |

## Training Results (v2 — Template Bleed Fixed)

| Model | Base | Final Loss | Training Time | Status |
|---|---|---|---|---|
| Llama 3.2 3B | Llama 3.2 3B Instruct | 1.6964 | 2.7 min | ✅ |
| Qwen 2.5 7B | Qwen 2.5 7B Instruct | 1.4795 | 4.9 min | ✅ |

Target range: 1.0–1.8. Both models within target.

## Dataset (v2)

- **93 records** total (36 real proposals + 49 augmented instruction variants + 8 new)
- Format: ChatML messages (system/user/assistant) — no flat triples
- Zero metadata bleed confirmed (93/93 clean)
- Categories: EdTech/CBT (23), Network/Infra (17), ERP (16), Cybersecurity (14),
  General (9), GRC (5), ERP/HRM Gov (4), Smart City (4), Software/Portal (1)

## What Fixed Template Bleed

Previous run (128 samples, flat triples) produced outputs prefixed with
`Category: X / Sector: Y / Products: Z`. Five fixes applied in v2:

1. Converted to chat format (system/user/assistant messages)
2. Category-specific system prompts as style switches (7 distinct prompts)
3. Metadata embedded as natural language in user messages — zero key-value labels
4. `train_on_responses_only` loss masking (Qwen ChatML + Llama header markers)
5. Varied instruction phrasings across augmented samples (15 distinct templates)

## HuggingFace Repos

| Repo | Contents |
|---|---|
| `JupiterJil/cyberspace-proposals-dataset` | Training dataset v2 (93 records) |
| `JupiterJil/cyberspace-qwen25-7b-gguf` | Q4_K_M GGUF + Modelfile |
| `JupiterJil/cyberspace-llama32-3b-gguf` | Q5_K_M GGUF + Modelfile |
| `JupiterJil/cyberspace-qwen25-7b-lora` | LoRA adapter weights |
| `JupiterJil/cyberspace-llama32-3b-lora` | LoRA adapter weights |

## RAG Configuration

4 AnythingLLM workspaces, each with dedicated documents:

| Workspace | Documents | Similarity Threshold |
|---|---|---|
| General | All 40 docs | Medium 0.50 |
| EdTech/CBT | Company docs + CBT proposals + CBT knowledge base | Medium 0.50 |
| ERP | Company docs + ERP proposals + ERP knowledge base | Medium 0.50 |
| Infrastructure/Security | Company docs + Network/Security/GRC proposals | Medium 0.50 |

Each workspace has: product knowledge base, proposal writing guide, system prompt.

## Ollama Configuration

OLLAMA_NUM_THREADS=4
OLLAMA_MAX_LOADED_MODELS=1
OLLAMA_FLASH_ATTENTION=1
OLLAMA_KV_CACHE_TYPE=q8_0
OLLAMA_KEEP_ALIVE=-1


Modelfile settings: num_ctx=8192, num_predict=6144, temperature=0.4, repeat_penalty=1.1

## Validation Results

8-prompt qualitative test on Qwen 2.5 7B v2:

| Test | Category | Result |
|---|---|---|
| 1 | ERP — Oil & Gas | ✅ Pass |
| 2 | Network — Government | ✅ Pass |
| 3 | CBT — Banking | ✅ Pass |
| 4 | VAPT — Education | ✅ Pass |
| 5 | GRC — Insurance | ✅ Pass |
| 6 | Objection handling | ✅ Pass |
| 7 | Multi-product | ✅ Pass |
| 8 | Section-specific | ✅ Pass |

Zero template bleed across all tests. Category-appropriate structures confirmed.

## Production Roadmap

- [x] Dataset preparation (93 proposals → ChatML JSONL)
- [x] v2 fine-tuning — Llama 3.2 3B (loss 1.70) and Qwen 2.5 7B (loss 1.48)
- [x] GGUF export and local Ollama deployment
- [x] AnythingLLM RAG — 4 category-specific workspaces
- [x] Qualitative validation — 8/8 tests passed, zero template bleed
- [ ] RAG output quality — proposal length consistently 2,500+ words
- [ ] Production VM — RTX 3090, Docker Compose, Ubuntu 22.04
- [ ] vLLM upgrade for 5-user concurrency at ~30 sec/proposal
- [ ] Rack Centre Lagos colocation for Nigerian data sovereignty
- [ ] Next training run — expand to 200+ samples
- [ ] Qwen 3.5 4B evaluation vs current Qwen 2.5 7B

## Project Structure

cyberspace-presales-ai/
├── training/
│ ├── v2/
│ │ ├── train_runpod_llama32.py # Llama 3.2 3B training script (RunPod A100)
│ │ └── train_runpod_qwen25.py # Qwen 2.5 7B training script (RunPod A100)
│ ├── train_kaggle.py # Original Kaggle script (deprecated)
│ └── merge_runpod.py # Original merge script (deprecated)
├── deployment/
│ ├── v2/
│ │ ├── Modelfile-qwen-v2 # Qwen 2.5 7B Ollama Modelfile
│ │ └── Modelfile-llama-v2 # Llama 3.2 3B Ollama Modelfile
│ └── Modelfile # Original Modelfile (deprecated)
├── rag/
│ ├── workspace_prompts/ # System prompts for each workspace
│ ├── product_knowledge/ # Product knowledge base documents
│ └── writing_guides/ # Proposal writing guides per category
├── evaluation/
│ ├── test_prompts.md # 8 qualitative test prompts
│ └── benchmark_results.md # Restriction level benchmark results
├── training_runs/
│ ├── llama32_2026-04-22/ # Llama training metadata and loss curve
│ └── qwen25_2026-04-22/ # Qwen training metadata and loss curve
├── scripts/
│ └── convert_to_gguf.py # Original GGUF script (deprecated)
└── README.md


## Notes

- GGUF and safetensors files are NOT included (too large for GitHub)
- Training data (JSONL) is NOT included (proprietary company documents)
- All model artifacts are on HuggingFace under JupiterJil/
- Previous v1 training (LLaMA 3.1 8B, loss 2.0479) was superseded due to template bleed
