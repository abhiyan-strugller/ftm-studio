#!/bin/sh
# one render worker: takes the next shot nobody has started, 2 threads. Run two of them at the same time.
cd "$(dirname "$0")/.."; PY=/home/user/ftm-studio/video-engine/.venv/bin/python; mkdir -p frames/lock
for k in $QUEUE; do mkdir frames/lock/$k 2>/dev/null || continue; $PY code/render.py keys 4 2 $k 2>&1 | grep -v "Saved\|CUEW\|^$"; done; echo WORKERDONE
