# Llama 3.2 3B Training Run — 2026-04-22

## Summary
- Base model: meta-llama/Llama-3.2-3B-Instruct
- Final training loss: 1.6964
- Target range: 1.0-1.8 PASS
- Training time: 162.3 seconds (2.7 min)
- GPU: NVIDIA A100-SXM4-80GB
- Total steps: 99 (132 samples / batch 4 x 3 epochs)

## LoRA Config
- Rank r: 8
- Alpha: 8
- Dropout: 0.05
- Target modules: q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj
- Trainable parameters: 12,156,928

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
- Instruction marker: <|start_header_id|>user<|end_header_id|>\n\n
- Response marker: <|start_header_id|>assistant<|end_header_id|>\n\n

## Loss Curve
| Step | Loss |
|------|------|
| 5 | 2.2676 |
| 10 | 2.1989 |
| 15 | 2.0813 |
| 20 | 2.0521 |
| 25 | 2.0980 |
| 30 | 1.7041 |
| 35 | 1.9428 |
| 40 | 1.8792 |
| 45 | 1.5133 |
| 50 | 1.5461 |
| 55 | 1.5567 |
| 60 | 1.6009 |
| 65 | 1.4967 |
| 70 | 1.4057 |
| 75 | 1.4002 |
| 80 | 1.4560 |
| 85 | 1.3190 |
| 90 | 1.5472 |
| 95 | 1.5228 |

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
- GGUF: JupiterJil/cyberspace-llama32-3b-gguf (Q5_K_M, 2.32 GB)
- LoRA: JupiterJil/cyberspace-llama32-3b-lora
