#!/bin/sh
# frame-by-frame turn of the cylinder: prepare the dense frames, recompose the two stretches they touch, encode. Stops at the first failure.
set -eu
cd "$(dirname "$0")/.."
nice -n 5 "$PY" code/interp.py prep S4cx > frames/p6.log 2>&1 & A=$!
nice -n 5 "$PY" code/interp.py prep S4cy > frames/p7.log 2>&1 & B=$!
wait $A || { echo "PREP S4cx FAILED"; exit 1; }
wait $B || { echo "PREP S4cy FAILED"; exit 1; }
n=$(ls frames/prep | grep -c -E 'S4c[xy]_[0-9]+.npz'); [ "$n" = 57 ] || { echo "only $n of 57 prepared"; exit 1; }
rm -f frames/part_834.mp4 frames/part_911.mp4
"$PY" code/comp.py 834 911 frames/tmp_834.mp4 > frames/c834.log 2>&1 & A=$!
"$PY" code/comp.py 911 989 frames/tmp_911.mp4 > frames/c911.log 2>&1 & B=$!
wait $A || { echo "COMPOSE 834 FAILED"; exit 1; }
wait $B || { echo "COMPOSE 911 FAILED"; exit 1; }
mv frames/tmp_834.mp4 frames/part_834.mp4; mv frames/tmp_911.mp4 frames/part_911.mp4
sh code/finish.sh; echo "TURN_DONE $n dense frames used"
