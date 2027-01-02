"""$PY ../../engine <command>, inside an episode folder. Commands and files: README.md"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path = [os.path.dirname(HERE)] + [p for p in sys.path if os.path.abspath(p or ".") != HERE]      # its own modules are engine.draw, never draw
os.environ["PYTHONPATH"] = os.pathsep.join([os.path.dirname(HERE)] + [p for p in [os.environ.get("PYTHONPATH")] if p])
sys.stdout.reconfigure(line_buffering=True)


def voice(a):
    from engine import speech
    return speech.make(a)


def render(a):
    from engine import render as r
    return r.run(a)


def _render(a):
    import json
    from engine import render as r
    return r.one(json.loads(a[0]))


def look(a):
    from engine import picture
    return picture.look(a)


def sound(a):
    from engine import sound as s
    return s.mix()


def film(a):
    from engine import picture
    return picture.film([float(x) for x in a[0].split("-")] if a else None)


def check(a):
    from engine import check as c
    return c.run(a)


def looks(a):
    """how every film so far looked, in its own words: the first lines of its film.py (films before the engine: overlay.py). The next one looks different"""
    import ast
    import glob
    import re
    for d in sorted(glob.glob(os.path.join(os.path.dirname(HERE), "episodes", "*", "code"))):
        f = next((p for p in (os.path.join(d, "overlay.py"), os.path.join(d, "film.py")) if os.path.exists(p)), None)
        doc = " ".join((f and ast.get_docstring(ast.parse(open(f, encoding="utf-8").read())) or "").split())
        print(f"{os.path.basename(os.path.dirname(d))}: {re.sub(r'^.*?[Ll]ook: ', '', doc)[:230]}")


def help(a):
    """help film | blender | motion | sound: everything an episode can use, with arguments and one line each (instead of reading the source)"""
    import ast
    import inspect
    tree = lambda m: ast.parse(open(os.path.join(HERE, m + ".py"), encoding="utf-8").read())
    if not a or a[0] not in ("film", "blender", "motion", "sound"):
        raise SystemExit(help.__doc__)
    if a[0] == "film":                               # film.py only passes on what lies in draw.py and picture.py
        docs = {n.name: ast.get_docstring(n) for n in tree("episode").body if isinstance(n, ast.ClassDef)}
        print(inspect.cleandoc(docs["Film"]) + "\n")
        show = [(n.module, {x.name for x in n.names}) for n in tree("film").body if isinstance(n, ast.ImportFrom)]
    else:
        print(ast.get_docstring(tree(a[0])) + "\n")
        show = [(a[0], None)]
    for mod, names in show:
        src = open(os.path.join(HERE, mod + ".py"), encoding="utf-8").read().splitlines()
        line = 0
        for n in tree(mod).body:
            name = getattr(n, "name", "")
            if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("PLAIN", "GRADE", "MOVING"):
                print("\n" + "\n".join(src[n.lineno - 1:n.end_lineno]))
            if not name or name[0] == "_" or (name not in names if names else name in ("reset", "setup", "write", "times", "depth", "mix", "limit", "level", "loudness", "speaking", "Track", "hdr_path")):
                continue
            head = [r[2:].strip("- ") for r in src[line:n.lineno] if r.startswith("# ---")]
            line = n.lineno
            if head:
                print(f"\n[{head[-1]}]")
            parts = [(name, n)] if isinstance(n, ast.FunctionDef) else [(name, next((f for f in n.body if getattr(f, "name", "") == "__init__"), None))] + [(f"   .{f.name}", f) for f in n.body if isinstance(f, ast.FunctionDef) and f.name[0] != "_"]
            for k, (what, f) in enumerate(parts):
                arg = ast.unparse(f.args).removeprefix("self").lstrip(", ") if f else ""
                doc = ast.get_docstring(f if k or isinstance(n, ast.FunctionDef) else n)
                print(f"{what}({arg})" + (f"   # {' '.join(doc.split())}" if doc else ""))


COMMANDS = {f.__name__: f for f in (voice, render, look, sound, film, check, looks, help, _render)}

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else ""
    if name not in COMMANDS:
        sys.exit(f"{__doc__}\ncommands: {' '.join(k for k in COMMANDS if k[0] != '_')}")
    if name not in ("help", "looks") and not os.path.isdir("code"):
        sys.exit("run this inside an episode folder (there is no code/ here)")
    sys.exit(COMMANDS[name](sys.argv[2:]) or 0)
