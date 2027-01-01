#!/usr/bin/env bash
# Instala os motores do EarShot, do VoiceStudio, do Kokoro e do VoxCPM2 (versão CPU) em ~/tools.
set -euo pipefail
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
T="${TOOLS_DIR:-$HOME/tools}"; mkdir -p "$T"; cd "$T"
export UV_HTTP_TIMEOUT=300
if [ ! -d earshot ]; then git clone -q --depth 1 https://github.com/Leonxlnx/earshot earshot; fi
if [ ! -x earshot/.venv/bin/python ]; then uv venv -q --python 3.13 earshot/.venv; fi
uv pip install -q --python earshot/.venv/bin/python --index-url https://download.pytorch.org/whl/cpu torch
uv pip install -q --python earshot/.venv/bin/python -e "./earshot[listen,measure,images,mcp]"
if [ ! -d voicestudio ]; then git clone -q --depth 1 https://github.com/debpalash/VoiceStudio voicestudio; fi
(cd voicestudio && uv sync -q --frozen --no-dev --no-default-groups --group cpu)
mkdir -p kokoro
if [ ! -x kokoro/.venv/bin/python ]; then uv venv -q --python 3.12 kokoro/.venv; fi
uv pip install -q --python kokoro/.venv/bin/python kokoro-onnx soundfile
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s "kokoro/$f" ] || { curl -fsSL -o "kokoro/$f.part" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f"; mv "kokoro/$f.part" "kokoro/$f"; }
done
cp "$AQUI/kokoro-falar.py" kokoro/falar.py
mkdir -p voxcpm
if [ ! -x voxcpm/.venv/bin/python ]; then uv venv -q --python 3.11 voxcpm/.venv; fi
uv pip install -q --python voxcpm/.venv/bin/python torch==2.10.0 torchaudio==2.10.0 --index-url https://download.pytorch.org/whl/cpu
uv pip install -q --python voxcpm/.venv/bin/python "voxcpm>=2.0.3" soundfile
HF_HUB_DISABLE_XET=1 voxcpm/.venv/bin/python -c "from huggingface_hub import snapshot_download as s; s('openbmb/VoxCPM2',revision='7936080b41163874f38610f46f438e2c0757f9fd',local_dir='voxcpm/model')"
echo "EarShot:     HF_HUB_DISABLE_XET=1 $T/earshot/.venv/bin/earshot doctor"
echo "VoiceStudio: cd $T/voicestudio && HF_HUB_DISABLE_XET=1 .venv/bin/uvicorn main:app --app-dir backend --host 127.0.0.1 --port 3900"
