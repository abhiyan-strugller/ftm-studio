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
- Glass in front of moving things gives them the motion of the glass: the capsule ghosted and the tube tore at the edges. The bank is now cut open without a pane, and the tube is rings and rails. Cheaper too (S9 17 s, now 8.6 s).
- Highlights on fast drums pulsed in the in-between pictures (10 times a second): S1b is rendered picture by picture.
- The tower of coins went dark above the lamps: two lamps as tall as the tower.

**Rough run of the whole film (21:54 to 22:28).** 697 small pictures, all 47 stretches, encode and checks: 2,615 frames, 78 MB, -14.1 LUFS, peak -2.8 dB, both recognisers 212 of 212 words, all words inside the safe area. Looked at neighbouring pictures of every moving shot. Afterwards S1b, S7, S9 and S15 changed and were run again through render, interpolation and composing (not through encode).

**Render plan (two real full-size pictures of every shot, two samples, two workers with two threads):**
| Shot | pictures | s each (2 threads) |
|---|---|---|
| S1a | 33 | 14.9 |
| S1b | 97 | 10.1 |
| S2 | 19 | 10.3 |
| S3 | 21 | 9.6 |
| S4 | 24 | 11.5 |
| S5 | 57 | 9.6 |
| S6 | 48 | 9.3 |
| S7 | 26 | 14.7 |
| S8 | 14 | 10.3 |
| S9 | 79 | 8.6 |
| S10 | 19 | 9.6 |
| S11 | 16 | 11.6 |
| S12 | 34 | 9.7 |
| S13 | 18 | 8.8 |
| S14 | 17 | 8.7 |
| S15 | 28 | 3.9 |
| S16 | 56 | 7.1 |
| S17 | 25 | 6.9 |
| S18 | 16 | 8.8 |
| S19 | 31 | 8.8 |
| S20 | 16 | 9.3 |
| S21 | 10 | 9.3 |
| S22 | 15 | 9.4 |
| S23 | 37 | 13.1 |
| S24 | 39 | 10.3 |
| sum | 795 | 7700 s, two workers 64 min |

Composing took 64 minutes of one core for 2,615 frames and is spread over the render and about 10 minutes after it; encode 2 and checks 3 minutes. Plan: about 90 minutes in all.
**Disk.** A full-size picture is 26 to 48 MB (mean 37), 795 pictures = 29 GB; prepared pictures at most about 170 x 45 MB = 8 GB; finished stretches 2 GB. 54 GB free at the start, so about 15 GB left at the worst moment.

## When it is finished
out/fedwire.mp4, out/check.txt, out/sheet_seconds_1..5.jpg (one picture per second), out/sheet_cuts_1..3.jpg (both sides of every cut).

# The unattended build and the review (22:43 to 00:27), published for 2027-01-02 20:00
- 22:43 to 23:50 all 795 pictures (67 minutes), composing until 00:05, encode and checks until 00:10: 87 minutes in all. None damaged, lowest free disk space measured: 24 GB.
- Looked at before publishing: every second, both sides of all 24 cuts, and eight or more neighbouring pictures of every shot with moving parts.
- **One flaw found: the discs falling in S16.** Every third picture was rendered. In the computed pictures between them a fast falling disc dragged a faint ghost under it. The rough run was only looked at small, where it is hard to see.
- **Fix, 13 minutes in all:** S16 is now in `dense` in `code/shots.py` (every picture from 1513 to 1600). Two workers can share one shot: start `render.py keys 2 2 S16` twice, the second with `REV=1`, and they meet in the middle (88 pictures in 5 minutes). Then delete the affected `frames/part_*.mp4`, cut `out/steps.done` back to plan, voice and sound, and `unattended.py start` does the rest (7 minutes).
- **Rule for the next film:** put everything that falls or flies fast into `dense` from the start, and look at its neighbouring pictures at full size before the long render.
- The flicker list in check.txt is harmless here: telegraph pulses (14 to 16 s), the flash of the Send button (21 s), rings passing the camera (27 to 29 s).
- **Result.** out/fedwire.mp4: 87.17 s, 79.1 MB, 6.97 Mbps video, 1080x1920, 30 fps, -14.1 LUFS, peak -2.8 dB, voice 12 dB above the music. Both recognisers read all 212 words. Nobody has listened to it with human ears.
