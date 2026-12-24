#!/bin/sh
# Compose in parts (4 at a time), then the final encode. "sh code/finish.sh encode" only repeats the encode. CRF can be set from outside.
set -e
PY="${PY:-/home/user/ftm-studio/video-engine/.venv/bin/python}"; P="0:120 120:240 240:363 363:484 484:605 605:726 726:847 847:968 968:1089 1089:1210 1210:1331 1331:1452"
[ "$1" = encode ] || echo $P | tr ' ' '\n' | xargs -P 4 -I{} sh -c "x={}; $PY code/comp.py \${x%%:*} \${x##*:} frames/part_\${x%%:*}.mp4"
rm -f frames/list.txt; for x in $P; do echo "file 'part_${x%%:*}.mp4'" >> frames/list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i frames/list.txt -i audio/mix.wav -map 0:v -map 1:a -r 30 -c:v libx264 -preset medium -crf ${CRF:-17} -aq-mode 3 -maxrate 5000k -bufsize 10000k -pix_fmt yuv420p -g 60 -c:a aac -b:a 192k -ar 48000 -movflags +faststart out/small-bills.mp4
ls -l out/small-bills.mp4
