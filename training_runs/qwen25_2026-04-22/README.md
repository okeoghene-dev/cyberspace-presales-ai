# Qwen 2.5 7B Training Run — 2026-04-22

## Summary
- Base model: Qwen/Qwen2.5-7B-Instruct
- Final training loss: 1.4795
- Target range: 1.0-1.8 PASS
- Training time: 296.9 seconds (4.9 min)
- GPU: NVIDIA A100-SXM4-80GB
- Total steps: 99 (132 samples / batch 4 x 3 epochs)

## LoRA Config
- Rank r: 16
- Alpha: 16
- Dropout: 0.05
- Target modules: q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj

## Training Config
- Epochs: 3
- Batch size: 2 per device
- Gradient accumulation steps: 2 (effective batch: 4)
- Learning rate: 2e-4
- LR scheduler: cosine
- Warmup ratio: 0.05
- Weight decay: 0.01
- Optimizer: adamw_8bit
- Max seq length: 4096
- train_on_responses_only: True
- Instruction marker: <|im_start|>user\n
- Response marker: <|im_start|>assistant\n

## Loss Curve
| Step | Loss |
|------|------|
| 5 | 2.2380 |
| 10 | 2.1095 |
| 15 | 1.9850 |
| 20 | 1.9889 |
| 25 | 1.9946 |
| 30 | 1.6400 |
| 35 | 1.8009 |
| 40 | 1.7287 |
| 45 | 1.3349 |
| 50 | 1.3231 |
| 55 | 1.3454 |
| 60 | 1.3406 |
| 65 | 1.1963 |
| 70 | 1.1105 |
| 75 | 1.0914 |
| 80 | 1.1044 |
| 85 | 0.9591 |
| 90 | 1.1590 |
| 95 | 1.1587 |

## Validation (8-prompt qualitative test)
All 8 prompts passed. Zero template bleed.
Category confusion resolved at temperature 0.4 with detailed prompts.

## Environment
- PyTorch: 2.4.0+cu121
- CUDA runtime: 12.1
- Driver: 580.126.16 (CUDA 13.0)
- Unsloth: 2024.11.9
- transformers: 4.46.3
- peft: 0.13.2
- trl: 0.12.1
- bitsandbytes: 0.44.1

## Artifacts
- GGUF: JupiterJil/cyberspace-qwen25-7b-gguf (Q4_K_M, 4.68 GB)
- LoRA: JupiterJil/cyberspace-qwen25-7b-lora
