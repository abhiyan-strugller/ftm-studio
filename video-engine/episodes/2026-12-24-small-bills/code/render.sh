#!/bin/sh
# final stills one after another on all cores: "sh code/render.sh A:120 B:110". Seconds = time budget per shot; a depth map comes with each
PY="${PY:-/home/user/ftm-studio/video-engine/.venv/bin/python}"; mkdir -p frames/s
for x in $@; do s=${x%%:*}; TL=${x##*:} $PY code/scenes.py $s 1 160 frames/s/$s.png d > frames/s/$s.log 2>&1; grep -E "rendered|Error" frames/s/$s.log | grep -v CUEW; done
echo "DONE $@"
