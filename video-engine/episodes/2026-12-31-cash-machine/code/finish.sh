#!/bin/sh
# join the parts and make the final encode (preset slow was measured too: same picture, so fast stays)
set -e
rm -f frames/list.txt; ls frames/part_*.mp4 | sed 's/.*part_//;s/.mp4//' | sort -n | while read x; do echo "file 'part_$x.mp4'" >> frames/list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i frames/list.txt -i audio/mix.wav -map 0:v -map 1:a -r 30 -c:v libx264 -preset fast -crf 18 -maxrate 7000k -bufsize 14000k -pix_fmt yuv420p -g 60 -c:a aac -b:a 192k -ar 48000 -movflags +faststart out/cash-machine.mp4
ls -l out/cash-machine.mp4
