#!/bin/sh
# join the parts and make the final encode. CRF can be set from outside.
set -e
P="0 75 151 206 261 308 355 449 490 530 610 690 770 850 933 1015 1095 1160 1250 1335 1425 1500 1584"
rm -f frames/list.txt; for x in $P; do echo "file 'part_$x.mp4'" >> frames/list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i frames/list.txt -i audio/mix.wav -map 0:v -map 1:a -r 30 -c:v libx264 -preset medium -crf ${CRF:-18} -aq-mode 3 -maxrate 4700k -bufsize 9400k -pix_fmt yuv420p -g 60 -c:a aac -b:a 192k -ar 48000 -movflags +faststart out/same-house.mp4
ls -l out/same-house.mp4
