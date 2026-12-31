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
