#!/bin/sh
# Compose in parts (4 at a time), then the final encode. "sh code/finish.sh encode" only repeats the encode from the parts on disk.
# crf 17 instead of the usual 21: these soft-focus pictures fall to 1.9 Mbps at 21, which wipes out the film grain and makes the background blocky.
set -e
PY="${PY:-/home/user/ftm-studio/video-engine/.venv/bin/python}"; P="0:270 270:430 430:680 680:935 935:1172 1172:1378 1378:1544"
[ "$1" = encode ] || echo $P | tr ' ' '\n' | xargs -P 4 -I{} sh -c "x={}; $PY code/comp.py \${x%%:*} \${x##*:} frames/part_\${x%%:*}.mp4"
rm -f frames/list.txt; for x in $P; do echo "file 'part_${x%%:*}.mp4'" >> frames/list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i frames/list.txt -i audio/mix.wav -map 0:v -map 1:a -r 30 -c:v libx264 -preset medium -crf 17 -aq-mode 3 -maxrate 4800k -bufsize 9600k -pix_fmt yuv420p -g 60 -c:a aac -b:a 192k -ar 48000 -movflags +faststart out/four-dollars-left.mp4
ls -l out/four-dollars-left.mp4
