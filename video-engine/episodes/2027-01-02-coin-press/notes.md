# Build notes: What a quarter really costs to make (coin press, made 2027-01-02, times are Edmonton)
**State.** Facts in facts.md, words in script.md, look in prompt.md. Everything was checked from search results, no page could be opened (usmint.gov is blocked here).
- 00:14 start; 00:19 facts, script, prompt; 00:33 voice; 00:42 all shots as stills; 01:02 to 01:56 rough run of the whole film (small pictures, all stretches, encode, every check), then the cent shots again; 02:03 unattended build started.
- Corrections from the main session at 00:29: the title no longer ties 100 tons to the quarter (the Mint gives no number per coin), "everyday coins" in the Winnipeg line, CoinNews as the source of the costs. The new law on a cheaper nickel is only in caption.txt: spoken it would have made the film longer than 80 seconds.
- Voice: Kokoro (am_fenrir + am_michael), 26 lines, 15 takes each, liveliest take that both recognisers read correctly. In the finished mix parakeet hears all 215 words. Whisper reads the whole film in long pieces and writes cents as dollars there ("$0.10"), so `code/linecheck.py` also reads the mix line by line: every number right in both, one "and" heard as "an".
- Music and effects: `code/audio.py`, voice 12 dB above the music, -14.1 LUFS, peak -2.7 dB.

**How it is built**
- `code/parts.py`: `solid()` makes every round body, whole or cut open, with a second shape for the strike (shape key). The coin design is one drawn height picture; dies use the same picture turned inside out, so metal and die really fit.
- `code/shots.py` = when, what, camera. `code/draw.py` = pressure rings, arrows, pulses, and `real()`. `code/overlay.py` = words. `code/comp.py` joins them; its soft join is now a vertical whip without any brightening.
- **Real speed without flicker (S1b):** 12.5 strikes a second = 5 strikes in 12 film pictures. Twelve moments of one stroke are rendered once; every film picture is the average of the moments its shutter sees. `code/strobe.py` counts flashes in every part of the finished film and is part of the check step.
- `sh t.sh .3 .3,.75 name 8 240 S6 S7` = rough stills through the whole film chain. `SP=2 NP=2 TH=2 sh t.sh .8 ...` = real size.

**What broke, and the fix**
- This machine is about 1.8 times slower tonight than on 1 January: the old film's shot S20 took 17 to 18 s instead of 9.3 s in the same test. So pictures are rendered at 80 % size (864 x 1536) and enlarged in `interp.look`; side by side with a full-size picture no difference was visible, and it takes half the time. The film itself is 1080 x 1920. `RS=1 sh code/render_all.sh` renders full size.
- Lying discs and faces were black: a big soft light high behind the scene and a larger one behind the camera.
- Small one-cent discs looked like balls: smooth shading over their edges; `set_sharp_from_angle`.
- Tool steel looked like smoke: weaker, stretched noise.
- OpenCV cannot remap a picture with more than 32,767 rows: heights are now looked up as a grid.
- Width of a portrait picture at distance d with a 50 mm lens is only 0.4 d: dies were cut off at the sides.
- Cents that jumped into the picture from far away left torn pieces in the in-between pictures: now they are pushed up out of their wells, a short real movement; the flying ones end inside the Treasury box instead of vanishing.
- The rough run found three more: `shots_times.py` was missing (contact sheets), the flywheel tag left the picture, and the first version of the real-speed shot flickered in 3.9 % of the picture. With a longer shutter it is 1.3 % (limit 3 %), whole picture 0 flashes a second.
- `check.txt` lists "jumps" at pictures 37 and 38 (the strike, wanted) and where big headings appear (1285, 1357, 2105, 2280).

**Rough run, result:** 2,300 pictures, 76.7 s, -14.2 LUFS, peak -2.7 dB, parakeet 215 of 215 words, whisper differs in one word ("costs" for "cost"), all words inside the safe area, all tags on their part, strobe check passed, both sides of moving shots looked at (about 190 neighbouring pictures).

**Render plan** (two real pictures of every shot at 80 % size, two samples, two workers with two threads):
| Shot | film seconds | pictures | s each |
|---|---|---|---|
| S1a | 2.9 | 37 | 16.4 |
| S1b | 2.0 | 12 | 12.2 |
| S2 | 4.1 | 39 | 14.8 |
| S3 | 3.4 | 31 | 11.5 |
| S4 | 1.4 | 15 | 15.5 |
| S5 | 3.7 | 29 | 10.4 |
| S6 | 3.8 | 30 | 13.1 |
| S7 | 2.4 | 28 | 13.5 |
| S8 | 3.8 | 30 | 11.3 |
| S9 | 4.5 | 24 | 14.8 |
| S10 | 2.3 | 26 | 14.2 |
| S11 | 6.6 | 42 | 14.0 |
| S12 | 3.7 | 36 | 11.6 |
| S13 | 4.8 | 46 | 12.1 |
| S14 | 4.5 | 44 | 11.8 |
| S15 | 4.2 | 22 | 12.3 |
| S16 | 4.6 | 30 | 12.4 |
| S17 | 6.6 | 27 | 15.2 |
| S18 | 7.5 | 30 | 6.4 |
| sum | 76.7 | 578 | 7382 s, two workers 62 min |

Composing runs next to the render (one process, low priority) and needs about 10 to 15 minutes after it, encode and checks about 6. Plan: about 85 to 90 minutes in all.
**Disk.** A picture at 80 % is about 24 MB, 578 pictures = 14 GB; prepared pictures at most 8 GB; 48 GB free.

## When it is finished
out/coin-press.mp4, out/check.txt, out/sheet_seconds_*.jpg (one picture per second), out/sheet_cuts_*.jpg (both sides of every cut).

## After the build (main session, 03:40 to 03:55)
- Looked at every second, both sides of every cut and six strips of neighbouring pictures: no smears, no ghosts.
- One fault: in S6 the line of the tag "lower die" ran into the caption, and the line of "upper die" through a subline that stood there for only half a second. Fixed in `code/overlay.py` (the square of "lower die" never goes below 1338, subline taken out). Only the stretches 521 and 578 were composed again: move `frames/part_521.mp4` and `frames/part_578.mp4` away, run `code/driver.py` (under two minutes), then `code/finish.sh` and the checks.
- `check.py safe` cannot see a tag that lies on a caption. Look at every tag whose part moves down.
- The Agent call went to the background although the foreground was asked for. The main session stayed awake with short waits and used them for its own fact check and a look at the stills, which found the 100 tons title and four misplaced words before the big render.
- **Result.** out/coin-press.mp4: 76.67 s, 69.4 MB, 6.96 Mbps video, -14.2 LUFS, peak -2.7 dB, 215 of 215 words, strobe check passed. Published at 03:51 for 2027-01-03 12:00.
