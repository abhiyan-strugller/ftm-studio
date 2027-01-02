#!/usr/bin/env python3
"""Build a film while nobody watches. Every look at a running render loads the whole conversation again:
that, not the film, used up the 5-hour and the weekly limit in December 2026 (see RUNBOOK, "Usage").

  python3 video-engine/unattended.py start <episode folder> --slot "2027-01-02 12:00" --slug card-chip
      starts the build detached from the session (a tracked background command is stopped after 2 hours) and returns at once
  python3 video-engine/unattended.py wait  <episode folder>
      waits 9.5 minutes at most and says READY, FAILED, DIED or still RUNNING. Call it in the FOREGROUND (timeout 600000)
      from the MAIN session, again and again, with nothing in between. Do not end the turn: a machine without activity is
      paused after a few minutes and the render stops with it. Five waits in one message make one look out of 47 minutes. Never wait inside an Agent: its memory is dropped after
      5 minutes, so every look from there loads everything again.
  python3 video-engine/unattended.py fetch <episode folder> <ftm-media branch>
      brings back a film that a dead run left behind

<episode>/steps.txt, one step per line:  name | most minutes it may take | command   (run inside the episode folder)
  Commands find $PY (python with the video tools) and $ASR_DIR (speech models). The last steps must leave
  out/<slug>.mp4 and out/check.txt. Finished steps are remembered in out/steps.done: start again and it goes on there.
  A step that fails is tried once more, then the build stops and says why.
When all steps are done the film, the caption and the check results are saved on this session's own ftm-media work branch
(never main) and the row in topics.csv on main says where they are. So a film is never lost when a session stops."""
import argparse, datetime as dt, os, shutil, signal, subprocess, sys, tempfile, time
from zoneinfo import ZoneInfo

ENGINE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(ENGINE)
MEDIA = os.path.join(os.path.dirname(STUDIO), "ftm-media")
ME = ["-c", "user.name=abhiyan-strugller", "-c", "user.email=noreply@github.com"]


def now():
    return dt.datetime.now(ZoneInfo("America/Edmonton")).strftime("%H:%M")


def git(*a, cwd):
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def put(ep, text):
    tmp = os.path.join(ep, "out", ".status")
    open(tmp, "w", encoding="utf-8").write(text + "\n")
    os.replace(tmp, os.path.join(ep, "out", "STATUS.txt"))
    print(now(), text, flush=True)


def status(ep):
    try:
        return open(os.path.join(ep, "out", "STATUS.txt"), encoding="utf-8").read().strip()
    except FileNotFoundError:
        return ""


def steps(ep):
    for line in open(os.path.join(ep, "steps.txt"), encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            name, minutes, cmd = (x.strip() for x in line.split("|", 2))
            yield name, float(minutes), cmd


def do(ep, name, minutes, cmd):
    env = dict(os.environ, PY=os.path.join(ENGINE, ".venv/bin/python"), ASR_DIR=os.path.join(ENGINE, ".models"))
    log = open(os.path.join(ep, "out", f"log_{name}.txt"), "a", encoding="utf-8")
    p = subprocess.Popen(["sh", "-c", cmd], cwd=ep, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    try:
        return p.wait(timeout=minutes * 60)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        return f"stopped after {minutes:.0f} minutes"


def push(ref, cwd):
    for wait in (0, 4, 8, 16, 32):
        time.sleep(wait)
        r = subprocess.run(["git", "push", "-q", "origin", ref], cwd=cwd, capture_output=True, text=True)
        if r.returncode == 0:
            return True
    print("push refused:", r.stderr.strip()[-300:], flush=True)
    return False


def save(ep, slug):
    """film, caption and check results to this session's own work branch of ftm-media (main is the public site, never push there from here)"""
    branch = git("branch", "--show-current", cwd=MEDIA)
    if not branch.startswith("claude/"):
        return None
    name = os.path.basename(os.path.abspath(ep))
    d = os.path.join(MEDIA, "keep", name)
    os.makedirs(d, exist_ok=True)
    for f in (f"out/{slug}.mp4", "out/check.txt", "caption.txt"):
        if os.path.exists(os.path.join(ep, f)):
            shutil.copyfile(os.path.join(ep, f), os.path.join(d, os.path.basename(f)))
    git("add", "-f", f"keep/{name}", cwd=MEDIA)
    if git("status", "--porcelain", "--", f"keep/{name}", cwd=MEDIA):
        git(*ME, "commit", "-q", "-m", f"keep {name} until it is published", "--", f"keep/{name}", cwd=MEDIA)
    return branch if push(f"HEAD:{branch}", MEDIA) else None


def row(slot, slug, text):
    """status of this film's row in topics.csv on main, without touching the session's own checkout"""
    date, clock = slot.split()
    for _ in range(4):
        git("fetch", "-q", "origin", "main", cwd=STUDIO)
        t = tempfile.mkdtemp()
        git("worktree", "add", "-q", "--detach", t, "FETCH_HEAD", cwd=STUDIO)
        try:
            p = os.path.join(t, "video-engine/topics.csv")
            lines = open(p, encoding="utf-8").read().split("\n")
            hit = [i for i, l in enumerate(lines) if l.split(",")[2:5] == [date, clock, slug]]
            if not hit:
                return False
            new = lines[hit[-1]].rsplit(",", 1)[0] + "," + text.replace(",", ";")
            if new == lines[hit[-1]]:
                return True
            lines[hit[-1]] = new
            open(p, "w", encoding="utf-8").write("\n".join(lines))
            git(*ME, "commit", "-q", "-am", f"Topics: {slug} {slot}: {text[:60]}", cwd=t)
            if subprocess.run(["git", "push", "-q", "origin", "HEAD:main"], cwd=t, capture_output=True).returncode == 0:
                return True
        finally:
            subprocess.run(["git", "worktree", "remove", "--force", t], cwd=STUDIO, capture_output=True)
        time.sleep(5)
    return False


def careful(f, *a):
    """saving and reporting must never break a finished film"""
    try:
        return f(*a)
    except Exception as e:
        print(now(), f.__name__, "did not work:", repr(e), getattr(e, "stderr", "") or "", flush=True)
        return None


def build(ep, slot, slug):
    done_file = os.path.join(ep, "out", "steps.done")
    done = open(done_file).read().split() if os.path.exists(done_file) else []
    for name, minutes, cmd in steps(ep):
        if name in done:
            continue
        for attempt in (1, 2):
            put(ep, f"RUNNING {name}" + (" again" if attempt == 2 else "") + f" since {now()}")
            t0, code = time.time(), do(ep, name, minutes, cmd)
            print(now(), name, "took", round((time.time() - t0) / 60, 1), "min, exit", code, flush=True)
            if code == 0:
                break
        if code != 0:
            tail = open(os.path.join(ep, "out", f"log_{name}.txt"), encoding="utf-8", errors="replace").read()[-1500:]
            if slot:
                careful(row, slot, slug, f"failed in step {name} at {now()} - resume from the run's branch")
            put(ep, f"FAILED {name}: {code}\n{tail}")
            return 1
        open(done_file, "a").write(name + "\n")
    branch = careful(save, ep, slug)
    where = f"film finished {now()} and saved on ftm-media branch {branch} in keep/{os.path.basename(os.path.abspath(ep))}" if branch else f"film finished {now()} but NOT saved outside this machine"
    if slot:
        careful(row, slot, slug, where + " - if no READY line exists 45 minutes later its run is dead: fetch it - do the yes/no check - publish")
    put(ep, f"READY {where}")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=["start", "run", "wait", "fetch"])
    p.add_argument("episode")
    p.add_argument("branch", nargs="?")
    p.add_argument("--slot", default="")
    p.add_argument("--slug", default="")
    p.add_argument("--minutes", type=float, default=9.5)
    a = p.parse_args()
    ep = os.path.abspath(a.episode)
    os.makedirs(os.path.join(ep, "out"), exist_ok=True)
    pid = os.path.join(ep, "out", "build.pid")
    alive = lambda: os.path.exists(pid) and os.path.exists(f"/proc/{open(pid).read().strip()}")

    if a.what == "start":
        if alive():
            sys.exit("already running: " + status(ep))
        list(steps(ep)), a.slug or sys.exit("--slug is missing")
        put(ep, f"RUNNING start {now()}")
        log = open(os.path.join(ep, "out", "build.log"), "a")
        q = subprocess.Popen([sys.executable, os.path.abspath(__file__), "run", ep, "--slot", a.slot, "--slug", a.slug], stdout=log, stderr=log, stdin=subprocess.DEVNULL, start_new_session=True)
        open(pid, "w").write(str(q.pid))
        print("started, process", q.pid, "- now wait ONCE: unattended.py wait", a.episode)
    elif a.what == "run":
        sys.exit(build(ep, a.slot, a.slug))
    elif a.what == "wait":
        end = time.time() + a.minutes * 60
        while status(ep).split(" ")[0] not in ("READY", "FAILED"):
            if time.time() > end:
                print(f"still {status(ep)} (now {now()}). Call the same wait again, nothing else.")
                return
            if not alive():
                time.sleep(3)
                if status(ep).split(" ")[0] not in ("READY", "FAILED"):
                    sys.exit("DIED while " + status(ep))
            time.sleep(15)
        print(status(ep))
        c = os.path.join(ep, "out", "check.txt")
        print(open(c, encoding="utf-8").read()[-3500:] if os.path.exists(c) else "no check.txt")
    else:
        a.branch or sys.exit("which ftm-media branch? topics.csv names it")
        git("fetch", "-q", "origin", a.branch, cwd=MEDIA)
        name = os.path.basename(ep)
        for f in git("ls-tree", "--name-only", "FETCH_HEAD", f"keep/{name}/", cwd=MEDIA).split("\n"):
            to = os.path.join(ep, "" if f.endswith("caption.txt") else "out", os.path.basename(f))
            open(to, "wb").write(subprocess.run(["git", "show", f"FETCH_HEAD:{f}"], cwd=MEDIA, check=True, capture_output=True).stdout)
            print("back:", to, os.path.getsize(to))


if __name__ == "__main__":
    main()
