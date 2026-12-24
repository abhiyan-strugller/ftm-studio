#!/bin/sh
# compose parts whose pictures are finished: "sh code/parts.sh <how many at once> <nice> 0:75 75:151 ..."
PY="${PY:-/home/user/ftm-studio/video-engine/.venv/bin/python}"; n=$1; q=$2; shift; shift
echo $@ | tr ' ' '\n' | xargs -P $n -I{} sh -c "x={}; nice -n $q $PY code/comp.py \${x%%:*} \${x##*:} frames/tmp_\${x%%:*}.mp4 && mv frames/tmp_\${x%%:*}.mp4 frames/part_\${x%%:*}.mp4"; echo PARTSDONE
