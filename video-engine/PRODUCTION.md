# How the test videos were made (starting point, improve on it)
Format: 1080x1920, 30 fps, H.264 yuv420p + AAC 48k, faststart. 2 CPU cores, no GPU.
- 3D: Blender as a Python module (bpy), Cycles, 2-3 samples + denoising (about 4 s for a trivial frame; time real frames first and budget). Render shots in parallel with 2 processes; render at lower fps and interpolate only if frames stay clean. Restartable: skip frames already on disk.
- Plan render time first. News: publish within 55 minutes of the run starting (the upload run is 70 minutes after the morning start and 70 after the afternoon start). Education: within 2.5 hours.
- Render budget, education: at most 90 minutes of rendering. Time two real frames of every shot, then pictures x seconds / 2 workers (4 cores: two workers with two threads each). Over budget: every second picture plus interpolation, fewer samples, or calm shots from one still with a depth picture. The card-chip film needed 1,522 pictures and 3 hours, and was lost twice at the very end.
- Long work only through `unattended.py` (see RUNBOOK, rule 1). Shots are approved as stills BEFORE it starts.
- Disk: about 50 GB free. A rendered EXR is 25 MB, so 1,500 pictures are 38 GB. Delete prepared pictures of finished shots.
- This network (2027-01): huggingface.co and news or agency sites are blocked. Voice = Kokoro, line by line with several takes; facts from search results, say so.
- Compose in OpenCV: crossfades, colour grade, glow. Tags, captions and graphics drawn with cairocffi.
- Voice, education: Qwen3-TTS "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice", speaker Aiden, instruct "A warm, curious documentary narrator talking to a friend. Relaxed, natural pace with small pauses, gentle excitement, clear words." About 6x realtime on CPU. Make line by line, re-roll bad lines.
- Voice, news: Qwen3-TTS speaker Ryan, as written in skills/ftm-news-video (since 2026-12-23; Kokoro only as a fallback).
- Picture, news: photo-real stills from realism/ (see the news skill). This replaces stylised Blender worlds for NEWS only. Education is unchanged.
- Word timing and speech check: faster-whisper small.en. Pass it a 16 kHz numpy array, NOT a file path (the installed `av` library breaks file reading).
- Music and effects: synthesized in code, new for each video, ducked under voice, hits on cuts.
- Encode for QUALITY first, then size. These are detailed 3D renders: a low bitrate makes them look soft and blocky, which Abhiyan rejected on 2026-12-23.
  NEWS: use `-c:v libx264 -preset fast -crf 21 -maxrate 5000k -bufsize 10000k -pix_fmt yuv420p -g 60 -c:a aac -b:a 192k -ar 48000 -movflags +faststart`.
  EDUCATION: same line but `-crf 18 -maxrate 7000k -bufsize 14000k` (since 2026-12-25; Abhiyan wants better picture and is fine with bigger files). This replaces the lower maxrate in older episodes' finish.sh, so do not copy theirs.
  Over 95 s, lower the education maxrate so it fits the ceiling: maxrate in kbps = 700000 / seconds - 200 (120 s = 5600k, 150 s = 4400k), bufsize = double.
  News lands near 5 Mbps, about 30 MB for 50 s. Education lands at up to 7 Mbps, about 55 MB for 60 s and 85 MB for 95 s. Hard ceilings: news 35 MB, education 90 MB (publish.py refuses more; GitHub refuses any file over 100 MB).
  Never go below about 4 Mbps to hit a size target. Shorten the video instead.
- The skill `deep-science-math-explainer` idea (colour-linked numbers, force arrows, synced voice) is welcome.
