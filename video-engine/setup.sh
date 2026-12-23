#!/bin/sh
# Install the video tools. Safe to re-run. Prints the python path last.
set -e
H="$(cd "$(dirname "$0")" && pwd)"; V="$H/.venv"
[ -x "$V/bin/python" ] || python3 -m venv "$V"
"$V/bin/pip" install -q --disable-pip-version-check torch torchaudio --index-url https://download.pytorch.org/whl/cpu
"$V/bin/pip" install -q --disable-pip-version-check bpy cairocffi opencv-python-headless numpy scipy soundfile soxr faster-whisper qwen-tts kokoro-onnx
"$V/bin/python" -c "import cairocffi" 2>/dev/null || (apt-get update -qq && apt-get install -y -qq libcairo2 >/dev/null)
command -v ffmpeg >/dev/null || (apt-get install -y -qq ffmpeg >/dev/null)
"$V/bin/python" -c "import bpy,torch,qwen_tts,faster_whisper,cv2,cairocffi; print('video tools ok')"
echo "PYTHON=$V/bin/python"
