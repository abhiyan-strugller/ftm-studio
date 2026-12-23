#!/bin/sh
# Compose in 4 parts, then the final encode with the settings from PRODUCTION.md
set -e
PY="${PY:-/home/user/ftm-studio/video-engine/.venv/bin/python}"; N=$($PY -c "import json;print(json.load(open('code/timeline.json'))['frames'])"); Q=$((N/4))
$PY code/comp.py 0 $Q frames/p0.mp4 & $PY code/comp.py $Q $((2*Q)) frames/p1.mp4 & $PY code/comp.py $((2*Q)) $((3*Q)) frames/p2.mp4 & $PY code/comp.py $((3*Q)) $N frames/p3.mp4 & wait
printf "file 'p0.mp4'\nfile 'p1.mp4'\nfile 'p2.mp4'\nfile 'p3.mp4'\n" > frames/list.txt
ffmpeg -v error -y -f concat -safe 0 -i frames/list.txt -i audio/mix.wav -map 0:v -map 1:a -r 30 -c:v libx264 -preset fast -crf 21 -maxrate 5000k -bufsize 10000k -pix_fmt yuv420p -g 60 -c:a aac -b:a 192k -ar 48000 -movflags +faststart out/storm-flight-refund.mp4
ls -l out/storm-flight-refund.mp4
