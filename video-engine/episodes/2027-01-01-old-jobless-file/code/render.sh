#!/bin/sh
# final stills one after another on all cores: "sh code/render.sh A:70 B:70". Seconds = time budget per shot; a depth map comes with each. Skips finished ones.
PY=../../.venv/bin/python
for x in $@; do s=${x%%:*}; [ -f frames/s/$s.png ] && continue; TH=4 TL=${x##*:} $PY code/scenes.py $s ${Q:-1.0} 150 frames/s/$s.tmp.png d > frames/s/$s.log 2>&1; mv frames/s/$s.tmp_depth.png frames/s/${s}_depth.png; mv frames/s/$s.tmp.png frames/s/$s.png; mv frames/s/points_$s.tmp.json frames/s/points_$s.json 2>/dev/null; grep -E "rendered|Error" frames/s/$s.log | grep -v CUEW; done
echo "DONE $@"
