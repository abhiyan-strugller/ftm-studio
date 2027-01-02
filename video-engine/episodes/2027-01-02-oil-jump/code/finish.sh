#!/bin/sh
# join the parts and make the one final encode. P = part start frames (default: code/parts.txt)
set -e
P="${P:-$(tr ' ' '\n' < code/parts.txt | cut -d: -f1 | tr '\n' ' ')}"
rm -f frames/list.txt; for x in $P; do echo "file 'part_$x.mp4'" >> frames/list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i frames/list.txt -i audio/mix.wav -map 0:v -map 1:a -r 30 -c:v libx264 -preset fast -crf ${CRF:-17} -maxrate ${MR:-4600k} -bufsize ${BS:-9200k} -pix_fmt yuv420p -g 60 -c:a aac -b:a 192k -ar 48000 -movflags +faststart out/oil-jump.mp4
ls -l out/oil-jump.mp4
