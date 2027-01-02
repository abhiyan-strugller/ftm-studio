# engine: everything that is the same in every film

An episode writes only its words, pictures, look and music idea. Read this page and the four small files in `example/code/` (a complete 9-second film), then ask `help`. No older episode, no source code.

Commands, inside the episode folder, `PY=../../.venv/bin/python` (made by `setup.sh`):

| `$PY ../../engine ...` | |
|---|---|
| `voice` | speaks `code/lines.txt`: several takes a line, both recognisers read each, the liveliest correct one stays. Writes when every word is spoken. `voice l3` = l3 again |
| `render --draft` | every picture small and quick; `render --draft A`, or `S1:12.3` = moving shot at second 12.3 |
| `look` | frames as they will be, with all words: `look`, `look A 12.3 cuts` -> `frames/look_1.jpg`, full size in `frames/look/` |
| `render` | final pictures, only what is missing or whose code has changed |
| `sound` | music, effects and voice -> -14 LUFS, voice 11 dB above the music |
| `film` | composes what is missing or changed, joins, encodes by PRODUCTION.md -> `out/<slug>.mp4` |
| `check` | file, text area, tags, label in every frame, frozen or broken frames, loop, loudness, words by both recognisers -> `out/check.txt`, `out/contact-sheet.jpg`. FAIL = do not publish, LOOK = look and decide |
| `looks` | how every film so far looked, one line each: the new one looks different |
| `help film` `blender` `motion` `sound` | all you can call, with arguments, one line each |

What an episode writes:

| file | |
|---|---|
| `code/lines.txt` | `voice: af_heart` (news) or `am_fenrir+am_michael` (education), `speed: 1.05`, then `l1 \| pause after it \| text`. `{seventeen=17}`: spoken one way, shown another; also for words the voice gets wrong. `accept: a = b`: a name the recognisers spell their own way |
| `code/scenes.py` | one function per picture. News: `from engine.blender import *`, photographs with worn materials, lens, light and `point("slot", ...)` for tags. Education: `from engine.motion import *`, `def S1(a, b)` with `move(thing, fn)` and `camera(fn)`; every third frame is rendered, those between are calculated |
| `code/film.py` | first line: its look in one sentence. LANE, CUTS, CAM, STYLE, GRADE, SOURCES, TAGS, PANELS, and its own `transition`, `effects`, `panel`, `row_<kind>`, `tag_box` |
| `code/music.py` | `music(m)` and `effects(s)` from the instruments of the engine or its own |
| from other tools | a photo: `frames/s/A.png` with `A_depth.png` (white = near), no function needed; a voice: `voice: files` in lines.txt and `frames/audio/lines/l1.wav` |
| `steps.txt`, `caption.txt` | steps.txt as in the example; then `unattended.py start <episode> --slot ... --slug <folder name without its date>` |

**Its own film.** The defaults are plain on purpose. Colours, lettering, panel, transition, camera and music come from the story, never from the example or an older film.

**Order.** `voice` first, all times hang on it (`T.word("l2", "money")`, never a typed second). Then all shots as drafts, words on them, `look`, correct, full-size `render` of one shot to judge materials, `sound`, commit, `unattended.py start`.

**Places** in the 1080 x 1920 picture: all words within x 40 to 1040, y 154 to 1574. Page name and label at the top, panel from y 236, captions around y 1440, source strip below them. The subject belongs between y 540 and 1300.

**Learned the hard way**
- Look at frames in full size: thin sheets that cut into each other (leave 2 mm of air), a tag on the wrong part, letters on a busy spot.
- Parallax (`par`) 8 to 12 for straight things in front of a far background, up to 30 for close-ups; more bends edges.
- Gold, copper and chrome show what is behind the camera: put a big soft light there.
- Build a thing once, then `copy()` or `merge()`: a thousand copies cost nothing, a thousand newly built things minutes.
- No readable real document, brand, coin or banknote: `bars()` instead of small print, SPECIMEN on money.
- A sound for every cut and every stamp, quiet ones in between; the big one only once.
- Time on 4 cores: a photograph about 2 minutes, a rendered key of a moving shot 5 to 7 seconds (60 s of film = 600 keys = about an hour), composing 1 minute for 10 s of news and 3 for 10 s of education.
- A fault in the engine: repair it here, build `example/` again (`unattended.py start video-engine/engine/example --slug example`, 5 minutes, must pass), commit it on its own. What only one film needs stays in that film.
