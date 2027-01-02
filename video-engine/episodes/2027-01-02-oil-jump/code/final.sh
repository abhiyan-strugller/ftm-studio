#!/bin/sh
# all final pictures, one after another on all cores: sh code/final.sh A:1.25:80d d0:1.25:20 ... = shot : scale : seconds, d = with depth map. Skips finished ones.
PY=../../.venv/bin/python
for x in $@; do s=${x%%:*}; r=${x#*:}; q=${r%%:*}; r=${r##*:}; [ -f frames/s/$s.png ] && continue; d=""; case $r in *d) d=d; r=${r%d};; esac
TH=4 TL=$r $PY code/scenes.py $s $q 160 frames/s/tmp_$s.png $d > frames/s/$s.log 2>&1; [ -n "$d" ] && mv frames/s/tmp_${s}_depth.png frames/s/${s}_depth.png; mv frames/s/points_tmp_$s.json frames/s/points_$s.json 2>/dev/null; mv frames/s/tmp_$s.png frames/s/$s.png; grep -E "rendered|Error" frames/s/$s.log | grep -v CUEW | sed 's/.*frames//'; done
echo DONE; TZ=America/Edmonton date +%T
