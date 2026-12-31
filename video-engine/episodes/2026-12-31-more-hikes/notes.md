# Build notes (2026-12-31 morning run, times are Edmonton)
- Tools: same environment as the last news films. Qwen voice, the photo model and faster-whisper cannot be loaded (their hosts are refused), so: Kokoro, Blender stills with a depth picture, parakeet and whisper through sherpa-onnx. No page could be opened (WebFetch refused), facts were read in search results.
- Stills: 85 % size, 48 to 75 s each on four cores with denoising, then Lanczos and a light sharpening. The three things that made them look photographed: free panoramas from bpy as light, a real object far out of focus behind the subject, and wear (rubbed card rims, scratches, tarnish).
- The tokens in the jar really fell in (`jarset()` in scenes.py, rigid bodies, about 10 s). Nothing cuts through itself, unlike piles placed by hand.
- Hollow curve tubes show black holes at their ends: `use_fill_caps` in `tube()`.
- Depth moves bend straight objects that stand against a far background (mug handle, jar). Keep the sideways parallax at 8 to 12 px there and slide the whole frame instead.
- A waiting loop like `while pgrep -f "render.sh A"` inside `sh -c` finds its own command line and never ends. Cost two minutes here. Wait for a file instead.
- `rr()` in overlay.py now limits the corner radius: panels no longer flash a bow-tie shape in their first frame.
- One rendered still (binder clip, close) was thrown away: too dark, out of focus. Shot 3 is a tighter crop of the pages with the pen tip instead.
- The steam over the mug is there but hardly visible, the number plate covers most of it.

**Result (05:51 Edmonton).** out/more-hikes.mp4: 60.23 s, 20.6 MB, 2.5 Mbps video at CRF 21 (soft backgrounds need few bits, the 5 Mbps limit was never reached), 1080x1920, 30 fps, -14.0 LUFS, true peak -2.0 dBTP, voice 11 dB above music. A second encode of the same parts, out/alt/more-hikes-crf17.mp4 (CRF 17, 34.3 MB), has slightly smoother gradients in the blurred backgrounds. 05:10 to 05:54 in total.
- The two biggest jumps in the frame check (933 and 1027) are the stripe crossing between a light and a dark picture. Looked at frame by frame: smooth. The "flicker" frames are captions changing.
