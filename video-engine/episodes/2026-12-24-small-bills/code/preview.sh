#!/bin/sh
# quick look at every shot, small and rough
PY="${PY:-/home/user/ftm-studio/video-engine/.venv/bin/python}"; mkdir -p frames/t
for s in ${1:-A B C D E F}; do $PY code/scenes.py $s .4 20 frames/t/$s.png > frames/t/$s.log 2>&1; grep -E "rendered|Error" frames/t/$s.log | grep -v CUEW; done; echo PREVIEWDONE
