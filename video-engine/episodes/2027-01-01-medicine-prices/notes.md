# Build notes (2027-01-01 morning run, times are Edmonton)
- Fallbacks, as in the last news films: Kokoro voice (Qwen3-TTS cannot be loaded, its host is refused), photo-looking Blender stills with a depth picture (the photo model cannot be loaded), parakeet and whisper through sherpa-onnx instead of faster-whisper. No web page could be opened, facts were read in search results.
- Kokoro says "Ozempic" in a way both recognisers mishear. Written as "Ohzempic" in lines.json it is heard correctly by both. Screen and script keep the right spelling (SHOW in timeline.py).
- Stills are rendered at full size this time (1080x1920, 60 to 80 s each on four cores). Sharper than the 85 % stills of Dec 31.
- Orange pill bottles look real with four things: coloured see-through plastic with smudges, a shadow ray that lets orange light through, a label that stands off the wall by 0.16 mm, and tablets inside.
- Things that really fell: the heap in front of the bottle (`drop()` in scenes.py). Use the simple CYLINDER and CAPSULE collision shapes: 5 s. With convex hulls the same scene did not finish in 3 minutes.
- White puff needs a dark wall. The first version (cream tiles, green inhaler) was thrown away.
- Panel, captions and sources leave about y 540 to 1300 free for the subject. Two stills (coins, broken tablet) sat too low at first and were rendered again with the camera aimed lower.
- A spinning counter wheel needs its blur from the speed of the digit, not from its position, otherwise it stays blurred when it stands still.
