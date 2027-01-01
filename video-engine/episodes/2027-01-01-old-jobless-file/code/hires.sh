#!/bin/sh
# stills that are used for close crops, rendered larger than the film: sh code/hires.sh <scale> G:80d A:80 ... (d = with depth map)
PY=../../.venv/bin/python; q=$1; shift
for x in $@; do s=${x%%:*}; r=${x##*:}; d=""; case $r in *d) d=d; r=${r%d};; esac; TH=4 TL=$r $PY code/scenes.py $s $q 150 frames/s/tmp_$s.png $d > frames/s/$s.log 2>&1; [ -n "$d" ] && mv frames/s/tmp_${s}_depth.png frames/s/${s}_depth.png; mv frames/s/points_tmp_$s.json frames/s/points_$s.json 2>/dev/null; mv frames/s/points_$s.tmp.json frames/s/points_$s.json 2>/dev/null; mv frames/s/tmp_$s.png frames/s/hi_$s.png; grep -E "rendered|Error" frames/s/$s.log | grep -v CUEW; done
echo "DONE $@"
