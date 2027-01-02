#!/bin/sh
# Install the video tools, 1 to 2 minutes. Safe to re-run. Prints the paths last.
# The cloud machine may reach pypi.org and github.com, but (until somebody allows them) not huggingface.co or download.pytorch.org.
set -e
H="$(cd "$(dirname "$0")" && pwd)"; V="$H/.venv"; M="$H/.models"; G=https://github.com; PIP="$V/bin/pip install -q --disable-pip-version-check"
[ -x "$V/bin/python" ] || python3 -m venv "$V"
mkdir -p "$M/kokoro"
file() { [ -s "$2" ] || { curl -fsSL --retry 4 -o "$2.part" "$1" && mv "$2.part" "$2"; }; }
pack() { [ -d "$M/$2" ] || { mkdir -p "$M/$2.part" && curl -fsSL --retry 4 "$1" | tar xj -C "$M/$2.part" --strip-components=1 && mv "$M/$2.part" "$M/$2"; }; }
$PIP bpy cairocffi opencv-python-headless numpy scipy soundfile soxr kokoro-onnx sherpa-onnx OpenEXR opencolorio &
file $G/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx "$M/kokoro/kokoro-v1.0.onnx" &
file $G/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin "$M/kokoro/voices-v1.0.bin" &
pack $G/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2 parakeet &
pack $G/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.en.tar.bz2 whisper &
wait
"$V/bin/python" -c "import cairocffi" 2>/dev/null || (apt-get update -qq && apt-get install -y -qq libcairo2 >/dev/null)
command -v ffmpeg >/dev/null || (apt-get install -y -qq ffmpeg >/dev/null)
"$V/bin/python" -c "import bpy,cv2,cairocffi,soundfile,soxr,kokoro_onnx,sherpa_onnx,OpenEXR,PyOpenColorIO"
for f in kokoro/kokoro-v1.0.onnx kokoro/voices-v1.0.bin parakeet/tokens.txt whisper/small.en-tokens.txt; do [ -s "$M/$f" ] || { echo "missing model: $f"; exit 1; }; done
echo "video tools ok"
if curl -fsSL -m 10 -o /dev/null https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice/resolve/main/config.json 2>/dev/null; then
  $PIP torch torchaudio --index-url https://download.pytorch.org/whl/cpu && $PIP qwen-tts faster-whisper
  echo "huggingface.co is open: use the Qwen3-TTS voice, and realism/setup.sh for photo-real news pictures"
else
  echo "huggingface.co is blocked here: voice = Kokoro, news pictures = Blender stills with depth, speech check = parakeet and whisper, inside the command voice of engine/. Say so in the report."
fi
echo "PYTHON=$V/bin/python"
echo "ASR_DIR=$M"
