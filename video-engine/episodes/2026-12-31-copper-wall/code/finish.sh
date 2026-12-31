#!/bin/sh
# join the parts and make the one final encode. P = part start frames
set -e
P="${P:?set P to the part start frames}"
rm -f frames/list.txt; for x in $P; do echo "file 'part_$x.mp4'" >> frames/list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i frames/list.txt -i audio/mix.wav -map 0:v -map 1:a -r 30 -c:v libx264 -preset fast -crf ${CRF:-21} -maxrate ${MR:-5000k} -bufsize ${BS:-10000k} -pix_fmt yuv420p -g 60 -c:a aac -b:a 192k -ar 48000 -movflags +faststart out/copper-wall.mp4
ls -l out/copper-wall.mp4
