# story engine (character-led reels)

`sh engines/run.sh story input/reels/<slug>.json` -> output/reels/<slug>/<slug>.mp4 (1080x1920, Kokoro voice + procedural bed).
Same reel JSON as every other engine (slides: hook / body / take / end, optional `chart`), plus optional fields:

| field | where | values |
|---|---|---|
| `type` | reel | `news` (navy/gold, skyline), `education` (deep green, hills), `awareness` (maroon/amber, embers). Sets background, palette and the corner chip (NEWS / LEARN / WATCH OUT). |
| `scene` | reel or slide | `boulder` (debt/interest keeps you pushing), `growth` (compounding stairs), `leak` (fees/inflation draining a jar), `scam` (phone + bait hook), `shield` (protect yourself steps), `city` (market skyline, arrow follows up/down words). Auto-picked from the slide words when omitted. |
| `label` | reel or slide | text on the boulder (default `$`) |
| `bubbles` | reel | up to 3 short phone-message strings for the `scam` scene |

One original recurring character (egg head, no real person). Numbers are only whatever the doc contains; the engine never invents figures.
Samples: samples/story/*.json
