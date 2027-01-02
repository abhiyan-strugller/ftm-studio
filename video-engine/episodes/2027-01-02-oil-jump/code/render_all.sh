#!/bin/sh
# compose all parts from code/parts.txt, four at once; finished parts stay (delete frames/part_*.mp4 to make them again)
tr ' ' '\n' < code/parts.txt | grep : | xargs -P 4 -I{} sh -c 'x={}; a=${x%%:*}; [ -f frames/part_$a.mp4 ] && exit 0; $PY code/comp.py $a ${x##*:} frames/tmp_$a.mp4 && mv frames/tmp_$a.mp4 frames/part_$a.mp4'
n=$(tr ' ' '\n' < code/parts.txt | grep -c :); [ $(ls frames/part_*.mp4 | wc -l) -eq $n ]
