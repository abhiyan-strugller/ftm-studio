#!/bin/sh
# everything the review needs: out/check.txt and out/review/
F=out/oil-jump.mp4
{ echo "== film"; $PY code/check.py video $F; echo "planned cuts (frames):"; $PY -c "import sys;sys.path.insert(0,'code');import overlay as O;print([(c[0],round(c[1]*30)) for c in O.CUT])"; ls -l $F
echo "== sound"; cat audio/mix_report.txt; echo "== speech against the script"; $PY code/speech.py $F; } > out/check.tmp 2>&1 || exit 1
echo "== text inside the safe area, AI tag (every frame)" >> out/check.tmp; $PY code/check.py safe 1 >> out/check.tmp 2>&1
$PY code/review.py $F >> out/check.tmp 2>&1 || exit 1
grep -v CUEW out/check.tmp > out/check.txt; rm -f out/check.tmp; cat out/check.txt
