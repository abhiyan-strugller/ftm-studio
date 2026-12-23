#!/bin/sh
# NEWS only: tools for photo-real pictures. Separate environment, so it cannot break the voice tools. Safe to re-run.
set -e
V="$(cd "$(dirname "$0")/.." && pwd)/.venv-img"
[ -x "$V/bin/python" ] || python3 -m venv "$V"
"$V/bin/pip" install -q --disable-pip-version-check torch torchvision --index-url https://download.pytorch.org/whl/cpu
"$V/bin/pip" install -q --disable-pip-version-check diffusers transformers accelerate peft pillow numpy opencv-python-headless
"$V/bin/python" -c "import diffusers,cv2; print('picture tools ok')"
echo "PYTHON=$V/bin/python"
