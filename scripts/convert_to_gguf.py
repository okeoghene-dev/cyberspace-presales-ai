"""
convert_to_gguf.py
==================
Downloads the merged float16 model from HuggingFace,
converts it to GGUF Q4_K_M format, and registers it with Ollama.

Run this script ONCE on your local Windows PC after merge_runpod.py completes.

Requirements:
  - Ollama installed (https://ollama.com)
  - Python 3.10+
  - ~35GB free disk space (22GB download + 12GB F16 intermediate + 5GB final GGUF)
  - pip install huggingface_hub transformers gguf sentencepiece

Usage:
  python scripts/convert_to_gguf.py

After completion:
  ollama run cyberspace-presales
"""

import os
import sys
import subprocess
from pathlib import Path

# ── Configuration — update these paths for your machine ───
HF_REPO        = "JupiterJil/cyberspace-presales-merged"
BASE_DIR       = Path(__file__).parent.parent
DOWNLOAD_DIR   = str(BASE_DIR / "hf_model")
LLAMA_CPP_DIR  = str(BASE_DIR / "llama.cpp")
GGUF_OUTPUT    = str(BASE_DIR / "cyberspace-presales.gguf")
MODELFILE_PATH = str(BASE_DIR / "deployment" / "Modelfile")
OLLAMA_EXE     = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Programs', 'Ollama', 'ollama.exe')
# ───────────────────────────────────────────────────────────

print("\n" + "="*55)
print("STEP 1: HuggingFace Authentication")
print("="*55)
HF_TOKEN = input("Paste your HuggingFace READ token: ").strip()

from huggingface_hub import login, snapshot_download
login(token=HF_TOKEN)
print("Logged in ✓")

print("\n" + "="*55)
print("STEP 2: Downloading merged model (~22GB)")
print("This will use local cache on repeat runs")
print("="*55)

os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# Check for existing clean 9-shard set
local_shards = [f for f in os.listdir(DOWNLOAD_DIR) if f.endswith('.safetensors')]
if len(local_shards) >= 9:
    print(f"Found {len(local_shards)} local shards — skipping download ✓")
else:
    print(f"Downloading from HuggingFace...")
    snapshot_download(
        repo_id       = HF_REPO,
        local_dir     = DOWNLOAD_DIR,
        token         = HF_TOKEN,
        ignore_patterns = ["*.md", ".gitattributes", "*-of-00003*"],
    )
    print("Download complete ✓")

print("\n" + "="*55)
print("STEP 3: Setting up llama.cpp converter")
print("="*55)

CONVERT_SCRIPT = os.path.join(LLAMA_CPP_DIR, "convert_hf_to_gguf.py")
if not os.path.exists(CONVERT_SCRIPT):
    print("Cloning llama.cpp (converter scripts only)...")
    subprocess.run([
        "git", "clone", "--depth", "1",
        "https://github.com/ggerganov/llama.cpp",
        LLAMA_CPP_DIR
    ], check=True)
    subprocess.run([
        sys.executable, "-m", "pip", "install",
        "sentencepiece", "transformers", "gguf", "protobuf", "--quiet"
    ], check=True)
    print("llama.cpp ready ✓")
else:
    print("llama.cpp already present ✓")

print("\n" + "="*55)
print("STEP 4: Converting to GGUF (two-step process)")
print("="*55)

# Step 4a — Convert safetensors → F16 GGUF
# F16 is lossless but large (~12GB). This is an intermediate file.
F16_OUTPUT = GGUF_OUTPUT.replace(".gguf", "-f16.gguf")
print("Step 4a — Safetensors → F16 GGUF (lossless, ~15 mins on CPU)...")
subprocess.run([
    sys.executable, CONVERT_SCRIPT,
    DOWNLOAD_DIR,
    "--outfile", F16_OUTPUT,
    "--outtype", "f16"
], check=True)
print(f"F16 GGUF created ✓ ({os.path.getsize(F16_OUTPUT)/1e9:.1f} GB)")

# Step 4b — Quantize F16 → Q4_K_M GGUF
# Q4_K_M uses 4-bit weights with K-quant method (medium quality)
# Shrinks ~12GB down to ~4.7GB with minimal quality loss
print("\nStep 4b — F16 GGUF → Q4_K_M GGUF (quantizing, ~10 mins)...")
LLAMA_QUANTIZE = os.path.join(LLAMA_CPP_DIR, "build", "bin", "llama-quantize.exe")

if not os.path.exists(LLAMA_QUANTIZE):
    import urllib.request, zipfile
    print("Downloading pre-built llama-quantize.exe...")
    LLAMA_ZIP_URL = "https://github.com/ggerganov/llama.cpp/releases/download/b4957/llama-b4957-bin-win-noavx-x64.zip"
    LLAMA_ZIP_PATH = os.path.join(LLAMA_CPP_DIR, "llama-bin.zip")
    BIN_DIR = os.path.join(LLAMA_CPP_DIR, "build", "bin")
    os.makedirs(BIN_DIR, exist_ok=True)
    urllib.request.urlretrieve(LLAMA_ZIP_URL, LLAMA_ZIP_PATH)
    with zipfile.ZipFile(LLAMA_ZIP_PATH, 'r') as z:
        z.extractall(BIN_DIR)
    os.remove(LLAMA_ZIP_PATH)
    print("llama-quantize.exe ready ✓")

subprocess.run([LLAMA_QUANTIZE, F16_OUTPUT, GGUF_OUTPUT, "Q4_K_M"], check=True)
os.remove(F16_OUTPUT)
print(f"Q4_K_M GGUF created ✓ ({os.path.getsize(GGUF_OUTPUT)/1e9:.1f} GB)")
print("F16 intermediate deleted ✓")

print("\n" + "="*55)
print("STEP 5: Registering with Ollama")
print("="*55)

# Write Modelfile — tells Ollama which GGUF to use and what system prompt to apply
os.makedirs(os.path.dirname(MODELFILE_PATH), exist_ok=True)
modelfile = f"""FROM {GGUF_OUTPUT}

SYSTEM You are a Senior Solutions Architect at Cyberspace Limited, a leading Nigerian ICT and software solutions company. Generate professional technical proposals based on customer requirements, matching Cyberspace's company tone, structure, and technical depth. If budget or pricing information is not provided, ask the client for their budget range before finalising the commercials section.

PARAMETER temperature 0.7
PARAMETER top_p 0.9
PARAMETER num_predict 2048
PARAMETER stop "### Instruction:"
PARAMETER stop "### Input:"
"""
with open(MODELFILE_PATH, 'w') as f:
    f.write(modelfile)
print("Modelfile written ✓")

subprocess.run([OLLAMA_EXE, "create", "cyberspace-presales", "-f", MODELFILE_PATH], check=True)
print("Model registered with Ollama ✓")

print("\n" + "="*55)
print("ALL DONE ✓")
print("="*55)
print("\nTest your model:")
print("  ollama run cyberspace-presales")
