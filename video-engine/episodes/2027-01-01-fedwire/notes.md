# Build notes: two numbers, one shaft (Fedwire, 2027-01-01 evening, times are Edmonton)
**State.** Times and decisions below; facts in facts.md, words in script.md, look in prompt.md.
- 21:20 to 21:25 the five biggest numbers checked again (facts.md, table at the end). All confirmed; the 2027 fee needed a third search.
- 21:30 voice: Kokoro (am_fenrir + am_michael), 28 lines, 15 takes each (3 blends x 5 speeds), both recognisers read every take, the liveliest correct one is kept (`code/takes.json`; `code/rebuild_voice.py` makes them again). Whole voice: whisper 212 of 212 words, parakeet the same apart from missing spaces before "$".
- "Half are around" was heard as "half or around", so the line is now "Half of them are around".
- Film 87.2 s. 57.99 million x 87.2 s = $5.06 billion ("about five billion").

**How it is built**
- `code/parts.py` = drums, counter, gears, coins, capsule, hall. `code/shots.py` = when, what, camera. `code/draw.py` = second hand, lamps, ring, strike line, placed from the saved camera. `code/overlay.py` = words. `code/comp.py` joins them.
- `sh t.sh .35 .3,.75 name 8 250 S6 S7` = rough pictures through the whole film chain in half a minute, four shots at a time. `SP=2 NP=2 TH=2 sh t.sh 1 .5 ...` = full size.
- `FRM=rough RS=.35 W="1 2 3 4" TH=1 GAP=1 sh code/render_all.sh` = the whole film small, in its own folder, with the same driver. Then `FRM=rough O=rough/film.mp4 sh code/finish.sh`.

**What broke, and the fix**
- Brass and gold looked black: big soft light behind the camera (known from the card-chip film, true again).
- Fast drums cannot be interpolated: drums faster than 2.2 digits a second wear a smeared strip, so nothing visible jumps.
- Coin faces as a square plate showed corners: `disc()`.
- Time: two samples look the same as three (compare before you pay), sampling is 80% of the time; light tree off saves 10%.
