#!/bin/sh
# compose the parts whose pictures are finished while the last stills still render: "sh code/parts.sh <how many at once> 0:120 120:240 ..."
PY="${PY:-/home/user/ftm-studio/video-engine/.venv/bin/python}"; n=$1; shift
echo $@ | tr ' ' '\n' | xargs -P $n -I{} sh -c "x={}; nice -n 15 $PY code/comp.py \${x%%:*} \${x##*:} frames/tmp_\${x%%:*}.mp4 && mv frames/tmp_\${x%%:*}.mp4 frames/part_\${x%%:*}.mp4"; echo PARTSDONE
