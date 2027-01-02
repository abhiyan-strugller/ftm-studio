#!/bin/sh
# quick look at single frames side by side: sh code/st.sh out.jpg <height> <frame> ...
PY=../../.venv/bin/python; o=$1; h=$2; shift; shift; rm -rf frames/t/st; mkdir -p frames/t/st
echo $@ | tr ' ' '\n' | xargs -P 4 -I{} $PY code/comp.py stills frames/t/st {} 2>&1 | grep -v "^ *$" | tail -5
$PY code/sheet.py $o $h $(ls frames/t/st/*.png | sort)
