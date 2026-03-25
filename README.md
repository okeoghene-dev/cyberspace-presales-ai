# Cyberspace Presales AI Co-Pilot

A fine-tuned LLaMA 3.1 8B model for generating professional IT solution proposals, trained on Cyberspace Limited's real presales documents.

## What This Project Does

This project fine-tunes Meta's LLaMA 3.1 8B Instruct model using LoRA (Low-Rank Adaptation) on 32 real technical proposals from Cyberspace Limited — a Nigerian ICT solutions company. The result is a model that generates tailored proposals matching the company's voice, structure, and product knowledge.

## Architecture

```
Training Data (32 proposals)
        ↓
LoRA Fine-Tuning on Kaggle (free GPU)
        ↓
Merge adapter + base model on RunPod (RTX A6000)
        ↓
Convert to GGUF (Q4_K_M quantization)
        ↓
Serve locally via Ollama
```

**Fine-Tuning + RAG split:**
- Fine-tuning captures tone, proposal structure, and company voice
- RAG (Phase 2) will handle dynamic content like pricing, product specs, and templates

## Tech Stack

| Component | Tool |
|-----------|------|
| Base model | LLaMA 3.1 8B Instruct |
| Fine-tuning | Unsloth + LoRA (r=16, alpha=32) |
| Training environment | Kaggle (free T4 GPU) |
| Merge environment | RunPod (RTX A6000, 48GB VRAM) |
| Local serving | Ollama |
| Model format | GGUF Q4_K_M |

## Quick Start

### Prerequisites
- [Ollama](https://ollama.com) installed
- Python 3.10+
- ~10GB disk space

### Run the model locally

```bash
# Pull base model
ollama pull llama3.1:8b

# Convert and register fine-tuned model
python scripts/convert_to_gguf.py

# Chat with the model
ollama run cyberspace-presales
```

## Project Structure

```
cyberspace-presales-ai/
├── training/
│   ├── train_kaggle.py          # Full training notebook (run on Kaggle)
│   └── merge_runpod.py          # Merge adapter + base model (run on RunPod)
├── deployment/
│   └── Modelfile                # Ollama model configuration
├── scripts/
│   └── convert_to_gguf.py       # Download merged model and convert to GGUF
└── README.md
```

## Training Details

- **Dataset:** 32 JSONL instruction-response pairs from real Cyberspace proposals
- **Base model:** `unsloth/Meta-Llama-3.1-8B-Instruct`
- **LoRA rank:** r=16, alpha=32, dropout=0.05
- **Target modules:** q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj
- **Trainable parameters:** 41,943,040 (0.52% of total)
- **Training:** 3 epochs, final loss: 2.0479
- **Training time:** ~15 minutes on Kaggle T4 GPU

## Model Output Example

> **Input:** A mid-sized Nigerian bank with 8 branches needs a network security upgrade. Budget is 25 million naira.

> **Output:** A full structured proposal including Executive Summary, Scope of Work, Technical Solution, Bill of Quantities with Naira pricing, Implementation Timeline, and Why Cyberspace section.

## Roadmap

- [x] Dataset preparation (32 proposals → JSONL)
- [x] Fine-tuning with LoRA on Kaggle
- [x] Model merge and GGUF conversion
- [x] Local deployment via Ollama
- [ ] Phase 2: RAG layer with ChromaDB
- [ ] Phase 3: Word/PPT/PDF output generation
- [ ] Phase 4: Gradio chat interface

## Notes

- The GGUF and safetensors model files are NOT included in this repo (too large)
- The merged model is stored privately at `JupiterJil/cyberspace-presales-merged` on HuggingFace
- Training data is not included as it contains proprietary company documents
