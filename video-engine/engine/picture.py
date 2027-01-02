"""Pictures: camera moves through a still with its depth picture, colour, cuts, composing in parallel parts, joining, encoding.
Everything an episode sees is r g b, 0 to 1, 1080 x 1920; places are pixels from the top left."""
import concurrent.futures as cf
import functools
import glob
import math
import multiprocessing
import os
import subprocess
import time
from types import SimpleNamespace

import cv2
import numpy as np

from .draw import Words, clamp, smooth, smoother
from .episode import ENGINE, FPS, H, ROOT, SLUG, W, Film, found, path

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
SY, SX = np.mgrid[0:240, 0:135].astype(np.float32) * 8 + 4      # the same places on a small grid: masks are made there and enlarged with big()
LUMA = np.array([[.299, .587, .114]], np.float32)


# ------------------------------------------------------------------ the camera
def cam(zoom=(1.04, 1.12), par=(14, -8), slide=-12, roll=.3, push=.02, at=(.5, .55), up=0):
    """One slow move. zoom from, to | par: near and far things shift against each other (pixels sideways, up and down; 8 to 12 if straight
    edges stand in front of a far background, otherwise 15 to 35) | slide: the whole frame (pixels) | roll: degrees | push: near things grow
    faster | at: point of the still the zoom is centred on (0..1) | up: moves the picture down (pixels)"""
    return SimpleNamespace(zoom=zoom, par=par, slide=slide, roll=roll, push=push, at=at, up=up)


def back(c, zoom=1.15):
    """a move that ends exactly where c begins: for the last shot, so that the film closes into a loop"""
    return cam((zoom, c.zoom[0]), (-c.par[0], -c.par[1]), -c.slide, -c.roll, -c.push, c.at, c.up)


class View:
    """what the episode's own functions get: which shot, when, and where things are on the screen"""

    def __init__(self, pic, shot, fr):
        i = pic.f.names.index(shot)
        self._pic, self.shot, self.fr, self.t = pic, shot, fr, fr / FPS
        self.still, self.start, self.end = pic.f.base(shot), pic.f.cuts[i][1] / FPS, pic.f.cuts[i][2] / FPS
        self.u = clamp((self.t - self.start) / (self.end - self.start))
        self.depth = None                                            # rendered shots: distance of every pixel

    def at(self, place):
        """a saved point (its name in scenes.py), or (x, y) from 0 to 1 on the still, or for rendered shots (x, y, z) in space -> pixels"""
        return self._pic.place(self.shot, place, self.fr)

    def on_still(self, name):
        """a saved point as a place on the still itself, 0 to 1 (for picture(), before the camera moves)"""
        return self._pic.spot(self.shot, name)

    def near(self, w=270, h=480):
        """how near things are (0 far .. 1 near) as the camera sees them now, as a small picture"""
        return self._pic.near(self.shot, self.fr, w, h)

    def load(self, name):
        """another still: its picture (uint16, r g b) and its depth"""
        return self._pic.load(name)


class Picture:
    def __init__(self, film, final=False):
        self.f, self.final, self._im, self._keys = film, final, {}, None
        moving = film.lane == "education"
        self.grading = {**GRADE, **(MOVING if moving else {}), **film.grade}
        if set(self.grading) != set(GRADE):
            raise SystemExit(f"GRADE knows {sorted(GRADE)}, not {sorted(set(film.grade) - set(GRADE))}")
        g = self.grading
        self.key_look = dict(bloom=g["bloom"], saturation=g["saturation"]) if moving else dict(bloom=1., saturation=1.34)
        if moving:                                                   # these two are done in real light, before the frames in between are made
            g["bloom"], g["saturation"] = 0, 1.
        r = np.hypot((XX - 540) / 820, (YY - 960) / 1350)
        self.vignette = (1 - g["vignette"] * np.clip(r - .40, 0, 1) ** 1.4)[..., None]
        self.low = (1 - g["low"] * np.clip((YY - 1200) / 320, 0, 1) ** 1.3)[..., None]
        q = np.random.default_rng(202)
        self.grain = [cv2.GaussianBlur(q.standard_normal((1984, 1144)).astype(np.float32), (0, 0), .6) for _ in range(6)]

    # -------------------------------------------------------------- stills and renders
    def rendered(self, shot):
        """is this a moving 3D shot (keys with depth and motion) and not a still?"""
        hit = found(self.f.base(shot), self.final)
        return bool(hit) and "times" in hit[1]

    @property
    def keys(self):
        if self._keys is None:
            from .keys import Keys
            self._keys = Keys(self.f, final=self.final, **self.key_look)
        return self._keys

    def load(self, s):
        """-> still as uint16 r g b (it may be larger than the film), nearness 0..1 in film size"""
        if s not in self._im:
            hit = found(s, self.final)
            if not hit:
                if self.final:
                    raise SystemExit(f"still {s} is not rendered yet")
                print(f"no still {s} yet: grey instead (command render)", flush=True)
            a = cv2.imread(f"{hit[0]}/{s}.png", cv2.IMREAD_UNCHANGED)[..., :3] if hit else np.full((H, W, 3), 90, np.uint8)
            d = cv2.imread(f"{hit[0]}/{s}_depth.png", 0) if hit else np.full((480, 270), 90, np.uint8)
            if d is None:
                raise SystemExit(f"{hit[0]}/{s}_depth.png is missing (white = near)")
            f = a[..., ::-1].astype(np.float32) * (257 if a.dtype == np.uint8 else 1)
            if a.shape[1] < W:
                f = np.clip(cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4), 0, 65535)
            f = np.clip(f + .32 * (f - cv2.GaussianBlur(f, (0, 0), 1.)), 0, 65535)
            d = cv2.dilate(d, np.ones((7, 7), np.uint8))             # near things keep their outline
            self._im[s] = f.astype(np.uint16), cv2.GaussianBlur(cv2.resize(d, (W, H)), (0, 0), 13).astype(np.float32) / 255
        return self._im[s]

    # -------------------------------------------------------------- the move
    def _move(self, i, fr):
        """zoom, depth push, parallax x and y, offset x and y, roll; screen = zoom * picture + offset"""
        s, a, b = self.f.cuts[i]
        x0, x1 = self.f.overlap(i), self.f.overlap(i + 1)
        a, b = a - x0, b + x1
        v = clamp((fr - a) / max(1, b - a))
        e = .80 * v + .20 * smooth(v)
        c = self.f.cam.get(s) or cam()
        z = c.zoom[0] + (c.zoom[1] - c.zoom[0]) * e
        k = e - .5
        return np.array([z, c.push * k, c.par[0] * k, c.par[1] * k, c.slide * k + c.at[0] * W * (1 - z), c.at[1] * H * (1 - z) + c.up, math.radians(c.roll * k * 2)])

    def geom(self, s, fr):
        i, n = self.f.names.index(s), self.f.names
        q = self._move(i, fr)
        for j, k in ((i - 1, i), (i, i + 1)):                        # two views of the same still: the camera glides from one to the other
            if 0 <= j and k < len(n) and (n[j], n[k]) in self.f.glide:
                p = (fr - (self.f.cuts[k][1] - 9)) / 18
                if 0 <= p <= 1:
                    p = smoother(p)
                    q = self._move(j, fr) * (1 - p) + self._move(k, fr) * p
        return [float(v) for v in q]

    @staticmethod
    def _maps(g, d):
        """for every pixel of the screen: where it lies in the picture"""
        z, dp, sx, sy, ox, oy, r = g
        zz, c, q = z * (1 + dp * (d - .5)), math.cos(r), math.sin(r)
        x, y = XX - 540, YY - 960
        return (540 - ox) / z + (c * x + q * y) / zz + sx * (d - .5) * 2, (960 - oy) / z + (-q * x + c * y) / zz + sy * (d - .5) * 2

    @staticmethod
    def _forward(g, x, y, d):
        """place in the picture -> place on the screen"""
        z, dp, sx, sy, ox, oy, r = g
        zz, c, q = z * (1 + dp * (d - .5)), math.cos(r), math.sin(r)
        x, y = (x - sx * (d - .5) * 2 - (540 - ox) / z) * zz, (y - sy * (d - .5) * 2 - (960 - oy) / z) * zz
        return 540 + c * x - q * y, 960 + q * x + c * y

    def view(self, v):
        a, d = self.load(v.still)
        own = self.f.hook("picture")
        if own:
            a, d = own(v, a, d)
        g, k = self.geom(v.shot, v.fr), a.shape[1] / W
        mx, my = self._maps(g, d)
        im = cv2.remap(a, mx * k + (k - 1) / 2, my * k + (k - 1) / 2, cv2.INTER_CUBIC if k * g[0] > .95 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return im.astype(np.float32) / 65535

    def moving(self, v):
        """a rendered shot; a CAM entry moves the finished picture a little more (loops, where the camera itself stands still)"""
        s, t = v.shot, v.t
        im, z = self.keys.frame(s, t)
        if s in self.f.cam:
            mx, my = self._maps(self.geom(s, v.fr), cv2.GaussianBlur(cv2.dilate(self.keys.nearness(s, z), np.ones((9, 9), np.uint8)), (0, 0), 10))
            im, z = (cv2.remap(a, mx, my, how, borderMode=cv2.BORDER_REFLECT) for a, how in ((im, cv2.INTER_CUBIC), (z, cv2.INTER_LINEAR)))
        v.depth = z
        return np.clip(self.keys.focused(s, t, self.keys.hazed(s, t, np.clip(im, 0, 1), z), z), 0, 1)

    def near(self, s, fr, w=270, h=480):
        if self.rendered(s):
            return cv2.resize(self.keys.nearness(s, self.keys.frame(s, fr / FPS)[1]), (w, h), interpolation=cv2.INTER_AREA)
        d = self.load(self.f.base(s))[1]
        z, _, _, _, ox, oy, _ = self.geom(s, fr)
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        return cv2.remap(d, (x + .5) * (W / w) / z - ox / z, (y + .5) * (H / h) / z - oy / z, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    def spot(self, s, name):
        """a saved point on the still, 0 to 1"""
        have = (found(self.f.base(s), self.final) or (0, dict(points={})))[1]["points"]
        if name not in have:
            raise SystemExit(f"shot {s}: no point {name!r} saved with the still {self.f.base(s)}, only {sorted(have)}")
        return have[name]

    def place(self, s, p, fr):
        """-> pixels on the screen"""
        if self.rendered(s):
            x, y, z = self.keys.place(s, p, fr / FPS)
            return self._forward(self.geom(s, fr), x, y, float(self.keys.nearness(s, np.float32(z)))) if s in self.f.cam else (x, y)
        p = self.spot(s, p) if isinstance(p, str) else p
        x, y = p[0] * W, p[1] * H
        d = float(self.load(self.f.base(s))[1][min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))])
        return self._forward(self.geom(s, fr), x, y, d)

    # -------------------------------------------------------------- one frame
    def shot(self, s, fr):
        v = View(self, s, fr)
        drawn = (self.f.hook("DRAWN") or {}).get(self.f.base(s))     # a shot that is made in code only: DRAWN = {shot: fn(v) -> picture}
        im = drawn(v) if drawn else self.moving(v) if self.rendered(s) else self.view(v)
        im = im * self.low
        own = self.f.hook("effects")
        return own(im, v) if own else im

    def finish(self, im, fr):
        """light bleeds a little, contrast, colour in the shadows, middle and lights, darker corners, grain"""
        g = self.grading
        im = np.clip(im, 0, 1).astype(np.float32)
        if g["bloom"]:
            s = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA)
            hi = s * np.clip((s.max(2, keepdims=True) - .76) / .24, 0, 1)
            hl = cv2.resize(cv2.GaussianBlur(hi, (0, 0), 5) * np.array([.12, .10, .09], np.float32) + cv2.GaussianBlur(hi, (0, 0), 22) * np.array([.09, .07, .06], np.float32), (W, H))
            im = 1 - (1 - im) * (1 - np.clip(hl, 0, 1) * g["bloom"])
        if g["gamma"] != 1:
            im = im ** g["gamma"]
        if g["contrast"]:
            im = im + g["contrast"] * (im * im * (3 - 2 * im) - im)
        l = cv2.transform(im, LUMA)[..., None]
        im = (l + (im - l) * g["saturation"]) * self.vignette
        for k, w in (("shadows", lambda: ((1 - l) * self.vignette) ** 4), ("mids", lambda: 4 * l * (1 - l) * self.vignette), ("lights", lambda: l * l * (1 - l) * self.vignette)):
            if any(g[k]):
                im = im + w() * np.array(g[k], np.float32)
        q, o, p = self.grain[fr % 6], (fr * 37) % 60, (fr * 53) % 60
        return im + q[p:p + H, o:o + W, None] * (g["grain"] * (1 - .5 * l))

    def frame(self, fr, words=None):
        """the finished frame: uint8, r g b"""
        i = self.f.index(fr)
        s, a, b = self.f.cuts[i]
        n = i if fr < a + self.f.overlap(i) else i + 1 if fr >= b - self.f.overlap(i + 1) else None
        if n is None:
            im = self.shot(s, fr)
        else:                                                        # both pictures are there: p runs from 0 to 1
            x, old, new = self.f.overlap(n), self.f.cuts[n - 1][0], self.f.cuts[n][0]
            p = (fr - (self.f.cuts[n][1] - x) + .5) / (2 * x)
            v = View(self, new, fr)
            v.n, v.old = n, old
            own = self.f.hook("transition") or fade
            im = own(self.shot(old, fr), self.shot(new, fr), p, v)
        im = self.finish(im, fr)
        if words:
            ov = words.draw(fr, lambda tag: self.place(tag[0], tag[1], fr))
            im = im * (1 - ov[..., 3:]) + ov[..., :3]
        return (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)


# colour of the whole film; shadows, mids and lights are added colours like (.01, .0, -.01)
GRADE = dict(gamma=1., contrast=.34, saturation=1.06, shadows=(0, 0, 0), mids=(0, 0, 0), lights=(0, 0, 0), vignette=.24, low=.18, bloom=.40, grain=.009)
MOVING = dict(contrast=0, saturation=1.34, shadows=(.004, .004, .012), vignette=.34, low=0, bloom=1., grain=.010)      # education: rendered light, tinted less


# ------------------------------------------------------------------ cuts and effects to choose from; the film's own ones live in its film.py
def zoomed(im, k):
    return cv2.warpAffine(im, np.float32([[k, 0, 540 * (1 - k)], [0, k, 960 * (1 - k)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def fade(old, new, p, v=None):
    """a short push through a brighter moment; only used if the film has CUT_FRAMES but no transition() of its own"""
    e = p * p * (3 - 2 * p)
    return (zoomed(old, 1 + .22 * p * p) * (1 - e) + zoomed(new, 1 + .12 * (1 - p) ** 2) * e) * (1 + .22 * math.sin(math.pi * p))


def big(m):
    """small mask -> (1920, 1080, 1)"""
    return cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]


@functools.lru_cache(None)
def clouds(w=540, h=960, seed=4, cells=7):
    """soft noise 0..1 that fits together at the left and right edge: fog, paper, rust"""
    q, o, a = np.random.default_rng(seed), np.zeros((h, w), np.float32), 1.
    for k in range(4):
        n = cells * 2 ** k
        t = q.standard_normal((n * h // w + 1, n)).astype(np.float32)
        t = np.vstack([t, t[:2]])
        o += a * cv2.resize(np.hstack([t, t[:, :1]]), (w, h), interpolation=cv2.INTER_CUBIC)
        a *= .5
    return (o - o.min()) / (o.max() - o.min())


@functools.lru_cache(None)
def _flakes(seed, n):
    q = np.random.default_rng(seed)
    return [(q.uniform(0, W), q.uniform(0, H), k, q.uniform(.8, 1.25), q.uniform(0, 6.3)) for k, m in ((0, 80), (1, 30), (2, 7)) for _ in range(int(m * n))]


def snow(im, t, amount=1., col=(.86, .90, .94), seed=5):
    """three layers of flakes; keep it off near things with a mask from v.near()"""
    for k, (r, speed, drift, blur, op) in enumerate(((2.6, 110, -16, 1.4, .70), (4.6, 190, -30, 2.4, .50), (12, 330, -50, 7, .22))):
        m = np.zeros((H // 2, W // 2), np.float32)
        for x0, y0, q, s, p in _flakes(seed, amount):
            if q == k:
                x, y = (x0 + drift * t + 22 * math.sin(t * .9 + p)) % (W + 60) - 30, (y0 + speed * s * t) % (H + 80) - 40
                cv2.ellipse(m, (int(x * 8), int(y * 8)), (int(r * s * 8), int(r * s * (1.10 + speed / 900) * 8)), 0, 0, 360, 1., -1, cv2.LINE_AA, 4)
        m = cv2.resize(cv2.GaussianBlur(m, (0, 0), blur), (W, H))[..., None] * op
        im = im * (1 - m) + m * np.array(col, np.float32)
    return im


def motes(im, t, amount=.13, col=(1., .95, .90), n=22, seed=3):
    """dust that hangs in the light"""
    q, m = np.random.default_rng(seed), np.zeros((H // 2, W // 2), np.float32)
    for _ in range(n):
        x, y, r, p, v = q.uniform(0, W), q.uniform(500, 1500), q.uniform(1.3, 2.8), q.uniform(0, 6.3), q.uniform(.5, 1.2)
        at = int(((x + 12 * v * t + 18 * math.sin(t * .5 + p)) % W) * 8), int(((y - 9 * v * t + 14 * math.sin(t * .4 + p * 2)) % H) * 8)
        cv2.circle(m, at, int(r * 8), (.35 + .65 * math.sin(t * 1.3 * v + p) ** 2), -1, cv2.LINE_AA, 4)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.3), (W, H))[..., None] * amount
    return im + m * np.array(col, np.float32) * (.25 + im.max(2)[..., None])


def fog(im, t, x, y, size=(470, 270), amount=.34, col=(.78, .84, .90), drift=(-9, 17)):
    """cold air, steam or smoke around a place on the screen (pixels)"""
    n = cv2.warpAffine(clouds(), np.float32([[.62, 0, -40 + t * drift[0]], [0, .62, -60 + t * drift[1]]]), (135, 240), borderMode=cv2.BORDER_REFLECT)
    m = big(np.clip((n - .42) * 2.4, 0, 1) * np.exp(-((SY - y) / size[1]) ** 2) * np.exp(-((SX - x) / size[0]) ** 2)) * amount
    return im * (1 - m) + m * np.array(col, np.float32)


def sweep(im, x, col=(.20, .40, .62), width=150, y=980, height=620, lean=.28):
    """a band of light; move x (pixels) with the time"""
    m = np.exp(-((SX - x + (SY - 1000) * lean) / width) ** 2) * np.exp(-((SY - y) / height) ** 2)
    return im * (1 + big(m) * np.array(col, np.float32))


def breathe(im, t, amount=.03):
    """light that is never quite still"""
    return im * big(1 + amount * np.sin(SX * .0021 + SY * .0011 - t * .8))


# ------------------------------------------------------------------ composing in parallel, joining, encoding
_now = {}


def film_now(final=False):
    if not _now:
        cv2.setNumThreads(1)
        f = Film()
        _now["f"], _now["p"], _now["w"] = f, Picture(f, final), Words(f)
    return _now["f"], _now["p"], _now["w"]


def workers():
    return max(1, int(os.environ.get("WORKERS", os.cpu_count() or 4)))


def pool(fn, jobs, n=None):
    """results in the order in which they are ready"""
    with cf.ProcessPoolExecutor(min(n or workers(), max(1, len(jobs))), mp_context=multiprocessing.get_context("spawn")) as ex:
        for q in cf.as_completed([ex.submit(fn, j) for j in jobs]):
            yield q.result()


def part_name(a):
    return path("frames/parts", f"{a:05d}.mp4")


def compose(job):
    """frames a..b -> one almost lossless part"""
    a, b = job
    f, pic, words = film_now(True)
    t0, tmp = time.time(), part_name(a).replace(".mp4", f"_{os.getpid()}.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "ultrafast", "-qp", "8", "-pix_fmt", "yuv420p", "-threads", "1", tmp], stdin=subprocess.PIPE)
    for fr in range(a, b):
        p.stdin.write(pic.frame(fr, words).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError(f"ffmpeg could not write frames {a} to {b}")
    os.replace(tmp, part_name(a))
    return a, b, time.time() - t0


def parts(f, size=45):
    return [(a, min(a + size, f.frames)) for a in range(0, f.frames, size)]


def needs(f, a, b):
    """files a part is made from"""
    S = {f.cuts[i][0] for i in range(f.index(a), f.index(b - 1) + 1)}
    for i in range(1, len(f.cuts)):
        if f.overlap(i) and a < f.cuts[i][1] + f.overlap(i) and b > f.cuts[i][1] - f.overlap(i):
            S |= {f.cuts[i - 1][0], f.cuts[i][0]}
    F = [os.path.join(ROOT, "code/film.py"), os.path.join(ROOT, "code/timeline.json")] + [os.path.join(ENGINE, n + ".py") for n in ("picture", "draw", "keys", "episode")]
    used, now = {f.base(s) for s in f.names}, {f.base(s) for s in S}
    more = [p for p in glob.glob(os.path.join(ROOT, "frames/s/*.png")) if not p.endswith("_depth.png") and os.path.basename(p)[:-4] not in used]      # only loaded with v.load
    return [p for p in F if os.path.exists(p)] + [found(s, True)[2] for s in now if found(s, True)] + more


def film(span=None):
    """compose what is missing or older than what it is made from, or only the seconds (from, to); then join and encode"""
    f, _, _ = film_now(True)
    drawn = f.hook("DRAWN") or {}
    missing = [s for s in dict.fromkeys(f.base(s) for s in f.names) if s not in drawn and not found(s, True)]
    if missing:
        raise SystemExit(f"not rendered yet: {' '.join(missing)} (command render)")
    P = parts(f)
    if span:
        todo = [(a, b) for a, b in P if not os.path.exists(part_name(a)) or (a < span[1] * FPS and b > span[0] * FPS)]
    else:
        todo = [(a, b) for a, b in P if not os.path.exists(part_name(a)) or os.path.getmtime(part_name(a)) < max(os.path.getmtime(p) for p in needs(f, a, b))]
    for old in set(glob.glob(path("frames/parts", "*.mp4"))) - {part_name(a) for a, _ in P}:
        os.remove(old)
    t0 = time.time()
    for a, b, sec in pool(compose, todo) if todo else ():
        print(f"{time.strftime('%H:%M:%S')} frames {a} to {b}: {sec / (b - a):.2f} s each", flush=True)
    print(f"{len(todo)} of {len(P)} parts composed in {time.time() - t0:.0f} s", flush=True)
    encode(f, P)


def rate(lane, seconds):
    """PRODUCTION.md: crf, maxrate (kbit/s), hard ceiling (MB)"""
    if lane == "education":
        return 18, int(min(7000, 700000 / seconds - 200)) if seconds > 95 else 7000, 90
    return 21, int(min(5000, 272000 / seconds - 200)), 35


def encode(f, P):
    crf, top, ceiling = rate(f.lane, f.end)
    if top < 3900:
        raise SystemExit(f"{f.end:.0f} s is too long for {ceiling} MB in good quality: shorten the film (PRODUCTION.md)")
    mix, out = path("frames/audio/mix.wav"), path("out", SLUG + ".mp4")
    if not os.path.exists(mix):
        raise SystemExit("frames/audio/mix.wav is missing: run the command sound first")
    with open(path("frames/parts", "list.txt"), "w") as q:
        q.writelines(f"file '{os.path.basename(part_name(a))}'\n" for a, _ in P)
    # a dark or soft film needs little at crf 21 and then looks soft: below 4 Mbit/s it is encoded again in better quality
    for c in (crf, 17) if crf > 18 else (crf,):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", path("frames/parts", "list.txt"), "-i", mix, "-map", "0:v", "-map", "1:a", "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", str(c), "-maxrate", f"{top}k", "-bufsize", f"{2 * top}k", "-pix_fmt", "yuv420p", "-g", "60", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out + ".tmp.mp4"], check=True)
        size = os.path.getsize(out + ".tmp.mp4") / 1e6
        kbps = size * 8000 / f.end - 192
        print(f"crf {c}: {size:.1f} MB, {kbps / 1000:.2f} Mbit/s", flush=True)
        if kbps > 4000:
            break
    if size > ceiling:
        raise SystemExit(f"{size:.1f} MB is over the ceiling of {ceiling} MB")
    os.replace(out + ".tmp.mp4", out)
    print(f"{out}  {f.end:.2f} s", flush=True)


# ------------------------------------------------------------------ looking at frames before the film is made
def _look(job):
    fr, name = job
    f, pic, words = film_now()
    im = pic.frame(fr, words)[..., ::-1]
    cv2.imwrite(path("frames/look", f"{fr:05d}.jpg"), im, [1, 94])
    return fr, name, cv2.resize(im, (300, 533), interpolation=cv2.INTER_AREA)


def sheet(cells, out, cols=5):
    """[(title, small picture)] -> contact sheet with the title above every picture"""
    T = []
    for name, im in cells:
        bar = np.full((26, im.shape[1], 3), 30, np.uint8)
        cv2.putText(bar, name, (5, 18), cv2.FONT_HERSHEY_SIMPLEX, .46, (255, 255, 255), 1, cv2.LINE_AA)
        T.append(np.vstack([bar, im]))
    T += [np.zeros_like(T[0])] * (-len(T) % cols)
    cv2.imwrite(out, np.vstack([np.hstack(T[k:k + cols]) for k in range(0, len(T), cols)]), [1, 90])


def look(args):
    """frames exactly as they will be in the film. args: seconds or names of shots; nothing = every shot once; cuts = the middle of every cut"""
    f, _, _ = film_now()
    jobs = []
    for x in args or f.names:
        if x == "cuts":
            jobs += [(a, f"cut to {s}") for s, a, _ in f.cuts[1:]]
        elif x in f.names:
            s, a, b = f.cuts[f.names.index(x)]
            jobs.append((a + int((b - a) * .6), s))
        else:
            fr = min(f.frames - 1, int(round(float(x) * FPS)))
            jobs.append((fr, f.cuts[f.index(fr)][0]))
    got = {(fr, name): im for fr, name, im in pool(_look, jobs)}
    cells = [(f"{name} {fr / FPS:.2f} s", got[fr, name]) for fr, name in dict.fromkeys(jobs)]
    for old in glob.glob(path("frames", "look_*.jpg")):
        os.remove(old)
    for k in range(0, len(cells), 10):
        sheet(cells[k:k + 10], path("frames", f"look_{k // 10 + 1}.jpg"))
        print(path("frames", f"look_{k // 10 + 1}.jpg"))
    print("full size:", path("frames/look", ""))
