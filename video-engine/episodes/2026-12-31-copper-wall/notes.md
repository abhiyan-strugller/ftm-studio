# Build notes (2026-12-31 afternoon run, times are Edmonton)
- Tools: same as this morning (Kokoro, Blender stills with a depth picture, parakeet and whisper through sherpa-onnx). Qwen voice and the photo model cannot be loaded here. No web page could be opened, facts were read in search results.
- Picture idea: a normal painted wall opens in the first second (`opening()` in comp.py: a second still of the closed wall, a noise mask that grows, a gypsum rim, falling chips). Both stills use the same camera and lights.
- Metal looks real when three things are in the material: brown touched areas, dark spots, hairline scratches (`copper()` in scenes.py). Light that bounces inside a tube turns far too red: taken back in `picture()` for shot D.
- Refined copper plates: about 30 sheets per stack with wobbly edges and a rough bump, steel bands, pallet. No texture files.
- Trap: `bpy.ops` calls get slower with every object. A warehouse built box by box did not finish in 4 minutes. Build one stack and one pallet, then `o.copy()` with shared meshes: 50 s in total.
- Trap: the depth map is made by one core before the render starts (20 to 30 s for heavy scenes). Run two shots at the same time so that the other cores are busy.
- Text checks: the coordinator corrected two lines after the first voice take. Re-recording two lines and the timeline took 90 s, the stills were not touched.

**Result (14:52 Edmonton).** out/copper-wall.mp4: 58.23 s, 33.9 MB, 4.4 Mbps video (CRF 17, maxrate 4400k), 1080x1920, 30 fps. Started 14:13, story chosen 14:18, facts and script 14:23, voice corrected 14:28, last still 14:47, encode 14:51.
- The film first had a snow cap on the outdoor plates: it looked like a sheet of paper and was thrown away. Shot H is now the bare plates with light snowfall.
- Shots 4 and 7 (30 %, "small") are tighter crops of the stills before them, not new pictures: no time for two more renders.
