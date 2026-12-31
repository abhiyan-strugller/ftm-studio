#!/bin/sh
# quick looks: sh code/preview.sh <scale> <samples> A B ...
PY=../../.venv/bin/python; q=$1; n=$2; shift; shift
echo $@ | tr ' ' '\n' | xargs -P 2 -I{} sh -c "TH=2 $PY code/scenes.py {} $q $n frames/t/{}.png > frames/t/{}.log 2>&1; grep -E 'rendered|Error|tokens|line ' frames/t/{}.log"
