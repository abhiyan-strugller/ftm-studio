#!/bin/sh
# denser keys for the fast moments at the kitchen table, as soon as a render slot is free
cd /home/user/ftm-studio/video-engine/episodes/2026-12-26-gold-vault
while pgrep -f "render.py keys 4 2 $1" >/dev/null; do sleep 2; done
sleep $3
while pgrep -f "render.py keys 4 2 $1" >/dev/null; do sleep 2; done
$PY code/render.py keys 4 2 $2
