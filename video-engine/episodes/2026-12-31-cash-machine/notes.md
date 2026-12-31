# Build notes (2026-12-26 night run, times are Edmonton)
**Tools.** Same environment as the gold film (no torch, no Qwen voice, no faster-whisper: download.pytorch.org and huggingface.co are blocked). `opencolorio` is needed for the film colour in `keyio.py` and is not in the older setup notes. WebFetch is refused for almost every site, so facts were read through WebSearch.

**Time per picture** (2 processes, 2 threads each, 918x1632): 6 samples at full size 42-53 s, 4 samples at 85 % size 21-27 s, 3 samples at 85 % 16-23 s. Compared side by side after a light sharpening, 3 samples at 85 % looked the same as 6 at full size. In-between frames cost 1 to 2 s each, and that adds up: about 20 minutes on four cores for 90 seconds of film.

**What worked**
- Loops. A machine repeats itself, so S5, S6b, S9 and S16 are 12 to 24 pictures each, closed on themselves (`LOOP` in `shots.py`). The same loop is played slower, faster or cropped in `film.py`; `phi()` makes one note cross the beam exactly on every counted word.
- The camera move on a loop comes from the depth picture (`moved()` in `interp.py`).
- Pictures may sit closer together in the fast part of a shot (`DENSE`), they do not have to be evenly spaced.
- The counted line was cut into single words on an even 0.6 s beat (`count.py`).
- S14 (Kansas) is S13b played backwards.

**What broke, and the fix**
- Clear covers write speckles into the depth picture, and empty background has no motion at all. Both tore the in-between frames. `clean()` in `interp.py` fixes most of it; still, always put a wall behind the set.
- Thin ghost lines at the edges of moving notes: edge pixels must take the motion of the nearest surface (`front()`).
- A Curve modifier with `Z_UP` twist flips the paper where the path is vertical. Use `MINIMUM`.
- A tag point on an object with a Curve modifier is wrong (the point does not follow the bend). Give the tag its own position.

# Second run (2026-12-30 evening, Edmonton): voice, pictures, sound, film
**State.** 21:22 voice made, timeline identical to the saved one. 21:35 every shot checked as a still (`render.py still`, `code/mock.py` puts the words on the stills), fixes below. 21:45 big render running.

**Machine.** 4 cores. Two processes with two threads each: 85 % size and 3 samples about 13 s per picture per process, full size 18 to 24 s. More samples than 3 made no visible difference, full size made thin lines and edges a little cleaner, so only slow shots with fine print are full size (`FULL` in `render.py`).

**Fixed after looking at the stills**
- Falling hundreds (S13b) cut through each other: the notes now bend only in the air and lie flat on the pile (`flexible()` in `parts.py`, `flex=` in `move()`).
- The back of a note showed a mirrored print (S8): `paper(den,glow,two=True)`.
- Hidden or cut parts: $20 plate in S5, sensor in S6b, light beam in S11, wide notes in S15 and S17, CASH sign behind the words in S10 (sign removed).
- A blank blue plate on the counting bridge (S9) is now a plate with an eye.
- S8 starts close to the double note, then follows it down.

**In-between frames**
- They looked fine on small sheets, but at full size the opening doors had thin ghost lines and the sweeping light line had a ragged edge. Fast parts are now rendered frame by frame (`DENSE` step 1), loops have one picture per film frame and start on a whole frame (`AL` in `film.py`), and the light line in S1b is drawn in `comp.py`.
- Time per picture when two processes, preparing and compositing all run together: about 8.5 s overall, so 775 pictures take close to two hours. Plan for that.
- 22:10: door, light line, whole machine and box shots finished and checked at full size.
- 22:35: tray rail in S13b cut through the notes lying on it (seen only at full size); rail lowered and the shot rendered again.
- 22:52: sound mixed again (effects 5 dB lower under the voice), S6b, S8 and S13b checked at full size. Speech recognition reads "five twenties" as "520s" in both programs: same words, only their way of writing it.
- 23:15: in-between frames of sliding or falling paper have slightly fuzzy edges even with a picture every second frame, and next to the rendered frames that shimmers. So S10, S12, S13a and S17 also get one picture per film frame while the paper moves (`DENSE` takes a list of stretches now). In-betweens are only used for slow camera moves and slow loops.
- `code/run.py` puts the same crop of neighbouring frames side by side; that is the quickest way to see shimmer.
- 23:37: S14 (Kansas) plays S13b backwards at exactly 1x, so every frame is a rendered one. S9 has 54 pictures per note instead of 18, S7 is dense while the jaws close (reflections do not follow the motion vectors, so in-betweens show a seam). Word panels no longer flash a bow-tie shape in their first frame (`rr()` in `overlay.py`); `code/patch.py` splices single recomposed frames into finished parts.
- `driver.py` reads the shot list once at its start: restart it after any change to `STEP`, `DENSE` or `LOOP`.
- 23:00 to 00:03: every other shot looked at at full size and released for compositing.
- 00:00: S11 (glide along the 20) also one picture per film frame: the thin light beam was wavy in the in-betweens. `REV=1 render.py keys ...` lets a second process help on the same shot from the other end.
- Never kill `driver.py` while it composes: its child goes on alone and writes into the same temporary file as the next one.
- 00:20 to 00:35: first full encode checked. `patch.py` turned out to be a trap: decoding a part and encoding it again makes every untouched frame about 1.5 brightness levels darker, so the spliced frames flash faintly. The ten parts were composed again from scratch instead. Do not use `patch.py make`; use `patch.py list` to find frames, then delete the part and run `parts.sh`.
- Encoder: preset slow against fast at the same bitrate limit gave the same measured picture (0.9856 and 0.9861 similarity), so fast stays.

**Result (00:33 Edmonton, 2026-12-31).** out/cash-machine.mp4: 89.93 s, 81.0 MB, 6.99 Mbps video, 1080x1920, 30 fps, -14.1 LUFS, true peak -2.7 dBTP, voice 11 dB above music. Rendered in about 2 h 40 min. Script, facts and caption unchanged. Published at 00:36 Edmonton for the 2026-12-31 12:00 slot.

**For the next run**
- Skip `setup.sh` here. What worked, in about 6 minutes: `python3 -m venv video-engine/.venv`, then `pip install bpy cairocffi opencv-python-headless numpy scipy soundfile soxr kokoro-onnx sherpa-onnx OpenEXR opencolorio`. If one download crawls, fetch that wheel again with `pip download` and install with `--find-links`.
- The Agent tool may start in the background even when asked for the foreground. Stay attached (wait on new commits or on the finished file) until it reports, and review stills and finished parts while it works: the cut-off $20 plate was found that way before its shot was rendered.
- Before publishing, check the exact file again after the last encode. This film was encoded three times.
