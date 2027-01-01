#!/bin/sh
# NEWS only: tools for photo-real pictures. Separate environment, so it cannot break the voice tools. Safe to re-run.
set -e
curl -fsSL -m 10 -o /dev/null https://huggingface.co/SG161222/Realistic_Vision_V5.1_noVAE/resolve/main/model_index.json 2>/dev/null || { echo "huggingface.co is blocked here: make photo-looking Blender stills with a depth picture instead (see the newest news episode)"; exit 0; }
V="$(cd "$(dirname "$0")/.." && pwd)/.venv-img"
[ -x "$V/bin/python" ] || python3 -m venv "$V"
"$V/bin/pip" install -q --disable-pip-version-check torch torchvision --index-url https://download.pytorch.org/whl/cpu
"$V/bin/pip" install -q --disable-pip-version-check diffusers transformers accelerate peft pillow numpy opencv-python-headless
"$V/bin/python" -c "import diffusers,cv2; print('picture tools ok')"
echo "PYTHON=$V/bin/python"
