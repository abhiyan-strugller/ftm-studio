#!/bin/sh
# shots to render again when the queue is empty
cd "$(dirname "$0")/.."; while pgrep -f "code/work.sh" >/dev/null || pgrep -f "keys 4 2 S9" >/dev/null; do sleep 3; done
for k in $LATE; do /home/user/ftm-studio/video-engine/.venv/bin/python code/render.py keys 4 4 $k | grep -v "Saved\|^$"; done; echo LATEDONE
