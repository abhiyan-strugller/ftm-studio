# Build notes (2027-01-01 afternoon run, times are Edmonton)
- Fallbacks, as in the last news films: Kokoro voice (Qwen3-TTS cannot be loaded, its host is refused), photo-looking Blender stills with a depth picture (the photo model cannot be loaded), parakeet and whisper through sherpa-onnx instead of faster-whisper. No web page could be opened, facts were read in search results.
- An independent fact check ran while the scenes were written. It changed two spoken lines ("fifth state in December", "the state that sent it"). Doing it before the timeline is built costs one minute, after that it costs five.
- The folder that comes up by itself is two stills and a mask: `shot_A` (up), `shot_O` (down), `shot_M` (red = folder, green = everything in front of it). `hook()` in comp.py moves the folder part down between the front folders. The corner points come from `code/points.py A`. Same trick works for anything that slides in its own plane: a drawer, a card, a letter.
- Stills that are used again as a close crop are rendered at 135 % (`code/hires.sh 1.35 ...`, 100 to 120 s each), the others at 100 %. Two crops of one still are joined by a short camera glide (`GLIDE` in comp.py), not by a cut.
- Thin things on paper: a card that lies 1 mm too low cuts through the sheet and gets a wavy edge. Seen only at full size. Keep 2 mm of air and almost no tilt.
- Snow: a smooth cap looks like whipped cream. A thin layer with a broken edge from a noise field (`cap()` in `shot_G`) and late light look real.
- Ice: IOR 1.29, a small displacement, rough patches, air bubbles with IOR 0.8 inside, a wet puddle. 67 s at full size.
- A rubber stamp needs its own layer: push_group, then mask_surface with a noise picture. The mask must be much wider than the stamp, otherwise a shifted mask cuts letters off.
- `python code/check.py safe 1` looks at every frame. Every 6th frame missed stamps that were too wide in their first two frames.
- Label lines: `python code/readtime.py` (at least 1 second each).
- Two bugs that only showed up in moving frames: the mask of the sliding folder was scaled with a cubic filter and then divided by its maximum, which made the folder see-through (use linear and clip first). And in the flipped-folder cut the old picture shone through under the last folder (the new picture must start above the folder's lower edge).
- Snow and light masks must be moved with the camera (`near()` in comp.py), otherwise flakes fall inside the letterbox when the view is a close crop.
- Parallax on the letterbox is only 8 px: at 20 px its round edge got a kink against the far background.

**Result.** out/old-jobless-file.mp4: 51.97 s, 33.2 MB, 4.9 Mbps video (CRF 17, maxrate 4850k), 1080x1920, 30 fps, -14.2 LUFS, true peak -2.4 dBTP, voice 11 dB above music. Run started 14:10, this build 14:14, story 14:17, facts and script 14:18, fact check built in 14:22, voice 14:23, first stills 14:26, last still 14:44, first full film 14:47, final film 14:52.

# Changing something quickly (run inside this folder, `export ASR_DIR=../../.models`)
- On-screen text: edit REC, SRC or TAGS in code/overlay.py, compose the parts that hold those seconds again (`sh code/parts.sh 4 0 <from>:<to> ...`, frames = seconds x 30, same start frames as before), then `MR=4850k BS=9700k P="0 45 95 145 195 246 300 349 367 420 480 539 600 660 708 760 809 870 930 998 1060 1128 1146 1200 1260 1320 1380 1418 1460 1510 1535" sh code/finish.sh` (45 s).
- Spoken line: edit code/lines.json (and SHOW in code/timeline.py if it has numbers), `python code/voice.py x <line id>`, `python code/timeline.py`, `python code/audio.py`, then all parts again and finish.sh. About 5 minutes.
- Picture: edit the shot in code/scenes.py, delete its still in frames/s, `sh code/render.sh <shot>:55` or `sh code/hires.sh 1.35 <shot>:75d`, compose its parts, finish.sh.

# Publishing (14:54 Edmonton, 44 minutes after the start)
- Published file: out/old-jobless-file.mp4, sha256 1cc49007. The raw GitHub copy has the same bytes.
- New: GitHub Pages can be checked here after all. github.io is refused, but `gh api "repos/abhiyan-strugller/ftm-media/actions/runs?per_page=2"` shows the "pages build and deployment" run with its commit and result.
- Reviewed by a second pair of eyes before publishing, on that exact file: every two seconds, every flagged jump (all of them stamps), the fastest cut, the loop, every on-screen text against the facts, both speech recognisers (149 of 149 words), loudness, text area and the tag in every frame, side by side with the first news test video of Dec 23.
- Changed because of looking at pictures early: the letterbox (snow cap looked like plastic), a padlock that stood on its own, stamps cut off on the left. Previews at small size after 10 minutes are worth it: every one of these was free to fix at that point.
- A separate fact checker worked next to the build: it waits for a marker file, writes FACTCHECK.md, and the builder reads it before the word timing is made.
- Both agents were started for the foreground, this machine ran them in the background anyway. The session stayed awake by checking on them.
- The voice is the Kokoro fallback. Nobody has listened to it, only recognisers and level meters have.
- Tools ready in 1 minute with the recipe in episodes/2026-12-31-more-hikes/notes.md. The newest X lead file in Google Drive is still from Dec 25.
