cd /home/user/ftm-studio/video-engine/episodes/2026-12-26-gold-vault
while pgrep -f "code/tail.sh" >/dev/null; do sleep 2; done
$PY code/render.py keys 4 2 S7y
