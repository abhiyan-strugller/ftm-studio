#!/bin/sh
# test pictures through the whole film chain, four shots at a time: sh t.sh <scale> <u,..> <sheet> <cols> <width> S1a S2 ...
cd "$(dirname "$0")"; PY=/home/user/ftm-studio/video-engine/.venv/bin/python; sc=$1;us=$2;n=$3;c=$4;w=$5;shift 5; mkdir -p frames/test frames/tout frames/review
echo $@ | tr ' ' '\n' | xargs -P ${NP:-4} -I{} sh -c "$PY code/render.py test $sc ${SP:-3} $us {} > frames/test/log_{}.txt 2>&1"
D=""; for k in $@; do grep "^FAIL" -A12 frames/test/log_$k.txt | tail -6 | cut -c1-400; T="$T $(grep 's each' frames/test/log_$k.txt)"; D="$D $(grep '^OK' frames/test/log_$k.txt | awk '{print $2":"$3}' | tr '\n' ' ')"; done; echo $T
echo $D | tr ' ' '\n' | KEYS=test xargs -P 4 -n 3 $PY code/comp.py test frames/tout 2>&1 | grep -v WARN | tail -5; F=""; for x in $D; do F="$F frames/tout/${x%%:*}_$(printf %04d ${x##*:}).jpg"; done; $PY code/sheet.py frames/review/$n.jpg $c $w $F
