#!/bin/sh
# final stills one after another on all cores: "sh code/render.sh A:95 B:95". Seconds = time budget per shot; a depth map comes with each
PY="${PY:-/home/user/ftm-studio/video-engine/.venv/bin/python}"; mkdir -p frames/s
for x in $@; do s=${x%%:*}; TL=${x##*:} $PY code/scenes.py $s 1 150 frames/s/$s.tmp.png d > frames/s/$s.log 2>&1; mv frames/s/$s.tmp.png frames/s/$s.png; mv frames/s/$s.tmp_depth.png frames/s/${s}_depth.png; grep -E "rendered|Error" frames/s/$s.log | grep -v CUEW; done
echo "DONE $@"
