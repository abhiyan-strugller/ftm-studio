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

# Publishing (05:54 Edmonton)
- Sent out: the sharper encode, CRF 17 with maxrate 4300k, 4.3 Mbps, 34.3 MB. At CRF 21 the soft backgrounds only needed 2.5 Mbps, and PRODUCTION.md wants about 4 or more. Soft, close-up films like this one can start at CRF 17.
- Checked on that exact file: both speech recognisers read every word and number, -14.0 LUFS, -2.0 dBTP, "AI illustration" readable in all 1,807 frames, no jumps outside the cuts.
- Not checked: whether GitHub Pages already serves the file (github.io is refused here). The raw GitHub copy has the right bytes.

# Setup for the next run (about 3 minutes, `setup.sh` and `realism/setup.sh` both fail on this network)
- `python3 -m venv video-engine/.venv`, then `pip install bpy cairocffi opencv-python-headless numpy scipy soundfile soxr kokoro-onnx sherpa-onnx OpenEXR opencolorio` (25 s).
- Models in `video-engine/.models/` with `ASR_DIR` pointing there: `kokoro/` (kokoro-onnx release `model-files-v1.0`), `parakeet/` and `whisper/` (sherpa-onnx release `asr-models`), about one minute. Keep that folder out of git (`.git/info/exclude`).
- Total: started 05:10, facts 05:19, voice 05:27, last still 05:46, first full film 05:50, published 05:54.
