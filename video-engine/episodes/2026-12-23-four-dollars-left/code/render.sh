#!/bin/sh
# final stills, one after another on all cores, with a time budget per shot (seconds) and a depth map each
PY="${PY:-/home/user/ftm-studio/video-engine/.venv/bin/python}"; mkdir -p frames/s
for x in A:150 E:130 B:140 D:130 C:160 F:170; do s=${x%%:*}; TL=${x##*:} $PY code/scenes.py $s 1 160 frames/s/$s.png d > frames/s/$s.log 2>&1; grep -E "rendered|Error" frames/s/$s.log | grep -v CUEW; done
echo ALLDONE
