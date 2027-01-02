# Build notes (2027-01-02 morning run, times are Edmonton)
- Fallbacks, as in the last news films: Kokoro voice (Qwen3-TTS cannot be loaded, its host is refused), photo-looking Blender stills, parakeet and whisper through sherpa-onnx. No web page could be opened, facts were read in search results.
- **A heavy thing that moves for real, from a handful of stills.** The drum is rendered alone at six heights on a clear ground (`shot_d0` to `d5`), and the yard with a drum that the camera cannot see but that still throws its shadow and mirror image (`shot_g0` to `g6`, half size, used as a ratio on the sharp empty yard `shot_A`). comp.py picks the nearest height and moves it the last centimetres. 20 s a height. Height over time is one function: `motion()` in comp.py.
- Cut-outs: Blender saves straight alpha, so the edge pixels have a light line. `cutout()` lets the inside colour run over the edge. Without it the drum had a dotted white rim.
- Filling 42 jugs is two stills (empty, full) and a mask (red = which jug, green = height in the jug). `jugs()` in comp.py.
- Number tiles and coins fall in as pieces of the finished still (`tiles()`, `coins()`).
- Rings in the puddle follow the drum's foot; `shot_w` shows where water lies. At first they were far too weak, look at them at full size.
- A plate never shows before its first line (empty plates looked like a mistake).
- No word "rocket" and nothing that launches: the story sits next to real strikes. Chosen by the main session after the first script.
- Snow on an edge: height from a smooth noise field. With six octaves it looked like torn paper.

# Changing something quickly (run inside this folder, `export PY=../../.venv/bin/python ASR_DIR=../../.models`)
- On-screen text: REC, SRC or TAGS in code/overlay.py. Then delete the parts that hold those seconds (frames = seconds x 30, list in code/parts.txt): `rm frames/part_<start>.mp4`, and `sh code/render_all.sh && sh code/finish.sh && sh code/check_all.sh`. One part takes about 2 minutes, four at once.
- Spoken line: code/lines.json (and SHOW in code/timeline.py if it has numbers), `$PY code/voice.py x <line id>`, `$PY code/timeline.py`, `$PY code/audio.py > audio/mix_report.txt`, then `rm frames/part_*` and the three scripts above. About 10 minutes.
- Picture: the shot in code/scenes.py, `rm frames/s/<shot>.png`, `sh code/final.sh <its entry in code/shots.txt>`, then its parts as above.
- Single frames before building: `sh code/st.sh frames/t/a.jpg 800 <frame> <frame> ...`

# Publishing (05:49 Edmonton, 39 minutes after the start)
- Published file: out/oil-jump.mp4, sha256 5aa43fad, 54.7 s, 33.2 MB, 4.6 Mbps video (CRF 17, maxrate 4600k), -14.1 LUFS, true peak -2.5 dBTP, voice 11 dB above music, 173 of 173 words in both recognisers.
- Clock: claimed 05:12, build agent 05:15, script 05:22, first finished stills 05:27, unattended build 05:40, film ready 05:47, published 05:49.
- The main session checked along the way instead of only at the end, and every find was free to fix at that point: the script before the voice ("rocket" right after strikes on Iran), the first stills (white rim, feather like a net), the small print in code/overlay.py against facts.md (one badge said something that no source said). Reading the small print is worth it, pictures do not show a wrong claim.
- The agent was started for the foreground, this machine ran it in the background again.
- The voice is the Kokoro fallback. Nobody has listened to it, only recognisers and level meters have.

# Leads left for the next news run (not checked to our standard)
- US import tax on Canadian cars and car parts from 25 % to 35 %, signed Dec 31, said to start about a week later; for cars that follow the trade agreement only the non-US content counts (CNN, NBC, ABC, Fox Business). Close to copper-wall of Dec 31, so check the three-day rule.
- Since Jan 1: 16 states raised the minimum wage; the IRS charges 8 % instead of 7 % on unpaid tax from January to March.
- Oil trades again on Sunday at 6 p.m. New York time. A follow-up needs real prices, not guesses.
