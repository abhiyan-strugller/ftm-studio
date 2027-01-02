"""Letters and boxes, drawn with cairo. Colours are (r, g, b) from 0 to 1; a box may have a fourth number: how solid it is."""
import ctypes
import ctypes.util
import functools
import glob
import math
import os
from types import SimpleNamespace

import cairocffi as C
import cv2
import numpy as np

from .episode import H, HOME, ROOT, W

# ------------------------------------------------------------------ lettering
FONTS = dict(xb="Inter-ExtraBold", sb="Inter-SemiBold", rg="Inter-Regular", mono="JetBrainsMono-SemiBold", serif="InstrumentSerif-Regular")
FONT_DIRS = [os.path.join(ROOT, "code"), os.path.join(os.path.dirname(HOME), "public/fonts"), "/mnt/skills/examples/canvas-design/canvas-fonts"]      # the last one: about 50 free (OFL) fonts
_ft = ctypes.CDLL(ctypes.util.find_library("freetype") or "libfreetype.so.6")
_ca = ctypes.CDLL(ctypes.util.find_library("cairo") or "libcairo.so.2")
_ca.cairo_ft_font_face_create_for_ft_face.restype = ctypes.c_void_p
_ca.cairo_ft_font_face_create_for_ft_face.argtypes = [ctypes.c_void_p, ctypes.c_int]
_lib = ctypes.c_void_p()
_ft.FT_Init_FreeType(ctypes.byref(_lib))


@functools.lru_cache(None)
def font(name):
    """xb sb rg mono serif, or the file name of any font in FONT_DIRS, for example Outfit-Bold"""
    want = FONTS.get(name, name)
    hit = [p for d in FONT_DIRS for p in (os.path.join(d, want + e) for e in ("", ".ttf", ".otf")) if os.path.isfile(p)]
    if not hit:
        have = sorted({os.path.basename(p)[:-4] for d in FONT_DIRS for p in glob.glob(d + "/*.ttf")})
        raise SystemExit(f"font {name!r} not found. There are: {' '.join(have)}")
    f = ctypes.c_void_p()
    if _ft.FT_New_Face(_lib, hit[0].encode(), 0, ctypes.byref(f)):
        raise SystemExit(f"font file {hit[0]} cannot be read")
    return C.FontFace._from_pointer(C.ffi.cast("cairo_font_face_t *", _ca.cairo_ft_font_face_create_for_ft_face(f, 0)), incref=False)


# ------------------------------------------------------------------ small tools, also for the episode
def clamp(x, a=0., b=1.):
    return min(b, max(a, x))


def ease(x):
    """0..1, quick at first, soft at the end"""
    return 1 - (1 - clamp(x)) ** 3


def smooth(x):
    """0..1, soft at both ends"""
    x = clamp(x)
    return x * x * (3 - 2 * x)


def smoother(x):
    x = clamp(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def rise(t, a, b):
    """0 before a, 1 after b, soft in between"""
    return smooth((t - a) / (b - a))


def track(t, *keys):
    """a soft path: track(t, (second, value), (second, value), ...); a value is a number or a tuple"""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            return lerp(x, y, rise(t, a, b))
    return keys[-1][1]


def lerp(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * u


def rgba(c, col, a=1.):
    c.set_source_rgba(*col[:3], (col[3] if len(col) > 3 else 1.) * a)


def rr(c, x, y, w, h, r):
    """path: rectangle with round corners (the radius never gets larger than the box, otherwise an opening box flashes a bow tie)"""
    h = max(h, 1)
    r = max(.1, min(r, w / 2, h / 2))
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def pill(c, x, y, w, h, r, col, a=1.):
    """filled box with round corners"""
    rr(c, x, y, w, h, r)
    rgba(c, col, a)
    c.fill()


def tw(c, s, f, z):
    """width of a text"""
    c.set_font_face(font(f))
    c.set_font_size(z)
    return c.text_extents(s)[4]


def put(c, s, x, y, f, z, col, a=1.):
    """text, x = left edge, y = the line the letters stand on"""
    c.set_font_face(font(f))
    c.set_font_size(z)
    c.move_to(x, y)
    rgba(c, col, a)
    c.show_text(s)


def fit(c, s, f, z, width):
    """size at which the text is not wider than this"""
    return z * min(1., width / max(1e-6, tw(c, s, f, z)))


def center(c, s, x, y, f, z, col, a=1., width=940):
    """text around x, smaller if it would be wider than width"""
    z = fit(c, s, f, z, width)
    put(c, s, x - tw(c, s, f, z) / 2, y, f, z, col, a)


def surface(w=W, h=H):
    s = C.ImageSurface(C.FORMAT_ARGB32, int(w), int(h))
    return s, C.Context(s)


def pixels(s):
    """cairo surface -> float picture (h, w, 4), r g b already multiplied by alpha"""
    s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(s.get_height(), s.get_stride() // 4, 4)[:, :s.get_width()]
    return a[..., [2, 1, 0, 3]].astype(np.float32) / 255


def mask(a):
    """picture (h, w) from 0 to 1 -> cairo mask, for c.mask_surface(mask, x, y): worn ink, paper fibres (see clouds)"""
    h, w = a.shape
    step = C.ImageSurface.format_stride_for_width(C.FORMAT_A8, w)
    q = np.pad((np.clip(a, 0, 1) * 255).astype(np.uint8), ((0, 0), (0, step - w)))
    return C.ImageSurface.create_for_data(bytearray(q.tobytes()), C.FORMAT_A8, w, h, step)


# ------------------------------------------------------------------ how the words look; an episode replaces what it wants in STYLE
PLAIN = dict(
    text=(.99, .985, .97),           # letters on the picture and on dark boxes
    ink=(.10, .10, .11),             # letters on light boxes and on the marker
    mark=(.92, .92, .90),            # the word that is being spoken, the small arrow next to the page's name
    box=(.05, .05, .06, .84),        # dark boxes: captions, page name, label. None = no boxes, letters with a soft dark glow
    paper=(.96, .96, .95, .94),      # light boxes: source strip and tags. None = no boxes
    spoken="marker",                 # "marker" behind the spoken word, or "colour" for the word itself
    radius=10, bold="xb", small="sb", typed="mono",
    caption=60, source=27, tag=36, label=26, shade=(.02, .01, .02))


def R(text, size=64, at=None, col=None, kind="fade", font=None, **k):
    """one row of a panel. text may be a function of the time; at = second in which it comes (None: there from the start).
    kind: fade, type (letter by letter), or your own function row_<kind>(c, r, x, y, h, t, a) in film.py"""
    lead = k.pop("lead", dict(type=1.26).get(kind, 1.15))
    return SimpleNamespace(text=text, size=size, at=at, col=col, kind=kind, font=font, lead=lead, **k)


def P(t0, t1, *rows, **k):
    """one panel: from, to, rows. Everything else you give (name=..., colour=...) is handed to your panel(c, t, p).
    top = its upper edge; bottom = its lower edge if your own panel() draws it larger than its rows"""
    return SimpleNamespace(**{**dict(t0=t0, t1=t1, rows=list(rows), width=876, top=236), **k})


CPS = 34.                                            # typed letters per second


def row_time(r):
    """seconds a row needs until it can be read"""
    n = len(r.text) if isinstance(r.text, str) else 8
    return getattr(r, "time", n / CPS * min(1, 22 / n) + .035 if r.kind == "type" else .20)


class Words:
    """everything that is written on the picture"""

    def __init__(self, film):
        self.f, self.tl = film, film.tl
        st = self.st = {**PLAIN, **film.style}
        unknown = set(film.style) - set(PLAIN)
        if unknown:
            raise SystemExit(f"STYLE does not know {sorted(unknown)}; it knows {sorted(PLAIN)}")
        self.glow = st["box"] is None
        if self.glow and "label" not in film.style:
            st["label"] = 31
        if st["paper"] is None and "source" not in film.style:
            st["source"] = 33
        for _, s in film.sources:
            if s.count("\n") > 1:
                raise SystemExit(f"a source has two lines at most: {s!r}")
        for n, p in enumerate(film.panels):
            p.n, p.h = n, sum(r.size * r.lead for r in p.rows)
            p.bottom = getattr(p, "bottom", p.top + p.h + 40)
        self.chunks = self._chunks()

    # -------------------------------------------------------------- rows and panels
    def rows(self, c, p, t, y, x=W / 2, a=1.):
        for r in p.rows:
            h = r.size * r.lead
            own = self.f.hook("row_" + r.kind)
            (own or getattr(self, "_row_" + r.kind))(c, r, x, y, h, t, a)
            y += h

    def _row_fade(self, c, r, x, y, h, t, a):
        u = 1 if r.at is None else (t - r.at) / .26
        if u > 0:
            s = r.text(t) if callable(r.text) else r.text
            center(c, s, x, y + h / 2 + r.size * .365 + (1 - ease(u)) * 20, r.font or self.st["bold"], r.size, r.col or self.st["text"], a * ease(u), r.width)

    def _row_type(self, c, r, x, y, h, t, a):
        s, f = r.text(t) if callable(r.text) else r.text, r.font or self.st["typed"]
        z = fit(c, s, f, r.size, r.width)
        q, step = x - tw(c, s, f, z) / 2, min(1, 22 / max(1, len(s))) / CPS
        for i, ch in enumerate(s):
            k = 1 if r.at is None else (t - r.at - i * step) / .035
            if k <= 0:
                break
            put(c, ch, q, y + h / 2 + r.size * .365, f, z, r.col or self.st["text"], a * clamp(k))
            q += tw(c, ch, f, z)

    def _panel(self, c, t):
        for p in self.f.panels:
            if not p.t0 <= t < p.t1:
                continue
            p.a = 1 if p.t0 <= 0 else smooth((t - p.t0 - .04) / .22)
            p.out = smooth((t - p.t1 + .22) / .16) if p.t1 < self.tl.end else 0.
            p.a *= 1 - p.out
            for r in p.rows:
                r.width = p.width
            if p.a <= 0:
                continue
            p.draw_rows = lambda y, x=W / 2, a=1., p=p: self.rows(c, p, t, y, x, a)
            own = self.f.hook("panel")
            if own:
                own(c, t, p)
            else:
                if not self.glow:
                    pill(c, 60, p.top, W - 120, p.h + 40, self.st["radius"], self.st["box"], p.a)
                p.draw_rows(p.top + 20, a=p.a)

    # -------------------------------------------------------------- page name and label
    def _label(self, c):
        st, z = self.st, self.st["label"]
        if self.glow:
            put(c, "Follow the Money", 52, 186, st["bold"], z, st["text"], .96)
            put(c, self.f.label, 1028 - tw(c, self.f.label, st["small"], z), 186, st["small"], z, st["text"], .95)
            return
        y, h = 160, 46
        pill(c, 48, y, tw(c, "Follow the Money", st["bold"], z) + 66, h, min(st["radius"], 23), st["box"])
        c.set_line_width(4.5)
        c.set_line_join(1)
        c.set_line_cap(1)
        for k, (a, b) in enumerate(((66, 31), (74, 23), (80, 28), (92, 14))):
            (c.line_to if k else c.move_to)(a, y + b)
        rgba(c, st["mark"])
        c.stroke()
        put(c, "Follow the Money", 102, y + 32, st["bold"], z, st["text"])
        q = tw(c, self.f.label, st["small"], z)
        pill(c, 1032 - q - 40, y, q + 40, h, min(st["radius"], 23), st["box"])
        put(c, self.f.label, 1032 - q - 20, y + 32, st["small"], z, st["text"])

    def label_masks(self):
        """for the check: where the label's letters are and what lies right around them"""
        s, c = surface()
        self._label(c)
        a = pixels(s)
        a[:, :W // 2] = 0
        k = lambda n: np.ones((n, n), np.uint8)
        on = (np.abs(a[..., :3] - np.array(self.st["text"][:3], np.float32)).max(2) < .2) & (a[..., 3] > .9)
        core = cv2.erode(on.astype(np.uint8), np.ones((2, 2), np.uint8)) > 0
        near = cv2.dilate(on.astype(np.uint8), k(15)) > 0
        return core, near & ~(cv2.dilate(on.astype(np.uint8), k(5)) > 0)

    # -------------------------------------------------------------- source strip
    def _source(self, c, t):
        S, st = self.f.sources, self.st
        now = [i for i, s in enumerate(S) if t >= s[0]]
        if not now or not S[now[-1]][1]:
            return
        k = now[-1]
        a = ease((t - S[k][0]) / .25) if 0 < k < len(S) - 1 else 1.
        L, z = S[k][1].split("\n"), st["source"]
        step = z * 1.22
        if st["paper"] is None:
            for i, s in enumerate(L):
                center(c, s, W / 2, 1562 - step * (len(L) - 1 - i), st["small"], z, st["text"], a * .95, 968)
            return
        Q = [tw(c, s, st["small"], z) for s in L]
        m = min(1, 930 / max(Q))
        w, h = max(Q) * m + 40, step * len(L) + 14
        pill(c, W / 2 - w / 2, 1572 - h, w, h, min(st["radius"], 16), st["paper"], a)
        for i, s in enumerate(L):
            put(c, s, W / 2 - Q[i] * m / 2, 1572 - h + step * (i + .97), st["small"], z * m, st["ink"], a)

    # -------------------------------------------------------------- captions
    def _chunks(self):
        """words that are shown together: never across a line or the end of a sentence"""
        longest, out, cur = round(1920 / self.st["caption"]), [], []
        for w in self.tl.words:
            n = len(" ".join(x["w"] for x in cur + [w]))
            if cur and (cur[-1]["line"] != w["line"] or cur[-1]["w"][-1] in ".?!:" or n > longest or (cur[-1]["w"][-1] == "," and n > 14)):
                out.append(cur)
                cur = []
            cur.append(w)
        out.append(cur)
        for a, b in zip(out, out[1:]):               # no single word left alone
            if len(b) == 1 and a[-1]["line"] == b[0]["line"] and a[-1]["w"][-1] not in ".?!:," and len(a) > 2:
                b.insert(0, a.pop())
        return out

    def _caption(self, c, t, under):
        st, z = self.st, self.st["caption"]
        f, k0 = st["bold"], z / 60
        for i, ch in enumerate(self.chunks):
            a = ch[0]["s"] - .06
            b = min(self.chunks[i + 1][0]["s"] - .06 if i + 1 < len(self.chunks) else self.tl.end - .42, ch[-1]["e"] + .7)
            b = min([b] + [q / 30 for _, q, _ in self.f.cuts if q / 30 > ch[-1]["e"] - .05])        # gone at the cut, not a moment after it
            if not a <= t < b:
                continue
            width = lambda ws, z: sum(tw(c, x["w"], f, z) for x in ws) + z * .30 * (len(ws) - 1)
            L, q = [ch], width(ch, z)
            if 860 < q <= 940:                       # a little too long: stays on one line
                z *= 856 / q
            elif q > 860:
                n = min(range(1, len(ch)), key=lambda n: abs(width(ch[:n], z) - width(ch[n:], z)))
                L = [ch[:n], ch[n:]]
                z *= min(1, 900 / max(width(l, z) for l in L))
            lh, last = 78 * k0, i + 1 == len(self.chunks)
            y0 = 1440 - lh * (len(L) - 1)
            kk = ease((t - a) / .12) * (1 - smooth((t - b + .2) / .2) if last else 1)
            if self.glow:                            # a soft shade instead of a box
                g = C.LinearGradient(0, y0 - 110, 0, 1640)
                for p, v in ((0, 0), (.32, .5 * kk), (.75, .5), (1, 0)):
                    g.add_color_stop_rgba(p, *st["shade"], v)
                under.set_source(g)
                under.rectangle(0, y0 - 110, W, 1750 - y0)
                under.fill()
            else:
                w = max(width(l, z) for l in L) + 64
                pill(c, W / 2 - w / 2, y0 - 68 * k0, w, lh * len(L) + 20, st["radius"], st["box"], kk)
            for j, l in enumerate(L):
                x, y = W / 2 - width(l, z) / 2, y0 + lh * j
                for v in l:
                    q = tw(c, v["w"], f, z)
                    nxt = [u["s"] for u in ch if u["s"] > v["s"]]
                    on = v["s"] - .03 <= t < min([max(v["e"], v["s"] + .12)] + nxt[:1]) - .03
                    if on and st["spoken"] == "marker":
                        pill(c, x - 9, y - 54 * k0, q + 18, 68 * k0, min(st["radius"], 14), st["mark"], kk)
                    col = (st["ink"] if st["spoken"] == "marker" else st["mark"]) if on else st["text"]
                    put(c, v["w"], x, y, f, z, col, kk * (1 if t >= v["s"] - .03 else .76))
                    x += q + z * .30
            return

    # -------------------------------------------------------------- tags that follow a point in the picture
    def _tags(self, c, t, shot, at):
        st = self.st
        top = max([p.bottom + 24 for p in self.f.panels if p.t0 <= t < p.t1], default=250)      # never over a panel
        for tag in self.f.tags:
            s, _, a, b, text, dx, dy, col = tag
            if s != shot or not a <= t < b:
                continue
            k = min(ease((t - a) / .28), ease((b - t) / .16))
            ax, ay = at(tag)
            L = text.split("\n")
            z = st["tag"] * (1 if len(L) == 1 else .87)
            q, step = max(tw(c, s, st["bold"], z) for s in L), z * 1.22
            w, h = (q + z * 2.3, z * 1.83 + (len(L) - 1) * step) if st["paper"] else (q, z * 1.2 + (len(L) - 1) * step)
            cx, cy = clamp(ax + dx, 44 + w / 2, 1036 - w / 2), clamp(ay + dy, top + h / 2, 1225 - (len(L) - 1) * 14)
            if abs(cy - ay) < h * .8:                # the line leaves at the side
                ex, ey = cx - w / 2 if cx > ax else cx + w / 2, cy
            else:
                ex, ey = clamp(ax, cx - w / 2 + 34, max(cx - w / 2 + 34, cx + w / 2 - 34)), cy - h / 2 if cy > ay else cy + h / 2
            c.set_line_cap(1)
            for lw, cc in ((6.5, (0, 0, 0, .30)), (3.6, (1, 1, 1, .97) if st["paper"] else (*col[:3], 1))):
                c.new_path()
                c.set_line_width(lw)
                c.move_to(ax, ay)
                c.line_to(ax + (ex - ax) * k, ay + (ey - ay) * k)
                rgba(c, cc, k)
                c.stroke()
            c.arc(ax, ay, 9 * k, 0, 7)
            rgba(c, (1, 1, 1), k)
            c.fill_preserve()
            c.set_line_width(4)
            rgba(c, col, k)
            c.stroke()
            own = self.f.hook("tag_box")
            if own:
                own(c, cx, cy, w, h, L, z, col, k)
                continue
            if st["paper"]:
                r = min(st["radius"], 14)
                pill(c, cx - w / 2 + 3, cy - h / 2 + 5, w, h, r, (0, 0, 0, .27), k)
                pill(c, cx - w / 2, cy - h / 2, w, h, r, (*st["paper"][:3], .98), k)
                c.arc(cx - w / 2 + z * .86, cy - (len(L) - 1) * step / 2, z * .30, 0, 7)
                rgba(c, col, k)
                c.fill()
            for j, s in enumerate(L):
                put(c, s, cx - w / 2 + z * 1.60 if st["paper"] else cx - q / 2, cy + z * .36 + (j - (len(L) - 1) / 2) * step, st["bold"], z, st["ink"] if st["paper"] else col, k)

    # -------------------------------------------------------------- all of it
    def paint(self, fr, at=None):
        """the words of frame number fr as cairo surfaces: letters, and the shade under them (or None). at(tag) gives the place of a tag's point"""
        t, shot = fr / 30, self.f.cuts[self.f.index(fr)][0]
        s, c = surface()
        s2, under = surface() if self.glow else (None, None)
        self._tags(c, t, shot, at or (lambda tag: (W / 2, H / 2)))
        self._panel(c, t)
        extra = self.f.hook("draw")
        if extra:
            extra(c, t, shot)
        self._label(c)
        self._source(c, t)
        self._caption(c, t, under)
        s.flush()
        return s, s2

    def draw(self, fr, at=None):
        """-> float picture (h, w, 4) with alpha, to be laid over the frame"""
        s, s2 = self.paint(fr, at)
        X = pixels(s)
        if s2 is None:
            return X
        Y, al = pixels(s2), X[..., 3]                # the letters' own blurred shape lies under them as a soft dark glow
        q = cv2.resize(al, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        g = lambda sg, k: np.minimum(1, cv2.resize(cv2.GaussianBlur(q, (0, 0), sg / 4), (W, H), interpolation=cv2.INTER_LINEAR) * k)
        sh = 1 - (1 - .62 * np.minimum(1, cv2.GaussianBlur(al, (0, 0), 3.2) * 1.5)) * (1 - .55 * g(11, 1.5)) * (1 - .42 * g(30, 1.6))
        Y[..., :3] = Y[..., :3] * (1 - sh)[..., None] + sh[..., None] * np.array(self.st["shade"], np.float32)
        Y[..., 3] = 1 - (1 - Y[..., 3]) * (1 - sh)
        return X + Y * (1 - X[..., 3:])
