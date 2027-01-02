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

# Second run (2026-12-31 evening, Edmonton): finishing the film for 2027-01-01 12:00
**State.** 21:10 the first run had died at 01:19 while composing; its pictures and sound were not saved, everything else was. Work goes on in branch `claude/pensive-cori-tlmeev`. Folder renamed to the new slot date. Tools ready in 1 minute (pip list from the cash-machine notes), models in 2 minutes in `video-engine/.models/` (`ASR_DIR`).
- 21:16 every shot rendered as two rough pictures in four parallel processes (62 s) and sent through the whole film chain (15 s).
- 21:19 big render started again from the saved timeline, two workers with two threads each. 1,525 pictures, 10 s (city) to 14 s (reader, card) each per worker, so about 2 h 40 min. Four workers with one thread: same speed. Denoiser: only 2 s of it.
- Held back from the queue until fixed: S8, S11, S16, S18b (words on top of things that carry words themselves).
- 21:31 the four held shots fixed as rough pictures and queued behind the others. S8: both parcels land earlier and roll on into the street, past the gold wire; wires now pass in front of the letters, not behind them (depth test in `fx_S8`). S11: the same things in the same place in both rooms, a little smaller. S16: a short wide bill (`billpic`) that lies above the captions. S18b: new layout, web page on top, phone left, card right, tag under the card, nothing under the captions. Captions that are a little too long are now set slightly smaller and stay on one line (62 px at the least), so they cover less picture.
- Third fact check: nothing had to change.
- 21:40 looked at every other shot at full size before it was rendered and moved four more: S15 (stacks further away, so the top of the Canada stack no longer stands behind the big number), S18a (readers lower, clear of the title), S13 (whole example line visible, lines fade before they reach the captions, SPECIMEN moved to the far end of the strip), S19b (no source line across the bright crack). The source of the 15.6 billion now stays on screen for the whole opening.
- 21:44 voice made again with the saved recipe; line starts and frame count (2,534) identical to the saved timeline after 7 ms less pause behind l15. Both recognisers read every line right. S12b now goes dark on the word "dark" (before, the lights went out half a second after it). S2a turned the other way round, so that the gold plate ends up between title and captions instead of under them.
- 21:58 l15 solved: "But a US shop ..." (and "US" written without dots for the voice) is read right by both recognisers alone AND inside the whole film; "And a U.S. shop" never was (84 takes). Logic fits too. The line starts 84 ms later, no cut moved. Sound mixed: -14.1 LUFS, true peak -2.7 dBTP, voice 12 dB above the music, 10.6 dB above everything else.
- 22:16 455 of 1,522 pictures, parts up to 9.5 s composed and looked at full size. Only the render workers, preparing and composing run now (8.7 pictures a minute); every test picture costs speed.
- 22:37 670 pictures, composed up to 20 s, all looked at full size: clean.
- 22:50 831 pictures, composed up to 32.7 s except S8. The counter's last digit now rolls inside its own window (before, the 8 crossed the words "payment no." for a moment).
- 22:53 to 22:59 THE DISK WAS FULL (this machine only gives about 70 GB). Rendered pictures are 25 MB each and the prepared ones 35 MB, so a film of 1,500 pictures fills it. The renderer went on and left 53 broken or empty pictures (S13, S15), the driver died. Fixed: prepared pictures of finished shots deleted (they can be made again), every picture loaded and checked (`code/okeys.py`), the 53 broken ones deleted and queued again, all composed parts counted frame by frame (complete). `driver.py` now throws prepared pictures away as soon as a shot is composed, `render.py` stops when space runs out instead of saving broken files.
- 23:32 1,170 of 1,522 pictures, everything up to shot 7 and shots 9 to 14 composed. S8, S18b, S16, S11 and the two gaps left.
- 00:05 1,470 pictures; only S16 and the gap in S13 left. S8, S11, S15, S18 looked at full size. Titles now fade as one piece (before, the inner outlines of the letters showed for a few frames), so the finished stretches are composed once more at the end.
- 00:13 all 1,522 pictures rendered and checked (none damaged), first complete set of stretches composed. 30 stretches are being composed once more with the cleaner titles.

# Third run (2027-01-01 16:34 to 19:55, Edmonton): built unattended from the saved code, published for 2027-01-02 12:00
- Both runs before died on the usage limit, not on the film. This time nobody watched: `unattended.py` with `steps.txt` (plan, voice, sound, render, film, check). Voice 13 min, render and composing 2 h 57 min, encode 1 min, checks 5 min. 1,522 pictures, none damaged, smallest free disk space 9.6 GB.
- `code/rebuild_voice.py` makes the approved voice again: the line lengths in timeline.json tell which take was kept. Every line within 1 ms.
- **Result.** out/card-chip.mp4: 84.47 s, 75.3 MB, 6.85 Mbps video, 1080x1920, 30 fps, -14.4 LUFS, peak -3.0 dB. Whisper reads all 230 words, parakeet hears "switch" for "switched". AAC at 192k made two sharp sounds 2 dB louder, so the sound was encoded again at 256k from the same mix, picture untouched.
- Looked at before publishing: every second, all nine flagged jumps (wanted: codes lock in, readers wake up, titles change).
- `check.py safe` had a threshold on the wrong scale and found no text at all. Fixed (0.45 instead of 115).
