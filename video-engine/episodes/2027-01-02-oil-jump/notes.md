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
