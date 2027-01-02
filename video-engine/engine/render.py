"""The command render: makes the pictures of code/scenes.py that are missing or whose code has changed since."""
import ast
import glob
import hashlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

from .episode import ENGINE, FPS, ROOT, Film, Timeline, found, load, path


def _tree(file):
    return ast.parse(open(file, encoding="utf-8").read())


def stamp(name, extra=()):
    """changes when the code of this shot changes, or anything in scenes.py that it uses. Comments do not count"""
    code = os.path.join(ROOT, "code")
    always, defs = [], {}
    for node in _tree(os.path.join(code, "scenes.py")).body:
        mod = getattr(node, "module", None)
        if mod and os.path.exists(os.path.join(code, mod + ".py")):      # from parts import *
            always.append(ast.dump(_tree(os.path.join(code, mod + ".py"))))
        names = [node.name] if hasattr(node, "name") else [n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)]
        for n in names:
            defs.setdefault(n, []).append(node)
    seen, todo = set(), [name]
    while todo:
        n = todo.pop()
        if n in defs and n not in seen:
            seen.add(n)
            todo += [x.id for d in defs[n] for x in ast.walk(d) if isinstance(x, ast.Name)]
    text = always + [ast.dump(d) for n in sorted(seen) for d in defs[n]] + [json.dumps(extra)]
    return hashlib.md5("".join(text).encode()).hexdigest()[:12]


def plan(film, scenes):
    """-> [(shot, its stamp, first and last frame with overlap, its seconds)] in the order of the film, then the other stills (v.load)"""
    out, used = [], [film.base(s) for s in film.names] if film else []
    for name in dict.fromkeys(used + [n for n, (_, o) in scenes.SHOTS.items() if not getattr(o, "moving", False)]):
        if name not in scenes.SHOTS:
            if name not in (film.hook("DRAWN") or {}) and not found(name, True):
                raise SystemExit(f"film.py uses the shot {name}, but there is no function {name} with @shot in scenes.py and no frames/s/{name}.png")
            continue
        if not getattr(scenes.SHOTS[name][1], "moving", False):
            out.append((name, stamp(name), None, None))
            continue
        i = film.names.index(name) if name in film.names else next(k for k, s in enumerate(film.names) if film.base(s) == name)
        _, a, b = film.cuts[i]
        x = a - film.overlap(i), b + film.overlap(i + 1)
        W = [[w["w"], w["s"]] for w in Timeline().words if x[0] / FPS - .5 < w["s"] < x[1] / FPS + .5]
        from .motion import times
        out.append((name, stamp(name, [times(name, *x), W]), x, (a / FPS, b / FPS)))
    return out


def _scenes():
    """scenes.py; a film made only of pictures from elsewhere has none"""
    return load("scenes") if os.path.exists(os.path.join(ROOT, "code/scenes.py")) else SimpleNamespace(SHOTS={})


def _child(args, log):
    """one shot in its own process: a crash costs one picture, and the memory is free afterwards"""
    with open(log, "a") as f:
        p = subprocess.run([sys.executable, ENGINE, "_render", json.dumps(args)], stdout=f, stderr=subprocess.STDOUT, cwd=ROOT)
    return p.returncode


def one(a):
    """runs inside the child"""
    load("scenes")
    if a["moving"]:
        from . import motion
        motion.write(a["name"], a["folder"], *a["frames"], a["span"], a["stamp"], a["at"], a["scale"], a["samples"], a["threads"], a["backwards"])
    else:
        from . import blender
        blender.write(a["name"], a["folder"], a["stamp"], a["scale"], a["samples"], a["seconds"], a["threads"])


def run(args):
    """render                     everything that is missing or has changed, in final quality
    render A B                  these again, in final quality
    render --draft [A S1:12.3]  quick small pictures to look at (a moving shot: its middle, or the seconds after the colon)"""
    draft = "--draft" in args
    want = {}
    for x in (x for x in args if not x.startswith("-")):
        n, _, t = x.partition(":")
        want.setdefault(n, []).extend([float(t)] if t else [])
    scenes = _scenes()
    film = Film() if os.path.exists(os.path.join(ROOT, "code/film.py")) and os.path.exists(os.path.join(ROOT, "code/timeline.json")) else None
    P = plan(film, scenes)
    for n in want:
        if n not in [p[0] for p in P]:
            raise SystemExit(f"no shot {n}: there are {' '.join(p[0] for p in P)} (a moving shot needs its place in CUTS first)")
    jobs, cores = [], os.cpu_count() or 4
    for name, st, frames, span in P:
        moving = frames is not None
        folder = "t" if draft else "keys" if moving else "s"
        if want and name not in want:
            continue
        file = os.path.join(ROOT, "frames", folder, name + ".json")
        same = os.path.exists(file) and json.load(open(file)).get("stamp") == st
        whole = not moving or draft or len(glob.glob(os.path.join(ROOT, "frames/keys", name + "_[0-9]*.exr"))) >= (len(json.load(open(file))["times"]) if same else 1e9)
        if same and whole and name not in want:
            continue
        if moving and (not same or name in want and not draft):      # old keys do not fit the new code
            for p in glob.glob(os.path.join(ROOT, "frames", folder, name + "_[0-9]*.exr")):
                os.remove(p)
        at = (want.get(name) or [sum(span) / 2]) if moving and draft else None
        jobs.append(dict(name=name, stamp=st, moving=moving, frames=frames, span=span, folder=folder, at=at, scale=(.45 if moving else .35) if draft else 1., samples=40 if draft and not moving else None, seconds=9 if draft else None, threads=max(1, cores // 2), backwards=False))
    if not jobs:
        print("nothing to render: every picture is up to date")
        return 0
    log = path("frames", "render.log")
    open(log, "w").close()
    t0 = time.time()
    print(f"rendering {' '.join(j['name'] for j in jobs)}", flush=True)
    keys = [j for j in jobs if j["moving"] and not draft]
    with ThreadPoolExecutor(2) as ex:                # two at a time: building a scene uses one core only
        if keys:                                     # one worker from the front, one from the back: they meet in the middle
            list(ex.map(lambda b: [_child({**j, "backwards": b}, log) for j in (keys[::-1] if b else keys)], (False, True)))
        list(ex.map(lambda j: _child(j, log), [j for j in jobs if j not in keys]))
    text = open(log, errors="replace").read()
    print("\n".join(l for l in text.splitlines() if ("built in" in l or "s each" in l or "DISK" in l)), flush=True)
    left = [j["name"] for j in jobs if (lambda q: not q or q[1].get("stamp") != j["stamp"])(found(j["name"], not draft))]
    for j in keys:
        n = len(glob.glob(os.path.join(ROOT, "frames/keys", j["name"] + "_[0-9]*.exr")))
        if j["name"] not in left and n < len(found(j["name"], True)[1]["times"]):
            left.append(j["name"])
    if left:
        lines = [l for l in text.splitlines() if not l.startswith(("Fra:", "Saved:", "Time:", "Info:")) and "CUEW" not in l]
        print("\n".join(lines[-25:]))
        print(f"NOT RENDERED: {' '.join(left)} (all messages: {log})")
        return 1
    print(f"{len(jobs)} shots in {time.time() - t0:.0f} s" + ("; now: look" if draft else ""), flush=True)
    return 0
