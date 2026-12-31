#!/bin/sh
# sh code/parts.sh <how many at once> <nice> 0:75 75:151 ...   (skips finished parts)
PY="${PY:-/home/user/ftm-studio/video-engine/.venv/bin/python}"; n=$1; q=$2; shift; shift
echo $@ | tr ' ' '\n' | xargs -P $n -I{} sh -c "x={}; a=\${x%%:*}; [ -f frames/part_\$a.mp4 ] || (nice -n $q $PY code/comp.py \$a \${x##*:} frames/tmp_\$a.mp4 && mv frames/tmp_\$a.mp4 frames/part_\$a.mp4)"; echo PARTSDONE
