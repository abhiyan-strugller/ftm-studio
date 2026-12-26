#!/bin/sh
# after the first queue: the macro shot of the bar once more with the clean stamp
cd /home/user/ftm-studio/video-engine/episodes/2026-12-26-gold-vault
while pgrep -f 'render.py keys 4 2 S2b S4a' >/dev/null; do sleep 2; done
rm -f frames/prep/S2b*; mkdir -p frames/old; mv frames/keys/S2b* frames/old/
$PY code/render.py keys 4 2 S2b
