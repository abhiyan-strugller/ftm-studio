#!/usr/bin/env python3
"""Publish one finished video to the public ftm-media repo and queue it for Post Planner."""
import argparse, csv, datetime as dt, hashlib, io, json, os, shutil, subprocess, sys, time, urllib.request
from zoneinfo import ZoneInfo

OWNER = "abhiyan-strugller"
REPO = f"https://github.com/{OWNER}/ftm-media.git"
PAGES = f"https://{OWNER}.github.io/ftm-media"
RAW = f"https://raw.githubusercontent.com/{OWNER}/ftm-media/main"
TZ = ZoneInfo("America/Edmonton")
MAX_MB = {"news": 35, "education": 65}
SECONDS = {"news": (20, 75), "education": (30, 210)}
KEEP_DAYS = 1       # yesterday and newer stay; the public site has a 1 GB limit

def git(*a, cwd):
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()

def check_video(path, lane):
    info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]))
    v = [s for s in info["streams"] if s["codec_type"] == "video"]
    if not v or not [s for s in info["streams"] if s["codec_type"] == "audio"]:
        sys.exit("video or audio stream missing")
    if (v[0]["width"], v[0]["height"]) != (1080, 1920):
        sys.exit(f"wrong size {v[0]['width']}x{v[0]['height']}")
    dur, mb = float(info["format"]["duration"]), os.path.getsize(path) / 1e6
    lo, hi = SECONDS[lane]
    if not lo <= dur <= hi:
        sys.exit(f"duration {dur:.1f}s outside {lo}-{hi}s")
    if mb > MAX_MB[lane]:
        sys.exit(f"{mb:.1f} MB is over {MAX_MB[lane]} MB, re-encode smaller")
    return dur, mb

def served(url, digest):
    for _ in range(12):
        try:
            if hashlib.sha256(urllib.request.urlopen(url, timeout=120).read()).hexdigest() == digest:
                return
        except Exception as e:
            print("waiting:", e)
        time.sleep(10)
    sys.exit(f"published bytes not confirmed: {url}")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--lane", required=True, choices=MAX_MB)
    for n in ("date", "time", "slug", "video", "caption-file"):
        p.add_argument("--" + n, required=True)
    p.add_argument("--work", default=".media-video")
    a = p.parse_args()
    now = dt.datetime.now(TZ)
    when = dt.datetime.strptime(f"{a.date} {a.time}", "%Y-%m-%d %H:%M").replace(tzinfo=TZ)
    if when < now + dt.timedelta(minutes=20):
        sys.exit(f"slot {when} is past or too close; Post Planner publishes past rows instantly")
    caption = open(a.caption_file, encoding="utf-8").read().strip()
    if not caption:
        sys.exit("empty caption")
    dur, mb = check_video(a.video, a.lane)

    if not os.path.isdir(os.path.join(a.work, ".git")):
        subprocess.run(["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse", REPO, a.work], check=True)
        git("sparse-checkout", "set", "videos", "sheets", cwd=a.work)
    else:
        git("pull", "--rebase", cwd=a.work)

    cutoff = (now - dt.timedelta(days=KEEP_DAYS)).date().isoformat()
    vroot = os.path.join(a.work, "videos")
    for d in sorted(os.listdir(vroot)) if os.path.isdir(vroot) else []:
        if len(d) == 10 and d < cutoff:          # only this engine's own, long-posted videos
            git("rm", "-r", "-q", f"videos/{d}", cwd=a.work)

    data = open(a.video, "rb").read()
    vsha = hashlib.sha256(data).hexdigest()
    rel = f"videos/{a.date}/{a.time.replace(':', '')}-{a.lane}-{a.slug}-{vsha[:8]}.mp4"
    os.makedirs(os.path.dirname(os.path.join(a.work, rel)), exist_ok=True)
    shutil.copyfile(a.video, os.path.join(a.work, rel))
    media = f"{PAGES}/{rel}"

    out = io.StringIO()
    out.write("## This is a comment row. Any row starting with ## will be ignored when your posts are uploaded. You can use comment rows to add notes.,BULK UPLOAD VERSION 3.1 \u2014 Please DO NOT EDIT this cell.,,,,,,,\r\n")
    out.write("## POSTING TIME,CAPTION,LINK,MEDIA,TITLE,FIRST COMMENT,FIRST COMMENT DELAY,TOBI BACKGROUND,REEL OR STORY\r\n")
    stamp = f"{when:%m/%d/%Y}  {when.hour}:{when:%M}"
    csv.writer(out, lineterminator="\r\n").writerow([stamp, caption, "", media, "", "", "", "", "reel"])
    sheet = ("\ufeff" + out.getvalue()).encode("utf-8")
    ssha = hashlib.sha256(sheet).hexdigest()
    srel = f"sheets/{a.date}-{ssha[:10]}.csv"
    os.makedirs(os.path.join(a.work, "sheets"), exist_ok=True)
    open(os.path.join(a.work, srel), "wb").write(sheet)

    with open(os.path.join(vroot, "queue.txt"), "a", encoding="utf-8") as q:
        q.write(f"READY|{a.date}|{a.time}|{a.lane}|{a.slug}|{RAW}/{srel}|{media}\n")
    git("add", "videos", "sheets", cwd=a.work)
    git("-c", f"user.name={OWNER}", "-c", "user.email=noreply@github.com", "commit", "-q", "-m", f"video {a.date} {a.time} {a.lane} {a.slug}", cwd=a.work)
    try:
        git("push", "origin", "HEAD:main", cwd=a.work)
    except subprocess.CalledProcessError:
        git("pull", "--rebase", cwd=a.work)
        git("push", "origin", "HEAD:main", cwd=a.work)
    served(f"{RAW}/{rel}", vsha)
    served(f"{RAW}/{srel}", ssha)
    print(f"QUEUED {a.date} {a.time} {a.lane} {dur:.0f}s {mb:.1f}MB\n{media}\n{RAW}/{srel}")

if __name__ == "__main__":
    main()
