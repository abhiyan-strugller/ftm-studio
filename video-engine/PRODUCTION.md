# How the test videos were made (starting point, improve on it)
Format: 1080x1920, 30 fps, H.264 yuv420p + AAC 48k, faststart. 2 CPU cores, no GPU.
- 3D: Blender as a Python module (bpy), Cycles, 2-3 samples + denoising (about 4 s for a trivial frame; time real frames first and budget). Render shots in parallel with 2 processes; render at lower fps and interpolate only if frames stay clean. Restartable: skip frames already on disk.
- Plan render time first. News: finish within 90 minutes total. Education: within 2.5 hours.
- Compose in OpenCV: crossfades, colour grade, glow. Tags, captions and graphics drawn with cairocffi.
- Voice, education: Qwen3-TTS "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice", speaker Aiden, instruct "A warm, curious documentary narrator talking to a friend. Relaxed, natural pace with small pauses, gentle excitement, clear words." About 6x realtime on CPU. Make line by line, re-roll bad lines.
- Voice, news: Kokoro am_michael (engines/common/tts.py, model from the kokoro-onnx GitHub release).
- Word timing and speech check: faster-whisper small.en. Pass it a 16 kHz numpy array, NOT a file path (the installed `av` library breaks file reading).
- Music and effects: synthesized in code, new for each video, ducked under voice, hits on cuts.
- Encode for size: news 15 MB or less, education 22 MB or less (two-pass, about 3 Mbps news, 1.5 to 2.2 Mbps education). The public media site has a 1 GB limit.
- The skill `deep-science-math-explainer` idea (colour-linked numbers, force arrows, synced voice) is welcome.
