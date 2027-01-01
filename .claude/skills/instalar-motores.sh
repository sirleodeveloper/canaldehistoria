#!/usr/bin/env bash
# Instala os motores do EarShot e do VoiceStudio (versão CPU) em ~/tools.
set -euo pipefail
T="${TOOLS_DIR:-$HOME/tools}"; mkdir -p "$T"; cd "$T"
export UV_HTTP_TIMEOUT=300
if [ ! -d earshot ]; then git clone -q --depth 1 https://github.com/Leonxlnx/earshot earshot; fi
if [ ! -x earshot/.venv/bin/python ]; then uv venv -q --python 3.13 earshot/.venv; fi
uv pip install -q --python earshot/.venv/bin/python --index-url https://download.pytorch.org/whl/cpu torch
uv pip install -q --python earshot/.venv/bin/python -e "./earshot[listen,measure,images,mcp]"
if [ ! -d voicestudio ]; then git clone -q --depth 1 https://github.com/debpalash/VoiceStudio voicestudio; fi
(cd voicestudio && uv sync -q --frozen --no-dev --no-default-groups --group cpu)
echo "EarShot:     HF_HUB_DISABLE_XET=1 $T/earshot/.venv/bin/earshot doctor"
echo "VoiceStudio: cd $T/voicestudio && HF_HUB_DISABLE_XET=1 .venv/bin/uvicorn main:app --app-dir backend --host 127.0.0.1 --port 3900"
