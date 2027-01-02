#!/bin/sh
# one render worker: takes the next shot nobody has started, 2 samples, 2 threads. Run two of them at the same time.   QUEUE="S1a S5 ..."
cd "$(dirname "$0")/.."; PY=/home/user/ftm-studio/video-engine/.venv/bin/python; FRM=${FRM:-frames}; export FRM; mkdir -p $FRM/lock $FRM/keys
for k in $QUEUE; do mkdir $FRM/lock/$k 2>/dev/null || continue; $PY code/render.py keys ${SP:-2} ${TH:-2} $k 2>&1 | grep -v "Saved\|CUEW\|^$"; done; echo WORKERDONE
