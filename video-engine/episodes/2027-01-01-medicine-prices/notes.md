# Build notes (2027-01-01 morning run, times are Edmonton)
- Fallbacks, as in the last news films: Kokoro voice (Qwen3-TTS cannot be loaded, its host is refused), photo-looking Blender stills with a depth picture (the photo model cannot be loaded), parakeet and whisper through sherpa-onnx instead of faster-whisper. No web page could be opened, facts were read in search results.
- Kokoro says "Ozempic" in a way both recognisers mishear. Written as "Ohzempic" in lines.json it is heard correctly by both. Screen and script keep the right spelling (SHOW in timeline.py).
- Stills are rendered at full size this time (1080x1920, 60 to 80 s each on four cores). Sharper than the 85 % stills of Dec 31.
- Orange pill bottles look real with four things: coloured see-through plastic with smudges, a shadow ray that lets orange light through, a label that stands off the wall by 0.16 mm, and tablets inside.
- Things that really fell: the heap in front of the bottle (`drop()` in scenes.py). Use the simple CYLINDER and CAPSULE collision shapes: 5 s. With convex hulls the same scene did not finish in 3 minutes.
- White puff needs a dark wall. The first version (cream tiles, green inhaler) was thrown away.
- Panel, captions and sources leave about y 540 to 1300 free for the subject. Two stills (coins, broken tablet) sat too low at first and were rendered again with the camera aimed lower.
- A spinning counter wheel needs its blur from the speed of the digit, not from its position, otherwise it stays blurred when it stands still.
- Label lines need time to be read: `python code/readtime.py` prints for every line how long it is complete before the cut. Rule used here: at least 1 second.
- Shot K (pill box, closer) was rendered twice: at 5 mm depth of field the plastic looked soft. f/9 instead of f/3.8.
- To change one line: see the end of this file.

**Result.** out/medicine-prices.mp4: 63.20 s, 33.9 MB, 4.1 Mbps video (CRF 17, maxrate 4050k), 1080x1920, 30 fps, -14.2 LUFS, true peak -2.5 dBTP, voice 11 dB above music. Started 05:13, story 05:16, facts and script 05:18, voice 05:25, last still 05:47, first full film 05:49, final film 05:53.

# Changing something quickly (run inside this folder, `export ASR_DIR=../../.models`)
- On-screen text: edit REC, SRC or TAGS in code/overlay.py, compose the parts that hold those seconds again (`sh code/parts.sh 4 0 <from>:<to> ...`, frames = seconds x 30, same start frames as before), then `P="0 189 238 288 388 404 444 535 625 797 843 889 935 980 1074 1167 1222 1280 1352 1424 1509 1593 1740 1820" sh code/finish.sh`.
- Spoken line: edit code/lines.json (and SHOW in code/timeline.py if it has numbers), `python code/voice.py x <line id>`, `python code/timeline.py`, `python code/audio.py`, then all parts again (every time moves) and finish.sh. About 5 minutes.
- Picture: edit the shot in code/scenes.py, delete frames/s/<shot>.png and its _depth.png, `sh code/render.sh <shot>:55` (80 s), compose its parts, finish.sh.

# Publishing (05:56 Edmonton)
- Published file: out/medicine-prices.mp4, sha256 75b8eac7. The raw GitHub copy has the same bytes. GitHub Pages could not be checked here (github.io is refused).
- Reviewed by a second pair of eyes before publishing: every second of the film, the loop, the fastest cut, every changed label, both speech recognisers, loudness, the tag in every frame, and side by side with the first news test video of Dec 23 (in the history of ftm-media, commit 8e6f893).
- Changed because of that review: "Example inhaler, not the real one" (the real product has another shape and gives no spray), a coin that sank into the table, and seven label lines that came too late to be read.
- The newest X lead file in Google Drive is from Dec 25, so this story came from web search only.
- Tools were ready within a few minutes: the pip line from episodes/2026-12-31-more-hikes/notes.md, and the models with curl from the GitHub releases named there, all four at the same time in the background, archives piped straight into tar.
- The build agent was started in the background although the foreground was asked for. The session stayed awake by checking on it until its report came.
