#!/bin/sh
cd "$(dirname "$0")/.."; F=out/card-chip.mp4; { date; sha256sum $F; $PY code/check.py safe; $PY code/check.py video $F; $PY code/okeys.py; $PY code/wordcheck.py $F; W=$?; $PY code/final_sheet.py $F; } > out/check.txt 2>&1; cat out/check.txt; exit $W
