#!/bin/sh
# test pictures through the whole film chain: sh t.sh <scale> <u,..> <sheet> <cols> <width> S1a ...   (only shots listed; drawn shots as name:frame)
cd "$(dirname "$0")"; PY=/home/user/ftm-studio/video-engine/.venv/bin/python; sc=$1;us=$2;n=$3;c=$4;w=$5;shift 5; R="";D=""
for k in $@; do case $k in *:*) D="$D $k";; *) R="$R $k";; esac; done
if [ -n "$R" ]; then $PY code/render.py test $sc 3 $us $R > frames/test/log.txt 2>&1; grep "FAIL\|Error" -A8 frames/test/log.txt | head -30; D="$D $(grep '^OK' frames/test/log.txt | awk '{print $2":"$3}' | tr '\n' ' ')"; fi
echo $D | tr ' ' '\n' | KEYS=test xargs -P 4 -n 3 $PY code/comp.py test frames/tout; F=""; for x in $D; do F="$F frames/tout/${x%%:*}_$(printf %04d ${x##*:}).jpg"; done; $PY code/sheet.py frames/review/$n.jpg $c $w $F
