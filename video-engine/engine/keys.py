"""Moving 3D shots. Blender renders a key every few frames (colour, depth, motion); the film's frames in between are built here from the
two keys around them and their exact motion. Also: film colour, haze, focus."""
import bisect
import functools
import glob
import os
import sysconfig

import cv2
import numpy as np

from .episode import FPS, H, W, found

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
LUMA = np.array([.299, .587, .114], np.float32)
FAR = 1e4


def layers(file, want=("Combined", "Depth", "Vector")):
    """reads a multi-layer EXR from Blender -> {pass: picture}"""
    import OpenEXR
    ch = {k: v.pixels for part in OpenEXR.File(file, separate_channels=True).parts for k, v in part.channels.items()}
    out = {}
    for w in want:
        mine = {k.rsplit(".", 1)[1]: v for k, v in ch.items() if f".{w}." in k or k.startswith(w + ".")}
        if not mine:
            raise ValueError(f"{file} has no {w}")
        order = "RGB" if w == "Combined" else "XYZW" if w == "Vector" else list(mine)[:1]
        a = np.stack([mine[c] for c in order], -1).astype(np.float32)
        out[w] = a if a.shape[-1] > 1 else a[..., 0]
    return out


@functools.lru_cache(None)
def _agx(look):
    import PyOpenColorIO as oc
    cfg = oc.Config.CreateFromFile(glob.glob(os.path.join(sysconfig.get_paths()["purelib"], "bpy", "*", "datafiles", "colormanagement", "config.ocio"))[0])
    g = oc.LegacyViewingPipeline()
    g.setDisplayViewTransform(oc.DisplayViewTransform(src="Linear Rec.709", display="sRGB", view="AgX"))
    g.setLooksOverrideEnabled(True)
    g.setLooksOverride(look)
    return g.getProcessor(cfg).getDefaultCPUProcessor()


def tone(rgb, exposure=1., look="AgX - Punchy"):
    """light -> film colour, the same way Blender does it"""
    import PyOpenColorIO as oc
    a = np.ascontiguousarray(np.maximum(rgb * exposure, 0).astype(np.float32))
    _agx(look).apply(oc.PackedImageDesc(a, a.shape[1], a.shape[0], 3))
    return np.clip(a, 0, 1)


def _blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), s)


def _map(a, fx, fy, how=cv2.INTER_LINEAR):
    return cv2.remap(a, XX + fx, YY + fy, how, borderMode=cv2.BORDER_REPLICATE)


def _clean(v, z):
    """clear covers leave speckles in the depth: take what is behind them. Empty background carries no motion: it gets that of its surroundings"""
    m = z > FAR * .9
    if m.any():
        w, o, done = (~m).astype(np.float32), v.copy(), ~m
        f = v * w[..., None]
        for s in (6, 24, 96, 300):
            k = 4 if s > 10 else 1
            q = lambda a: cv2.resize(_blur(cv2.resize(a, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA), s / k), (z.shape[1], z.shape[0]))
            ww = q(w)
            n = ~done & (ww > .02)
            o[n] = (q(f) / np.maximum(ww, 1e-6)[..., None])[n]
            done |= n
        v, z = o, np.where(m, 60., z).astype(np.float32)
    return v, cv2.morphologyEx(z, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))


def _front(v, z):
    """pixels at an edge take the motion of the nearest surface around them, so that no thin ghost lines stay behind"""
    P, Q = (cv2.copyMakeBorder(a, 1, 1, 1, 1, cv2.BORDER_REPLICATE) for a in (z, v))
    (h, w), bz, bv = z.shape, z.copy(), v.copy()
    for dy in range(3):
        for dx in range(3):
            q = P[dy:dy + h, dx:dx + w]
            m = q < bz * .995
            bz[m], bv[m] = q[m], Q[dy:dy + h, dx:dx + w][m]
    return bv, bz


def _movers(F):
    """typical motions of things that move on their own (4 at most), so that fast parts are found even where the picture behind them stands still"""
    g = F[::12, ::12].reshape(-1, 2)
    m = np.median(g, 0)
    g = g[np.hypot(*(g - m).T) > 14]
    if len(g) < 18:
        return []
    return list(cv2.kmeans(g.astype(np.float32), min(4, max(1, len(g) // 40)), None, (3, 12, .5), 2, cv2.KMEANS_PP_CENTERS)[2])


H2, W2 = H // 2, W // 2
Y2, X2 = YY[:H2, :W2], XX[:H2, :W2]


def _half(a, fx, fy):
    return cv2.remap(a, X2 + fx, Y2 + fy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def _settle(F, t, fx, fy, n=4):
    for _ in range(n):
        g = _half(F, fx, fy)
        fx, fy = -t * g[..., 0], -t * g[..., 1]
    g = _half(F, fx, fy)
    return fx, fy, np.hypot(fx + t * g[..., 0], fy + t * g[..., 1])


def _solve(F0, t, z0):
    """where was the pixel that is at x now in the key? y = x - t * F(y). Several starting guesses; of those that settle the nearest surface wins"""
    F, z, o = F0[::2, ::2] * .5, z0[::2, ::2], np.zeros((H2, W2), np.float32)
    fx, fy, r = _settle(F, t, o, o)
    C = _movers(F0)
    if C:
        zz = _half(z, fx, fy)
        for c in C:
            x, y, r2 = _settle(F, t, o - t * float(c[0]) * .5, o - t * float(c[1]) * .5, 3)
            inside = (X2 + x >= 0) & (X2 + x <= W2 - 1) & (Y2 + y >= 0) & (Y2 + y <= H2 - 1)
            z2 = _half(z, x, y)
            b = inside & (r2 < .6) & ((r >= .6) | (z2 < zz * .985))
            fx, fy, r, zz = np.where(b, x, fx), np.where(b, y, fy), np.where(b, r2, r), np.where(b, z2, zz)
    fx, fy = (cv2.resize(cv2.medianBlur(q.astype(np.float32), 5), (W, H), interpolation=cv2.INTER_NEAREST) * 2 for q in (fx, fy))
    for _ in range(2):
        g = _map(F0, fx, fy)
        px, py = fx, fy
        fx, fy = -t * g[..., 0], -t * g[..., 1]
    return fx, fy, np.hypot(fx - px, fy - py)


class Keys:
    def __init__(self, film, bloom=1., saturation=1.34, final=False):
        self.f, self.bloom, self.sat, self.final = film, bloom, saturation, final
        self.exposure, self.haze, self.focus = (film.hook(k) or {} for k in ("EXPOSURE", "HAZE", "FOCUS"))
        self._raw, self._key, self._range = {}, {}, {}

    # -------------------------------------------------------------- which key belongs to which moment
    def info(self, s):
        """times, points and camera of a rendered shot, and the folder it lies in"""
        hit = found(s, self.final)
        if not hit or "times" not in hit[1]:
            raise SystemExit(f"shot {s} is not rendered yet")
        return hit

    def when(self, shot, t):
        """-> rendered shot, moment in it. TIME = {shot: fn(t)} in film.py plays a render at another speed or backwards"""
        s, fn = self.f.base(shot), (self.f.hook("TIME") or {}).get(shot)
        if s != shot and not fn and not self.info(s)[1].get("loop"):
            raise SystemExit(f"{shot} shows the moving shot {s} again: say in film.py which moments, for example TIME = {{{shot!r}: lambda t: t - 12.5}}")
        return s, fn(t) if fn else t

    def spot(self, shot, t):
        """-> rendered shot, key before, key after, how far between them"""
        s, t = self.when(shot, t)
        J = self.info(s)[1]
        T, n = J["times"], len(J["times"])
        if J.get("loop"):
            u = ((t - T[0]) / J["loop"]) % 1 * n
            i = int(u)
            f = u - i
            return (s, (i + 1) % n, (i + 2) % n, 0.) if f > .996 else (s, i % n, (i + 1) % n, f)
        t = min(T[-1] - 1e-6, max(T[0], t))
        i = min(n - 2, bisect.bisect_right(T, t + 1e-6) - 1)
        f = (t - T[i]) / (T[i + 1] - T[i])
        return (s, i + 1, min(n - 1, i + 2), 0.) if f > .996 else (s, i, i + 1, max(0., f))

    def file(self, s, i):
        d, J, _ = self.info(s)
        return os.path.join(d, f"{s}_{int(round(J['times'][i] * FPS)):04d}.exr")

    # -------------------------------------------------------------- keys
    def light(self, r, s):
        """bright things bleed in real light, then film colour, then saturation and sharpness"""
        q = cv2.resize(r, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
        hi = np.clip(q - .85, 0, 6)
        r = r + cv2.resize(_blur(hi, 2.5) * .20 + _blur(hi, 9) * .17 + _blur(hi, 32) * .20, (r.shape[1], r.shape[0]), interpolation=cv2.INTER_LINEAR) * self.bloom
        a = cv2.resize(tone(r, self.exposure.get(s, 1.12)), (W, H), interpolation=cv2.INTER_LANCZOS4)
        a = a + .55 * (a - _blur(a, 1.25))
        l = (a @ LUMA)[..., None]
        return np.clip(l + (a - l) * self.sat, 0, 1).astype(np.float32)

    def raw(self, s, i):
        """film colour, depth, motion to the key before and to the key after (pixels, y down)"""
        if (s, i) not in self._raw:
            while len(self._raw) > 4:
                self._raw.pop(next(iter(self._raw)))
            L = layers(self.file(s, i))
            k = H / L["Depth"].shape[0]
            v, z = _front(*_clean(L["Vector"], np.minimum(L["Depth"], FAR)))
            v, z = (cv2.resize(a, (W, H), interpolation=cv2.INTER_NEAREST) for a in (v * k, z))
            self._raw[s, i] = self.light(L["Combined"], s), z, np.dstack([v[..., 0], -v[..., 1]]), np.dstack([-v[..., 2], v[..., 3]])
        return self._raw[s, i]

    def key(self, s, i):
        """a key averaged with its neighbours along the motion: calms what the noise filter leaves behind"""
        J = self.info(s)[1]
        n = len(J["times"])
        if (s, i) not in self._key:
            while len(self._key) > (16 if J.get("loop") and n <= 16 else 3):
                self._key.pop(next(iter(self._key)))
            a, z, P, N = self.raw(s, i)
            acc, w = a * .5, np.full((H, W, 1), .5, np.float32)
            for j, F in ((i - 1, P), (i + 1, N)):
                j = j % n if J.get("loop") else j
                if 0 <= j < n:
                    q = _map(self.raw(s, j)[0], F[..., 0], F[..., 1], cv2.INTER_CUBIC)
                    e = np.abs(cv2.blur(q, (5, 5)) - cv2.blur(a, (5, 5))).max(2)
                    k = .25 * np.clip(1.5 - e / .030, 0, 1)[..., None]
                    acc, w = acc + q * k, w + k
            self._key[s, i] = np.clip(acc / w, 0, 1).astype(np.float32), z, P, N
        return self._key[s, i]

    def frame(self, shot, t):
        """-> picture, distance of every pixel"""
        s, i, j, t = self.spot(shot, t)
        n = len(self.info(s)[1]["times"])
        if not self.final and not all(os.path.exists(self.file(s, k % n)) for k in {i - 1, i, j, j + 1} if self.info(s)[1].get("loop") or 0 <= k < n):
            have = [k for k in range(n) if os.path.exists(self.file(s, k))]      # a look before everything is rendered
            if not have:
                raise SystemExit(f"shot {s}: no picture rendered yet")
            return self.raw(s, min(have, key=lambda k: abs(k - i - t)))[:2]
        if t < .004:                                 # in-betweens are a hair softer: match them
            c, z, _, _ = self.key(s, i)
            return c * .87 + _blur(c, .8) * .13, z
        (a, za, _, Na), (b, zb, Pb, _) = self.key(s, i), self.key(s, j)
        ax, ay, ra = _solve(Na, t, za)
        bx, by, rb = _solve(Pb, 1 - t, zb)
        A, B = _map(a, ax, ay, cv2.INTER_CUBIC), _map(b, bx, by, cv2.INTER_CUBIC)
        zA, zB = _map(za, ax, ay), _map(zb, bx, by)
        out = lambda fx, fy: ((XX + fx < 0) | (XX + fx > W - 1) | (YY + fy < 0) | (YY + fy > H - 1)).astype(np.float32)
        ea, eb = (np.minimum(1, np.clip(r / 1.5 - .4, 0, 1) + out(x, y)) for r, x, y in ((ra, ax, ay), (rb, bx, by)))      # unreliable: the search did not settle or left the picture
        dis = np.clip((np.abs(cv2.blur(A, (3, 3)) - cv2.blur(B, (3, 3))).max(2) - .05) / .10, 0, 1)
        near = np.clip((zB - zA) / (.02 * np.minimum(zA, zB) + 1e-3), -1, 1)
        near = np.where(near > 0, near * (1 - ea), near * (1 - eb))
        wa, wb = (1 - t) * np.exp(-8 * ea + dis * 2.4 * near), t * np.exp(-8 * eb - dis * 2.4 * near)      # where both disagree the nearer, trusted surface wins
        k = cv2.blur((wa / (wa + wb + 1e-9)).astype(np.float32), (5, 5))[..., None]
        C = A * k + B * (1 - k)
        st = lambda f: np.abs(f - cv2.blur(f, (3, 3)))
        m = (np.maximum(st(ax) + st(ay), st(bx) + st(by)) > 1.2).astype(np.float32)      # outlines of moving things were cut with pixel scissors: smooth just those
        if m.any():
            m = np.minimum(1, _blur(m, 1.3) * 1.6)[..., None]
            C = C * (1 - m) + _blur(C, 1.15) * m
        return C, zA * k[..., 0] + zB * (1 - k[..., 0])

    # -------------------------------------------------------------- places
    def camera(self, shot, t):
        """-> position, axes (columns), focal length in pixels"""
        s, t = self.when(shot, t)
        J = self.info(s)[1]
        if J.get("loop"):
            t = J["times"][0] + (t - J["times"][0]) % J["loop"]
        x = min(len(J["cam"]) - 1.001, max(0, t * FPS - J["cam0"]))
        i = int(x)
        q = np.array(J["cam"][i]) * (1 - x + i) + np.array(J["cam"][i + 1]) * (x - i)
        return q[:3], q[3:].reshape(3, 3), J["lens"] / 36 * H

    def place(self, shot, p, t):
        """a saved point (name) or a place in space (x, y, z) -> x, y in pixels, distance"""
        if not isinstance(p, str):
            c, R, f = self.camera(shot, t)
            q = (np.asarray(p, float) - c) @ R
            d = max(-q[2], 1e-3)
            return 540 + f * q[0] / d, 960 - f * q[1] / d, d
        s, i, j, u = self.spot(shot, t)
        pts = self.info(s)[1]["points"]
        if p not in pts:
            raise SystemExit(f"shot {s}: no point {p!r} saved, only {sorted(pts)}")
        return tuple((a * (1 - u) + b * u) * k for a, b, k in zip(pts[p][i], pts[p][j], (W, H, 1)))

    def nearness(self, shot, z):
        """distance -> 0 far .. 1 near, the same for the whole shot"""
        s = self.f.base(shot)
        if s not in self._range:
            d = self.info(s)[1]
            have = next(k for k in range(len(d["times"])) if os.path.exists(self.file(s, k)))
            q = self.raw(s, have)[1]
            self._range[s] = 1 / max(1e-3, float(np.percentile(q, 1))), 1 / float(np.percentile(q, 97))
        n, f = self._range[s]
        return np.clip((1 / np.maximum(z, 1e-3) - f) / (n - f + 1e-9), 0, 1)

    # -------------------------------------------------------------- air and lens
    def hazed(self, shot, t, im, z):
        """HAZE = {shot: (colour, where it starts, how thick)}: distance melts into coloured air, the sky glows along the horizon"""
        if shot not in self.haze:
            return im
        col, z0, th = self.haze[shot]
        _, R, f = self.camera(shot, t)
        horizon = 960 - f * R[2, 2] / max(R[2, 1], 1e-3)
        h = np.where(z > 50, .62 * np.exp(-np.maximum(0, horizon - YY) / 300.), (1 - np.exp(-np.maximum(0, z - z0) / th)) * .92)
        h = _blur(h.astype(np.float32), 1.)[..., None]
        return im * (1 - h * .85) + np.array(col, np.float32) * h

    def focused(self, shot, t, im, z):
        """FOCUS = {shot: (point or distance, strength)} (strength 4 to 20), or a function of t: everything else gets soft; sharp things do not smear into the blur"""
        q = self.focus.get(shot)
        if q is None:
            return im
        at, K = q(t) if callable(q) else q
        zf = self.place(shot, at, t)[2] if isinstance(at, (str, tuple)) else at
        c, out = _blur(np.clip(K * np.abs(zf / np.maximum(z, .2) - 1) - .9, 0, 12).astype(np.float32), 2.2), im
        for sg, lo, hi, f in ((1.7, .2, 1.8, 1), (3.6, 1.8, 4.2, 2), (7., 4.2, 9., 4)):
            if c.max() < lo:
                break
            w = np.clip((c - lo * .6) / (hi - lo * .6), .002, 1)
            small = lambda x: _blur(cv2.resize(x, (W // f, H // f), interpolation=cv2.INTER_AREA) if f > 1 else x, sg / f)
            n, d = small(im * w[..., None]), small(w)
            if f > 1:
                n, d = (cv2.resize(x, (W, H), interpolation=cv2.INTER_LINEAR) for x in (n, d))
            k = np.clip((c - lo) / (hi - lo), 0, 1)[..., None]
            out = out * (1 - k) + (n / d[..., None]) * k
        return out
