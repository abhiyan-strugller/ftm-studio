# Build notes: What a quarter really costs to make (coin press, made 2027-01-02, times are Edmonton)
**State.** Facts in facts.md, words in script.md, look in prompt.md. Everything was checked from search results, no page could be opened (usmint.gov is blocked here).
- 00:14 start; 00:19 facts, script, prompt; 00:33 voice; 00:42 all shots as stills; 01:02 rough run of the whole film started.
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
