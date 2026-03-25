"""
merge_runpod.py
===============
Merges the LoRA adapter into the base model and uploads
clean float16 safetensors to HuggingFace.

Run this on RunPod with an RTX A6000 (48GB VRAM, $0.49/hr).
Total cost: ~$0.80 for a 1.5 hour session.

Setup:
  1. Create RunPod account at runpod.io
  2. Deploy GPU Pod: RTX A6000, Pytorch 2.4.0 template
  3. Set Container Disk and Volume Disk to 50GB each
  4. Open JupyterLab and run this script

After this script completes:
  - Delete the RunPod pod (billing stops immediately)
  - Run scripts/convert_to_gguf.py on your local PC
"""

# ── Cell 1: Install dependencies ──────────────────────────
import subprocess
subprocess.run(["pip", "install", "--upgrade", "pip", "-q"], check=True)
subprocess.run([
    "pip", "install",
    "huggingface_hub", "transformers", "peft",
    "safetensors", "accelerate", "-q"
], check=True)
print("Dependencies installed ✓")


# ── Cell 2: Load model and merge adapter ──────────────────
import os, tempfile, torch, json
from huggingface_hub import HfApi, snapshot_download
from safetensors.torch import save_file as safetensors_save_file
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

# Replace with your actual tokens
HF_TOKEN       = "your_hf_read_token_here"
HF_WRITE_TOKEN = "your_hf_write_token_here"

api = HfApi()
ADAPTER_REPO = "JupiterJil/cyberspace-presales"
MERGED_REPO  = "JupiterJil/cyberspace-presales-merged"
SHARD_SIZE   = 2_000_000_000  # 2GB per shard

# Download adapter from HuggingFace
print("Downloading LoRA adapter...")
snapshot_download(
    repo_id   = ADAPTER_REPO,
    local_dir = "/workspace/adapter",
    token     = HF_TOKEN,
)
print("Adapter downloaded ✓")

# Load base model in float16 — NOT 4-bit
# This is critical: loading in float16 avoids bitsandbytes
# metadata tensors that break the GGUF converter
print("Loading base model in float16 (no quantization)...")
model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Meta-Llama-3.1-8B-Instruct",
    dtype      = torch.float16,  # Pure float16 — no bitsandbytes
    device_map = "auto",         # A6000 has 48GB — fits comfortably
    token      = HF_TOKEN,
)
tokenizer = AutoTokenizer.from_pretrained(
    "meta-llama/Meta-Llama-3.1-8B-Instruct",
    token = HF_TOKEN,
)
print(f"Base model loaded ✓ — dtype: {next(model.parameters()).dtype}")

# Apply and merge adapter
# merge_and_unload() mathematically combines LoRA weights into base weights
# After this the adapter is no longer needed — one standalone model
model = PeftModel.from_pretrained(model, "/workspace/adapter")
model = model.merge_and_unload()
print(f"Merge complete ✓ — dtype: {next(model.parameters()).dtype}")

# Verify — should show 0 uint8 tensors and ~16GB total
uint8 = sum(1 for p in model.parameters() if p.dtype == torch.uint8)
total_size = sum(p.nbytes for p in model.parameters())
print(f"uint8 tensors: {uint8}")       # Must be 0
print(f"Total size: {total_size/1e9:.1f} GB")  # Should be ~16GB


# ── Cell 3: Upload shards to HuggingFace ──────────────────
api.create_repo(
    repo_id  = MERGED_REPO,
    repo_type = "model",
    private  = True,
    token    = HF_WRITE_TOKEN,
    exist_ok = True,
)

state_dict   = model.state_dict()
total_shards = max(1, (total_size + SHARD_SIZE - 1) // SHARD_SIZE)
print(f"Uploading {total_shards} shards ({total_size/1e9:.1f} GB total)...")

def upload_shard(shard_dict, idx, total):
    """Upload a single shard to HuggingFace using a temp file.
    Using temp files avoids saving to disk permanently — important
    when disk space is limited."""
    with tempfile.NamedTemporaryFile(suffix=".safetensors", delete=False) as f:
        tmp = f.name
    try:
        safetensors_save_file(shard_dict, tmp, metadata={"format": "pt"})
        api.upload_file(
            path_or_fileobj = tmp,
            path_in_repo    = f"model-{idx:05d}-of-{total:05d}.safetensors",
            repo_id         = MERGED_REPO,
            repo_type       = "model",
            token           = HF_WRITE_TOKEN,
        )
        print(f"  Shard {idx}/{total} ✓ ({os.path.getsize(tmp)/1e9:.1f} GB)")
    finally:
        os.unlink(tmp)  # Delete temp file immediately after upload

keys = list(state_dict.keys())
current_shard, current_size, shard_idx = {}, 0, 1
for key in keys:
    t = state_dict[key]
    if current_size + t.nbytes > SHARD_SIZE and current_shard:
        upload_shard(current_shard, shard_idx, total_shards)
        shard_idx += 1
        current_shard, current_size = {}, 0
    current_shard[key] = t
    current_size += t.nbytes
if current_shard:
    upload_shard(current_shard, shard_idx, shard_idx)
print("All shards uploaded ✓")


# ── Cell 4: Upload config and tokenizer ───────────────────
config = model.config.to_dict()
config.pop("quantization_config", None)  # Remove bitsandbytes config
config["torch_dtype"] = "float16"

with tempfile.TemporaryDirectory() as tmp_dir:
    with open(os.path.join(tmp_dir, "config.json"), "w") as f:
        json.dump(config, f, indent=2)
    tokenizer.save_pretrained(tmp_dir)
    api.upload_folder(
        folder_path     = tmp_dir,
        repo_id         = MERGED_REPO,
        repo_type       = "model",
        token           = HF_WRITE_TOKEN,
        ignore_patterns = ["*.safetensors"],
    )
print("Config and tokenizer uploaded ✓")
print(f"Done ✓ — https://huggingface.co/{MERGED_REPO}")
print("\nYou can now delete the RunPod pod — billing will stop immediately.")
