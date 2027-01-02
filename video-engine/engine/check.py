"""The command check: looks at every frame of the finished film and listens to it. Writes out/check.txt and out/contact-sheet.jpg.
OK = fine, LOOK = look at these frames yourself and decide, FAIL = must not be published (the command ends with an error)."""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

from .draw import row_time
from .episode import FPS, H, NAME, SAFE, SLUG, W, path
from .picture import film_now, pool, rate, sheet
from .sound import level, loudness, speaking
from .speech import differences, hear, in_both, script, sound_of

_lines = []


def say(kind, what, text):
    _lines.append((kind, f"{kind:5} {what:10} {text}"))
    print(_lines[-1][1], flush=True)


def runs(mask):
    """[True, True, False, True] -> [(0, 2), (3, 4)]"""
    e = np.flatnonzero(np.diff(np.concatenate([[0], np.asarray(mask, int), [0]])))
    return list(zip(e[::2], e[1::2]))


def at(frames, n=8):
    f = [f"{i / FPS:.2f} s" for i in frames]
    return ", ".join(f[:n]) + (f" and {len(f) - n} more" if len(f) > n else "")


def _extent(job):
    """box around all letters and boxes in these frames"""
    f, pic, words = film_now()
    out = []
    for fr in range(*job):
        letters, _ = words.paint(fr, lambda tag: pic.place(tag[0], tag[1], fr))      # keep the surface: its memory goes with it
        a = np.frombuffer(letters.get_data(), np.uint8).reshape(H, -1, 4)[..., 3] > 20
        y, x = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0))
        out.append((fr, x[0], y[0], x[-1], y[-1]) if len(y) else (fr, 540, 960, 540, 960))
    return out


def file(f, mp4):
    d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", mp4], capture_output=True, text=True, check=True).stdout)
    v, a = (next((s for s in d["streams"] if s["codec_type"] == k), {}) for k in ("video", "audio"))
    size, sec = int(d["format"]["size"]) / 1e6, float(d["format"]["duration"])
    have = v.get("codec_name"), v.get("width"), v.get("height"), v.get("r_frame_rate"), v.get("pix_fmt"), a.get("codec_name"), a.get("sample_rate")
    good = have == ("h264", W, H, "30/1", "yuv420p", "aac", "48000") and int(v["nb_frames"]) == f.frames and abs(sec - f.end) < .1 and size <= rate(f.lane, f.end)[2]
    say("OK" if good else "FAIL", "file", f"{have[1]}x{have[2]} {have[3]} fps {have[0]} {have[4]}, {have[5]} {have[6]}, {v['nb_frames']} frames of {f.frames}, {sec:.2f} s, {size:.1f} MB, {int(v.get('bit_rate', 0)) / 1e6:.2f} Mbit/s")


def text_area(f, pic, words):
    step = max(20, f.frames // (4 * (os.cpu_count() or 4)))
    E = sorted(e for part in pool(_extent, [(a, min(f.frames, a + step)) for a in range(0, f.frames, step)]) for e in part)
    x0, y0, x1, y1 = min(e[1] for e in E), min(e[2] for e in E), max(e[3] for e in E), max(e[4] for e in E)
    bad = [e[0] for e in E if e[1] < SAFE[0] or e[2] < SAFE[1] or e[3] > SAFE[2] or e[4] > SAFE[3]]
    say("FAIL" if bad else "OK", "text area", f"all words lie within x {x0} to {x1}, y {y0} to {y1}; allowed x {SAFE[0]} to {SAFE[2]}, y {SAFE[1]} to {SAFE[3]}" + (f"; outside at {at(bad)}" if bad else f" ({len(E)} frames)"))
    off = []
    for tag in f.tags:
        for u in np.linspace(0, 1, 9):
            fr = min(f.frames - 1, int((tag[2] + (tag[3] - tag[2]) * u) * FPS))
            x, y = pic.place(tag[0], tag[1], fr)
            if not (20 < x < 1060 and 150 < y < 1570):
                off.append(f"{tag[4].splitlines()[0]!r} at {fr / FPS:.2f} s ({x:.0f}, {y:.0f})")
                break
    if off:
        say("LOOK", "tags", "the point leaves the picture: " + "; ".join(off))
    short = [f"{r.text if isinstance(r.text, str) else 'a row'!r} {left:.1f} s" for p in f.panels if p.t1 < f.end for r in p.rows for left in [p.t1 - .22 - max(p.t0, (r.at or p.t0) + row_time(r))] if left < .95]
    if short:
        say("LOOK", "panels", "complete for less than 1 s before the panel goes: " + "; ".join(short))


def frames(f, mp4, words):
    """one pass through the film: label, standstill, black frames, flicker, jumps, loop, contact sheet"""
    ends = [(s, a, b) for s, a, b in f.cuts]
    want = {min(f.frames - 1, k * FPS): f"{k} s" for k in range(4)}
    for s, a, b in ends:
        want.update({a + int((b - a) * .45): s, a + int((b - a) * .86): s})
    want.update({a: f"cut to {s}" for s, a, _ in ends[1:]})
    want[f.frames - 1] = "last frame"
    core, around = words.label_masks()
    x0, x1 = (q := np.flatnonzero(core.any(0)))[0] - 9, q[-1] + 10
    y0, y1 = (q := np.flatnonzero(core.any(1)))[0] - 9, q[-1] + 10
    core, around = core[y0:y1, x0:x1], around[y0:y1, x0:x1]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", mp4, "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    Y, label, n = [], [], W * H
    while len(buf := p.stdout.read(n)) == n:
        g = np.frombuffer(buf, np.uint8).reshape(H, W)
        c = g[y0:y1, x0:x1]
        label.append((c[core].mean(), c[around].mean()))
        Y.append(cv2.resize(g, (216, 384), interpolation=cv2.INTER_AREA).astype(np.float32))
    p.wait()
    Y, label = np.array(Y), np.array(label)
    light = words.st["text"][1] > .5                 # light letters, or dark ones on a light box
    diff = (label[:, 0] - label[:, 1]) * (1 if light else -1)
    bad = np.flatnonzero((diff < 45) | (label[:, 0] < 140 if light else label[:, 0] > 115))
    say("FAIL" if len(bad) else "OK", "label", f"{f.label!r} is readable in {len(Y) - len(bad)} of {len(Y)} frames, smallest contrast {diff.min():.0f} of 255 at {at([int(diff.argmin())])}" + (f"; weak at {at(bad)}" if len(bad) else ""))

    d, m, sd = np.abs(np.diff(Y, axis=0)).mean((1, 2)), Y.mean((1, 2)), Y.std((1, 2))
    still, dead = [r for r in runs(d < .05) if r[1] - r[0] >= 3], np.flatnonzero((m < 4) | (sd < 2))
    if still:
        say("FAIL", "standstill", "nothing moves at " + "; ".join(f"{a / FPS:.2f} to {b / FPS:.2f} s" for a, b in still[:8]))
    if len(dead):
        say("FAIL", "empty", f"black or empty frames at {at(dead)}")
    if not still and not len(dead):
        say("OK", "movement", f"no frozen and no empty frame, mean change {d.mean():.2f}")
    top = int(min(900, max([p.bottom for p in f.panels] + [240])) / H * 384) + 1      # between panels and captions: a new caption is no jump of the picture
    Z = Y[:, top:int(1280 / H * 384)]
    dz, dm = np.abs(np.diff(Z, axis=0)).mean((1, 2)), np.diff(Z.mean((1, 2)))
    cut = [a for _, a, _ in ends[1:]]
    clear = np.array([min([abs(i + 1 - c) for c in cut] or [99]) > 5 + max([f.overlap(k) for k in range(len(f.cuts))]) for i in range(len(dz))])
    med = np.array([np.median(dz[max(0, i - 7):i + 8]) for i in range(len(dz))])
    jumps = [i + 1 for i in np.flatnonzero(clear & (dz > 3 * med + 1))]
    flick = [i + 1 for i in range(len(dm) - 1) if clear[i] and dm[i] * dm[i + 1] < 0 and min(abs(dm[i]), abs(dm[i + 1])) > 1]
    if jumps:
        say("LOOK", "jumps", f"something changes suddenly outside a cut at {at(jumps)}")
    if flick:
        say("LOOK", "flicker", f"brightness goes up and down at {at(flick)}")
    loop = float(np.abs(Y[-1] - Y[0]).mean())
    say("OK" if loop < 12 else "LOOK", "loop", f"last and first frame differ by {loop:.1f} (below about 12 the repeat is hard to see)")

    c, i, cells = cv2.VideoCapture(mp4), 0, []
    for q in os.listdir(path("frames/review", "")):
        os.remove(path("frames/review", q))
    while (g := c.read())[0]:
        if i in want:
            cv2.imwrite(path("frames/review", f"{i:05d}.jpg"), g[1], [1, 95])
            cells.append((f"{want[i]}  {i / FPS:.2f} s", cv2.resize(g[1], (270, 480), interpolation=cv2.INTER_AREA)))
        i += 1
    sheet(cells, path("out", "contact-sheet.jpg"), 8)


def sound(f, mp4):
    import soundfile as sf
    I, peak = loudness(mp4)
    V, M, S = (sf.read(path("frames/audio", k + ".wav"))[0] for k in ("voice_clean", "music", "effects"))
    _, _, on = speaking(V.mean(1))
    gap, rest = level(V, on) - level(M, on), level(V, on) - level(M + S, on)
    good = abs(I + 14) <= .6 and peak <= -1 and gap >= 8
    say("OK" if good else "FAIL", "loudness", f"{I:.1f} LUFS (wanted -14), true peak {peak:.1f} dB, voice {gap:.1f} dB above the music, {rest:.1f} dB above music and effects")


def words_heard(mp4):
    L, accept = script()
    want = " ".join(x.said for x in L)
    heard = {k: hear(sound_of(mp4), 16000, k) for k in ("parakeet", "whisper")}
    D = {k: differences(want, h, accept) for k, h in heard.items()}
    both = in_both(D["parakeet"], D["whisper"])
    one = [f"{k}: {a or '(nothing)'} -> {b or '(nothing)'}" for k, d in D.items() for p, a, b in d if not any(p == q[0] for q in both)]
    n = len(want.split())
    if both:
        v = path("frames/audio/voice.wav")
        clean = in_both(*(differences(want, hear(sound_of(v), 16000, k), accept) for k in heard))
        say("FAIL", "speech", "both recognisers hear something else: " + "; ".join(f"{a or '(nothing)'} -> {b or '(nothing)'}" for _, a, b in both) + (" (also in the voice alone: change the line)" if clean else " (the voice alone is fine: music or effects cover it)"))
    else:
        say("OK", "speech", f"{n} words, both recognisers agree with the script" + (f", except for what only one of them heard: {'; '.join(one[:6])}" if one else ""))


def run(args):
    mp4 = args[0] if args else path("out", SLUG + ".mp4")
    if not os.path.exists(mp4):
        raise SystemExit(f"{mp4} is missing: run the command film first")
    f, pic, words = film_now()
    for fn, a in ((file, (f, mp4)), (text_area, (f, pic, words)), (frames, (f, mp4, words)), (sound, (f, mp4)), (words_heard, (mp4,))):
        try:
            fn(*a)
        except Exception as e:                       # a check that breaks is a failed check, and the others still run
            say("FAIL", fn.__name__, f"the check itself stopped: {type(e).__name__}: {e}")
    bad, look = (sum(k == q for k, _ in _lines) for q in ("FAIL", "LOOK"))
    end = f"RESULT: {'FAILED' if bad else 'passed'}, {bad} failed, {look} to look at. Now look at out/contact-sheet.jpg and, in full size, at frames/review/"
    print(end)
    with open(path("out", "check.txt"), "w", encoding="utf-8") as q:
        q.write(f"{NAME}\n" + "\n".join(t for _, t in _lines) + "\n" + end + "\n")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
