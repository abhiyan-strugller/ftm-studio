"""Where the files of an episode are, when things happen in it, and what its code/film.py brings along."""
import importlib
import json
import os
import re
import sys

ENGINE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(ENGINE)                       # video-engine/
ROOT = os.path.abspath(os.environ.get("EPISODE", os.getcwd()))      # every command runs inside the episode folder
NAME = os.path.basename(ROOT)
SLUG = re.sub(r"^\d{4}-\d\d-\d\d-", "", NAME)
W, H, FPS = 1080, 1920, 30
SAFE = (40, 154, 1040, 1574)                         # words stay inside: left, top, right, bottom


def path(*parts):
    """a file of this episode; its folder is made if it is missing"""
    p = os.path.join(ROOT, *parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def load(name):
    """import code/<name>.py of this episode"""
    code = os.path.join(ROOT, "code")
    if code not in sys.path:
        sys.path.insert(0, code)
    if not os.path.exists(os.path.join(code, name + ".py")):
        raise SystemExit(f"{NAME}/code/{name}.py is missing")
    return importlib.import_module(name)


def found(name, final=False):
    """the newest picture of a shot -> its folder, what is known about it (points; for moving shots also times and camera), the file that says so.
    frames/s stills, frames/keys moving shots, frames/t drafts; final = no drafts.
    A still from elsewhere is just put there: frames/s/A.png and A_depth.png (white = near)"""
    hit = []
    for d in ("s", "keys") if final else ("s", "keys", "t"):
        hit += [p for e in (".json", ".png") for p in (os.path.join(ROOT, "frames", d, name + e),) if os.path.exists(p)][:1]
    if not hit:
        return None
    p = max(hit, key=os.path.getmtime)
    if _FOUND.get(p, (0,))[0] != os.path.getmtime(p):
        _FOUND[p] = os.path.getmtime(p), json.load(open(p)) if p.endswith(".json") else dict(points={})
    return os.path.dirname(p), _FOUND[p][1], p


_FOUND = {}


def plain(w):
    return w.lower().replace("\u2019", "'").strip(".,?!:;\"()")


class Timeline:
    """code/timeline.json, written by the command "voice": when every line and every word is spoken (seconds)"""

    def __init__(self):
        p = os.path.join(ROOT, "code", "timeline.json")
        if not os.path.exists(p):
            raise SystemExit("code/timeline.json is missing: run the command voice first")
        d = json.load(open(p, encoding="utf-8"))
        self.frames, self.lines, self.words = d["frames"], d["lines"], d["words"]
        self.end = self.frames / FPS

    def line(self, k):
        if k not in self.lines:
            raise SystemExit(f"there is no line {k!r}, only {' '.join(self.lines)}")
        return self.lines[k]

    def start(self, line):
        """the line begins"""
        return self.line(line)[0]

    def stop(self, line):
        """the line ends"""
        return self.line(line)[1]

    def word(self, line, w, k=0):
        """the word w begins (as it is written in the captions); k = 1 for the second time it is said in this line"""
        self.line(line)
        hit = [x["s"] for x in self.words if x["line"] == line and plain(x["w"]) == plain(w)]
        if len(hit) <= k:
            raise SystemExit(f"{w!r} is not in line {line}: " + " ".join(x["w"] for x in self.words if x["line"] == line))
        return hit[k]

    def mid(self, a, b):
        """the middle of the pause between two lines: the natural place for a cut"""
        return (self.stop(a) + self.start(b)) / 2


class Film:
    """What code/film.py may define. Only LANE and CUTS are needed, the rest has a plain default. Times are seconds of the film, colours (r, g, b) from 0 to 1.

    LANE         "news" (stills, label "AI illustration") or "education" (moving 3D shots, label "Simplified 3D model"); LABEL = other words
    CUTS         [("A", 0), ("B", T.mid("l1", "l2")), ...]: every shot and when it begins
    STILL        {"A2": "A"}: shot A2 uses the picture of A again
    CAM          {"A": cam(...)}: the camera move; CAM["last"] = back(CAM["A"]) makes the film a loop. GLIDE = [("A", "A2")]: no cut, the camera glides on
    CUT_FRAMES   frames before and after a cut in which transition() gets both pictures: 9, or {"B": 9}; 0 = hard cut
    GRADE        dict(gamma contrast saturation vignette low bloom grain, and shadows mids lights = colours to add, like (.01, 0, -.01)), defaults below
    STYLE        dict(text ink mark box paper spoken radius bold small typed caption source tag label shade), the defaults are in PLAIN below
    SOURCES      [(second, "one or two lines\\nfor the strip at the bottom"), ...]
    TAGS         [(shot, point, from, to, text, dx, dy, colour)]: a label with a line to a point: its name in scenes.py, or (x, y) from 0 to 1 on the still
    PANELS       [P(from, to, R("text", size, at=second, col=..., kind="fade"), R(...)), ...]: the box at the top
    DRAWN        {"G": fn(v)}: a shot that is made in code only, returns the picture (1920, 1080, 3)
    only for moving 3D shots: EXPOSURE = {shot: 1.12}, HAZE = {shot: (colour, where it starts, how thick)}, FOCUS = {shot: (point, 4 to 20)},
                 TIME = {shot: fn(t) -> second of the render}: slower, backwards, or a moving shot that STILL shows again

    Functions it may define (c = cairo, t = second, im = picture 0..1, v = the moment: v.shot v.still v.t v.start v.end v.u v.at(point) v.near() v.load(still)):
    T = the timeline: T.start("l2") T.stop("l2") T.word("l2", "money") T.mid("l1", "l2"), END = the last second
    transition(old, new, p, v) -> picture, p runs from 0 to 1     effects(im, v) -> picture: light, weather, dust over a shot
    picture(v, a, d) -> still and depth, before the camera moves  draw(c, t, shot): anything else that is drawn on top
    panel(c, t, p): the whole panel; call p.draw_rows(y, a=p.a)   row_<kind>(c, r, x, y, h, t, a): one row of your own kind
    tag_box(c, cx, cy, w, h, lines, size, colour, k): the box of a tag"""

    def __init__(self):
        m = self.m = load("film")
        self.tl = Timeline()
        self.frames, self.end = self.tl.frames, self.tl.end
        get = lambda k, d: getattr(m, k, d)
        self.lane = get("LANE", "news")
        if self.lane not in ("news", "education"):
            raise SystemExit("LANE is 'news' or 'education'")
        self.label = get("LABEL", "AI illustration" if self.lane == "news" else "Simplified 3D model")
        cuts = [(s, int(round(t * FPS))) for s, t in get("CUTS", [])]
        if not cuts or cuts[0][1] != 0:
            raise SystemExit("film.py needs CUTS = [(shot, 0), (next shot, its first second), ...]")
        ends = [a for _, a in cuts[1:]] + [self.frames]
        self.cuts = [(s, a, b) for (s, a), b in zip(cuts, ends)]
        names = [s for s, _, _ in self.cuts]
        bad = [s for s, a, b in self.cuts if b - a < 6]
        if bad or len(set(names)) < len(names):
            raise SystemExit(f"CUTS: every shot needs its own name and at least 6 frames (the same picture again: STILL). Look at {bad or names}")
        self.names = names
        self.still = get("STILL", {})
        self.cam = get("CAM", {})
        self.glide = set(get("GLIDE", ()))
        self.soft = get("CUT_FRAMES", 0)
        self.grade = get("GRADE", {})
        self.style = get("STYLE", {})
        self.sources = list(get("SOURCES", []))
        self.tags = list(get("TAGS", []))
        self.panels = list(get("PANELS", []))
        self.hook = lambda k: getattr(m, k, None)      # transition, effects, picture, panel, draw, tag_box ...

    def base(self, shot):
        """the still or render a shot is made from"""
        return self.still.get(shot, shot)

    def index(self, fr):
        """number of the shot that plays in this frame"""
        return max(i for i, c in enumerate(self.cuts) if c[1] <= fr)

    def overlap(self, i):
        """frames before and after the start of shot i in which both pictures are seen; 0 = a hard cut"""
        if i <= 0 or i >= len(self.cuts) or (self.names[i - 1], self.names[i]) in self.glide:
            return 0
        x = self.soft.get(self.names[i], 0) if isinstance(self.soft, dict) else self.soft
        return min(x, (self.cuts[i][2] - self.cuts[i][1]) // 2, (self.cuts[i - 1][2] - self.cuts[i - 1][1]) // 2)
