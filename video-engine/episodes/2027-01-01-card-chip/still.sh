#!/bin/sh
# quick stills: sh still.sh <scale> <u,u,..> <sheet name> <cell width> S1a S1b ...
cd "$(dirname "$0")"; PY=/home/user/ftm-studio/video-engine/.venv/bin/python; sc=$1; us=$2; n=$3; w=$4; shift 4
$PY code/render.py still $sc 3 $us $@ 2>&1 | grep -v "Saved\|^$\|CUEW"; F=""; for k in $@; do for u in $(echo $us | tr ',' ' '); do F="$F frames/still/${k}_$($PY -c "print('%03d'%int($u*100))").png"; done; done
$PY code/sheet.py frames/review/$n.jpg $(echo $us | tr ',' '\n' | wc -l) $w $F
