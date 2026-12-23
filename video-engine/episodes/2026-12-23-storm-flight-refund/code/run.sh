#!/bin/sh
# Rebuild this video from nothing. Run from the episode folder. PY = video-engine/.venv/bin/python
set -e
PY="${PY:-/home/user/ftm-studio/video-engine/.venv/bin/python}"; mkdir -p audio frames/r out code/tex
$PY code/make_lines.py; $PY -W ignore /home/user/ftm-studio/engines/.cache/kokoro/tts.py code/lines.json audio/raw
$PY code/timeline.py; $PY code/textures.py; $PY code/audio.py; $PY -W ignore code/meta.py
for i in 0 1 2 3; do $PY -W ignore code/render.py $i 4 frames/r & done; wait          # about 45 minutes on 4 cores, restartable
sh code/finish.sh
