# Build notes: the tiny computer in your bank card (2026-12-31 night run, times are Edmonton)
**State.** 01:05 every shot checked as a still with its words (`frames/review/stills.jpg`), big render running.
- 00:33 voice: Kokoro (am_fenrir + am_michael), 27 lines, each take read by both recognisers. l14 and l9b re-rolled ("copped", "1 hour of"). l15: right in both recognisers alone and between its neighbours; whisper alone writes "And at U.S., shop" when it reads the whole film in 28 s pieces (60 takes tried).
- Film 84.5 s. After l14 there are 1.2 s so the Canada number can be read.

**How it is built**
- `code/shots.py` = when, what, camera. `code/parts.py` = card, plate, copper loop, reader, cup, city that wakes as one wave (`metro`, `block`). `code/draw.py` = everything made of light or letters inside the picture (rings, pulse, code, screens, sea of points, thread map), placed from the saved camera of every film frame. `code/overlay.py` = words. `code/comp.py` joins them.
- `sh t.sh .5 .3,.8 name 8 250 S6 S7` renders rough pictures and sends them through the whole film chain, words included. That is the quickest way to judge a shot.

**What broke, and the fix**
- City from above looked like a bag of sweets: thin glowing roof edges (`rim` in `block`) turn it into a city; coloured haze by distance (`HAZE`) calms the far windows.
- Gold looked black: a mirror straight from above needs a big soft light behind the camera.
- Straight-down cameras roll by themselves: `cam(..., up=UPY)`.
- Light bursting from the cracks: drawn from the pad outlines (`rays`), not from bright pixels, otherwise the gold itself burns out.
- Dark glow behind letters: one blurred copy of all letters, not stacked outlines (those show steps).
