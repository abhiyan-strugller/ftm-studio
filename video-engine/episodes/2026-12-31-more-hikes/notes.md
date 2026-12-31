# Build notes (2026-12-31 morning run, times are Edmonton)
- Tools: same environment as the last news films. Qwen voice, the photo model and faster-whisper cannot be loaded (their hosts are refused), so: Kokoro, Blender stills with a depth picture, parakeet and whisper through sherpa-onnx. No page could be opened (WebFetch refused), facts were read in search results.
- Stills: 85 % size, 48 to 75 s each on four cores with denoising, then Lanczos and a light sharpening. The three things that made them look photographed: free panoramas from bpy as light, a real object far out of focus behind the subject, and wear (rubbed card rims, scratches, tarnish).
- The tokens in the jar really fell in (`jarset()` in scenes.py, rigid bodies, about 10 s). Nothing cuts through itself, unlike piles placed by hand.
- Hollow curve tubes show black holes at their ends: `use_fill_caps` in `tube()`.
- Depth moves bend straight objects that stand against a far background (mug handle, jar). Keep the sideways parallax at 8 to 12 px there and slide the whole frame instead.
- A waiting loop like `while pgrep -f "render.sh A"` inside `sh -c` finds its own command line and never ends. Cost two minutes here. Wait for a file instead.
- `rr()` in overlay.py now limits the corner radius: panels no longer flash a bow-tie shape in their first frame.
