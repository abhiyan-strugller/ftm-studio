#!/bin/sh
# one render worker: takes the next shot nobody has started, 2 threads. Run two of them at the same time.   QUEUE="S1a S5a:4 ..." (name:samples, 3 if nothing is given)
cd "$(dirname "$0")/.."; PY=/home/user/ftm-studio/video-engine/.venv/bin/python; mkdir -p frames/lock
for q in $QUEUE; do k=${q%%:*}; n=${q#*:}; [ "$n" = "$q" ] && n=3; mkdir frames/lock/$k 2>/dev/null || continue; $PY code/render.py keys $n ${TH:-2} $k 2>&1 | grep -v "Saved\|CUEW\|^$"; done; echo WORKERDONE
