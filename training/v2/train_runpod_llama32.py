"""
Cyberspace Presales AI — Llama 3.2 3B Training Script (v2)
RunPod A100-SXM4-80GB | PyTorch 2.4.0+cu121 | Unsloth 2024.11.9

Template bleed fix applied:
- ChatML chat format (system/user/assistant messages)
- train_on_responses_only with Llama header markers
- Category-specific system prompts as style switches
- Natural language metadata in user messages

Dataset: JupiterJil/cyberspace-proposals-dataset
File: proposals_dataset_v2_augmented.jsonl (93 records)
"""

import os
import torch
from datasets import load_dataset
from unsloth import FastLanguageModel
from unsloth.chat_templates import get_chat_template, train_on_responses_only
from trl import SFTTrainer, SFTConfig
from transformers import DataCollatorForSeq2Seq
from huggingface_hub import login

# ── Auth ──────────────────────────────────────────────────────────────────────
HF_TOKEN = os.environ.get("HF_TOKEN", "")
login(token=HF_TOKEN)

# ── Config ────────────────────────────────────────────────────────────────────
MODEL_NAME    = "unsloth/Llama-3.2-3B-Instruct"
MAX_SEQ_LEN   = 4096
OUTPUT_DIR    = "/workspace/llama32-outputs"
HF_REPO       = "JupiterJil/cyberspace-llama32-3b-lora"

# ── Dataset ───────────────────────────────────────────────────────────────────
dataset = load_dataset(
    "JupiterJil/cyberspace-proposals-dataset",
    data_files="proposals_dataset_v2_augmented.jsonl",
    split="train"
)
print(f"Records: {len(dataset)}")

# Bleed validation
bleed = sum(
    1 for r in dataset
    if any(t in r["messages"][1]["content"]
           for t in ["Category:", "Products:", "Client Requirements:"])
)
assert bleed == 0, f"TEMPLATE BLEED: {bleed} records"
print("Bleed check: PASS")

# ── Model + LoRA ──────────────────────────────────────────────────────────────
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name=MODEL_NAME,
    max_seq_length=MAX_SEQ_LEN,
    dtype=None,
    load_in_4bit=True,
    fix_tokenizer=False,
)

tokenizer = get_chat_template(tokenizer, chat_template="llama-3.1")

model = FastLanguageModel.get_peft_model(
    model,
    r=8, lora_alpha=8, lora_dropout=0.05,
    target_modules=["q_proj","k_proj","v_proj","o_proj",
                    "gate_proj","up_proj","down_proj"],
    bias="none",
    use_gradient_checkpointing="unsloth",
    random_state=3407,
)

# ── Format ────────────────────────────────────────────────────────────────────
def format_sample(examples):
    return {"text": [
        tokenizer.apply_chat_template(c, tokenize=False, add_generation_prompt=False)
        for c in examples["messages"]
    ]}

formatted = dataset.map(format_sample, batched=True)

# ── Trainer ───────────────────────────────────────────────────────────────────
data_collator = DataCollatorForSeq2Seq(
    tokenizer=tokenizer, padding="longest",
    pad_to_multiple_of=8, return_tensors="pt",
)

trainer = SFTTrainer(
    model=model, tokenizer=tokenizer,
    train_dataset=formatted,
    dataset_num_proc=2, packing=False,
    data_collator=data_collator,
    args=SFTConfig(
        per_device_train_batch_size=2,
        gradient_accumulation_steps=2,
        warmup_ratio=0.05,
        num_train_epochs=3,
        learning_rate=2e-4,
        bf16=torch.cuda.is_bf16_supported(),
        fp16=not torch.cuda.is_bf16_supported(),
        logging_steps=5,
        optim="adamw_8bit",
        weight_decay=0.01,
        lr_scheduler_type="cosine",
        seed=3407,
        output_dir=OUTPUT_DIR,
        report_to="none",
        max_seq_length=MAX_SEQ_LEN,
        dataset_text_field="text",
    ),
)

# CRITICAL: response-only loss masking — THE BLEED FIX
trainer = train_on_responses_only(
    trainer,
    instruction_part="<|start_header_id|>user<|end_header_id|>\n\n",
    response_part="<|start_header_id|>assistant<|end_header_id|>\n\n",
)

stats = trainer.train()
print(f"Final loss: {stats.training_loss:.4f}")
print(f"Training time: {stats.metrics['train_runtime']:.1f}s")

# ── Export ────────────────────────────────────────────────────────────────────
model.save_pretrained_merged(
    "/workspace/cyberspace-llama32-3b-merged",
    tokenizer, save_method="merged_16bit",
)
print("Merged model saved. Run manual GGUF export via llama.cpp.")
