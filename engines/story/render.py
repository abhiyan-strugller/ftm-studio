#!/usr/bin/env python3
"""story engine: reel JSON + timeline.json -> silent 1080x1920 30fps mp4 (animated character scenes, themed by DOC.type: news | education | awareness).
usage: render.py <reel.json> <workdir> <out.mp4>"""
import base64, json, os, subprocess, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
doc_path, work, out = sys.argv[1], sys.argv[2], sys.argv[3]
doc = json.load(open(doc_path)); tl = json.load(open(os.path.join(work, "timeline.json")))
scene = open(os.path.join(HERE, "scene.js")).read()
html = ('<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#000}canvas{display:block}</style>'
        '<canvas id="c" width="1080" height="1920"></canvas><script>const DOC=%s;const TL=%s;</script><script>%s</script>'
        % (json.dumps(doc).replace("</", "<\\/"), json.dumps(tl), scene))
film = os.path.join(work, "story.html"); open(film, "w").write(html)
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-gpu", "--font-render-hinting=none"])
    pg = br.new_page(viewport={"width": 1080, "height": 1920}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto("file://" + film)
    pg.wait_for_function("window.draw && window.FRAMES"); pg.evaluate("document.fonts.ready")
    frames = pg.evaluate("window.FRAMES"); fps = pg.evaluate("window.FPS")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    for f in range(frames):
        d = pg.evaluate("(f)=>{draw(f);return document.getElementById('c').toDataURL('image/jpeg',0.94)}", f)
        ff.stdin.write(base64.b64decode(d.split(",", 1)[1]))
        if errs: break
    ff.stdin.close(); ff.wait(); br.close()
    if errs: print("PAGE ERRORS:", errs, file=sys.stderr); sys.exit(3)
print("story ->", out, frames, "frames")
