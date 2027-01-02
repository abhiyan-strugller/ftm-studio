#!/bin/sh
# join the parts and make the final encode
set -e
cd "$(dirname "$0")/.."; FRM=${FRM:-frames}; O=${O:-out/coin-press.mp4}
ls $FRM/part_*.mp4 | sed 's/.*part_//;s/.mp4//' | sort -n | while read x; do echo "file 'part_$x.mp4'"; done > $FRM/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $FRM/list.txt -i audio/mix.wav -map 0:v -map 1:a -r 30 -c:v libx264 -preset fast -crf 18 -maxrate 7000k -bufsize 14000k -pix_fmt yuv420p -g 60 -c:a aac -b:a 256k -ar 48000 -movflags +faststart $O
ls -l $O
