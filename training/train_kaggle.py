"""
train_kaggle.py
===============
Fine-tunes LLaMA 3.1 8B on Cyberspace Limited proposal data using LoRA.
Designed to run in a Kaggle notebook with T4 GPU (free tier).

Prerequisites (Kaggle secrets):
  - HF_TOKEN: HuggingFace read token (for LLaMA access)
  - HF_WRITE_TOKEN: HuggingFace write token (for saving adapter)

Dataset:
  - Upload proposals_dataset.jsonl to Kaggle as a dataset
  - Dataset path: /kaggle/input/datasets/{username}/cyberspace-proposals-dataset/

Usage:
  1. Create a new Kaggle notebook
  2. Enable GPU accelerator (T4 x2)
  3. Enable internet access
  4. Paste each cell and run in order
"""

# ── Cell 1: Install dependencies ──────────────────────────
import os
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "max_split_size_mb:128"

# Unsloth provides memory-efficient fine-tuning
# Using stable pip release (not source) for reliability
get_ipython().system('pip install "unsloth[kaggle-new] @ git+https://github.com/unslothai/unsloth.git" --quiet')
get_ipython().system('pip install datasets huggingface_hub --quiet')


# ── Cell 2: Verify GPU ─────────────────────────────────────
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"GPU: {torch.cuda.get_device_name(0)}")
print(f"VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")


# ── Cell 3: Load tokens from Kaggle secrets ───────────────
from kaggle_secrets import UserSecretsClient
secrets = UserSecretsClient()
HF_TOKEN = secrets.get_secret("HF_TOKEN")
HF_WRITE_TOKEN = secrets.get_secret("HF_WRITE_TOKEN")

from huggingface_hub import login
login(token=HF_TOKEN)
print("Logged in to HuggingFace ✓")


# ── Cell 4: Load base model with Unsloth ──────────────────
from unsloth import FastLanguageModel

# Load in 4-bit to fit in 15GB T4 VRAM
# Unsloth automatically handles quantization
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = "unsloth/Meta-Llama-3.1-8B-Instruct",
    max_seq_length = 2048,
    dtype = None,            # Auto-detect best dtype
    load_in_4bit = True,     # 4-bit quantization to fit in T4
    token = HF_TOKEN,
)
print("Base model loaded ✓")


# ── Cell 5: Configure LoRA adapter ────────────────────────
# LoRA adds small trainable layers alongside frozen base model weights
# Only 0.52% of parameters are trained — much faster and cheaper
model = FastLanguageModel.get_peft_model(
    model,
    r = 16,               # LoRA rank — higher = more capacity but more memory
    target_modules = [    # Which attention layers to adapt
        "q_proj", "k_proj", "v_proj", "o_proj",
        "gate_proj", "up_proj", "down_proj"
    ],
    lora_alpha = 32,      # Scaling factor for LoRA updates
    lora_dropout = 0.05,  # Dropout for regularization
    bias = "none",        # Don't train bias terms
    use_gradient_checkpointing = "unsloth",
    random_state = 42,
)
print(f"LoRA configured ✓")
print(f"Trainable parameters: {sum(p.numel() for p in model.parameters() if p.requires_grad):,}")


# ── Cell 6: Load and prepare training dataset ─────────────
from datasets import load_dataset

# Dataset should be uploaded to Kaggle beforehand
DATASET_PATH = "/kaggle/input/datasets/okejil/cyberspace-proposals-dataset/proposals_dataset.jsonl"

dataset = load_dataset("json", data_files=DATASET_PATH, split="train")
print(f"Dataset loaded: {len(dataset)} examples")

# Format each example using the chat template
# Each JSONL record has: instruction, input, output
def format_example(example):
    messages = [
        {"role": "system", "content": example["instruction"]},
        {"role": "user",   "content": example["input"]},
        {"role": "assistant", "content": example["output"]},
    ]
    text = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=False
    )
    return {"text": text}

dataset = dataset.map(format_example, remove_columns=dataset.column_names)
print(f"Dataset formatted ✓")
print(f"Sample:\n{dataset[0]['text'][:300]}...")


# ── Cell 7: Train ──────────────────────────────────────────
from trl import SFTTrainer, SFTConfig

trainer = SFTTrainer(
    model = model,
    processing_class = tokenizer,
    train_dataset = dataset,
    dataset_text_field = "text",
    args = SFTConfig(
        max_seq_length = 2048,
        dataset_num_proc = 2,
        packing = False,
        per_device_train_batch_size = 2,
        gradient_accumulation_steps = 4,
        warmup_steps = 5,
        num_train_epochs = 3,
        learning_rate = 2e-4,
        fp16 = not torch.cuda.is_bf16_supported(),
        bf16 = torch.cuda.is_bf16_supported(),
        logging_steps = 5,
        optim = "adamw_8bit",
        weight_decay = 0.01,
        lr_scheduler_type = "linear",
        seed = 42,
        output_dir = "/kaggle/working/outputs",
    ),
)

trainer_stats = trainer.train()
print(f"Training complete ✓")
print(f"Final loss: {trainer_stats.training_loss:.4f}")


# ── Cell 8: Save adapter to HuggingFace ───────────────────
# Save only the LoRA adapter weights (~160MB) not the full model
ADAPTER_REPO = "JupiterJil/cyberspace-presales"

model.push_to_hub(ADAPTER_REPO, token=HF_WRITE_TOKEN)
tokenizer.push_to_hub(ADAPTER_REPO, token=HF_WRITE_TOKEN)
print(f"Adapter saved to HuggingFace: {ADAPTER_REPO} ✓")
