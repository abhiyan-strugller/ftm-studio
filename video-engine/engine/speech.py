"""The voice: Kokoro line by line, several takes each, every take read by speech recognition; then the word times.

code/lines.txt      voice: am_fenrir+am_michael        (a+b = a blend of 60 % and 40 %)
                                                       ("voice: files" = frames/audio/lines/<line>.wav were made with another tool)
                    speed: 1.05
                    accept: trilogy = trelegy          (a spelling the recognisers use for a name)
                    l1 | .30 | At least {seventeen=17} states were hit.
                    line | pause after it in seconds | what is said, {spoken=shown in the captions}

code/takes.json     which take was kept, so that the same voice can be made again on another machine
code/timeline.json  when every word is spoken
frames/audio/       lines/<line>.wav, voice.wav"""
import difflib
import functools
import glob
import itertools
import json
import os
import re
import subprocess

import numpy as np
import soundfile as sf
import soxr

from .episode import FPS, HOME, path

SR = 48000
MODELS = os.environ.get("ASR_DIR") or os.path.join(HOME, ".models")
LEAD = .16                                           # silence before the first word


# ------------------------------------------------------------------ what is said
class Line:
    def __init__(self, name, gap, text, voice, speed):
        self.name, self.gap, self.voice, self.speed = name, gap, voice, speed
        self.said, self.shown = "", []               # shown = [(word in the captions, how many spoken words it stands for)]
        text = re.sub(r"(\{[^{}]*\})([^\s{}]+)", lambda m: m[1][:-1] + m[2] + "}" if "=" in m[1] else m[0], text)      # "{ten=10}." keeps its full stop
        for part in re.findall(r"\{[^{}]*\}|[^{}]+", text):
            if part[0] == "{":
                said, _, shown = part[1:-1].partition("=")
                tail = re.search(r"[.,?!:;]*$", shown)[0]
                self.said += said.strip() + tail
                self.shown += _shares(spoken(said), shown.split())
            else:
                self.said += part
                for w in part.split():
                    n = len(spoken(w))
                    if n or not self.shown:
                        self.shown.append((w, n))
                    else:                            # a dash on its own belongs to the word before it
                        self.shown[-1] = (self.shown[-1][0] + " " + w, self.shown[-1][1])
        self.said = re.sub(r"\s+", " ", self.said).strip()


def _shares(said, shown):
    """{five million dollars=$5 million}: $5 stands for one spoken word, million for two"""
    if len(shown) > len(said):
        raise SystemExit(f"{{{' '.join(said)}={' '.join(shown)}}} shows more words than are said")
    same = lambda a, b: difflib.SequenceMatcher(None, *("".join(x for x in canon(q) if x not in ("dollars", "cents", "percent")) for q in (a, b))).ratio()
    best = max(itertools.combinations(range(1, len(said)), len(shown) - 1), key=lambda c: sum(same(" ".join(said[i:j]), w) for i, j, w in zip((0, *c), (*c, len(said)), shown)))
    return [(w, j - i) for i, j, w in zip((0, *best), (*best, len(said)), shown)]


def spoken(text):
    return re.findall(r"[A-Za-z0-9']+", text.replace("\u2019", "'"))


def script():
    """-> lines, accepted spellings"""
    voice, speed, accept, out = None, 1.0, [], []
    for n, raw in enumerate(open(path("code/lines.txt"), encoding="utf-8"), 1):
        row = raw.strip()
        if not row or row[0] == "#":
            continue
        if "|" not in row:
            k, _, v = (x.strip() for x in row.partition(":"))
            if k == "voice":
                voice = v
            elif k == "speed":
                speed = float(v)
            elif k == "accept":
                accept += [tuple(y.strip() for y in x.split("=")) for x in v.split(",")]
            else:
                raise SystemExit(f"code/lines.txt, row {n}: {row!r} is neither a setting nor 'line | pause | text'")
            continue
        name, gap, text = (x.strip() for x in row.split("|", 2))
        out.append(Line(name, float(gap), text, voice, speed))
    if not voice or not out:
        raise SystemExit("code/lines.txt needs 'voice: ...' and at least one 'line | pause | text'")
    if len({x.name for x in out}) < len(out):
        raise SystemExit("code/lines.txt: two lines have the same name")
    return out, accept


# ------------------------------------------------------------------ comparing what was heard with the script
ONES = dict(zip("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(), range(20)))
TENS = dict(zip("twenty thirty forty fifty sixty seventy eighty ninety".split(), range(20, 100, 10)))
SCALE = dict(thousand=10**3, million=10**6, billion=10**9, trillion=10**12, quadrillion=10**15, quintillion=10**18)
ORDER = "zeroth first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth".split()
SHORT = {"can't": "can not", "cannot": "can not", "won't": "will not", "let's": "let us", "gonna": "going to", "okay": "ok", "percent.": "percent", "per cent": "percent", "u.s.a": "usa", "u.s": "us", "u.k": "uk", "u. s": "us"}


def _number(words, i):
    """reads one number that starts at words[i] -> value, next place; words may be digits already"""
    def small(i):
        v, j, hit = 0, i, False
        if j < len(words) and re.fullmatch(r"\d+(\.\d+)?", words[j]):
            return float(words[j]) if "." in words[j] else int(words[j]), j + 1, True
        if j < len(words) and words[j] in ONES:
            v, j, hit = ONES[words[j]], j + 1, True
        elif j < len(words) and words[j] in TENS:
            v, j, hit = TENS[words[j]], j + 1, True
            if j < len(words) and 0 < ONES.get(words[j], 0) < 10:
                v, j = v + ONES[words[j]], j + 1
        if hit and v < 100 and j < len(words) and words[j] == "hundred":
            v, j = v * 100, j + 1
            k = j + (j < len(words) and words[j] == "and")
            r, q, more = small(k) if k < len(words) and (words[k] in ONES or words[k] in TENS) else (0, j, False)
            if more and r < 100:
                v, j = v + r, q
        return v, j, hit
    total, last, got = 0, 10**21, False
    while True:
        v, j, hit = small(i)
        if not hit:
            return (total, i) if got else (None, i)
        if j + 1 < len(words) and words[j] == "point" and words[j + 1] in ONES:
            d = j + 1
            while d < len(words) and words[d] in ONES and ONES[words[d]] < 10:
                d += 1
            v, j = float(f"{v}." + "".join(str(ONES[w]) for w in words[j + 1:d])), d
        if j < len(words) and SCALE.get(words[j], 10**21) < last:
            last = SCALE[words[j]]
            total, i, got = total + v * last, j + 1, True
            if i + 1 < len(words) and words[i] == "and" and (words[i + 1] in ONES or words[i + 1] in TENS):
                i += 1
            continue
        if got and last > 1 and v < last:
            return total + v, j
        if got:
            return total, i
        return v, j


def canon(text, accept=()):
    """lower-case words with every number in digits, so that "sixty-six thousand", "66,000" and "66 thousand" are the same"""
    t = " " + text.lower().replace("\u2019", "'").replace("\u2013", "-") + " "
    for a, b in accept:
        t = re.sub(rf"(?<![a-z0-9]){re.escape(a.lower())}(?![a-z0-9])", b.lower(), t)
    for a, b in SHORT.items():
        t = re.sub(rf"(?<![a-z0-9]){re.escape(a)}(?![a-z0-9])", b, t)
    t = re.sub(r"n't\b", " not", t)
    for a, b in (("'re", " are"), ("'ll", " will"), ("'ve", " have"), ("'m", " am"), ("it's", "it is"), ("that's", "that is"), ("what's", "what is"), ("here's", "here is"), ("there's", "there is")):
        t = re.sub(rf"{a}\b", b, t)
    t = re.sub(r"(\d),(?=\d\d\d)", r"\1", t)
    t = re.sub(r"\b(a|an) (?=(hundred|thousand|million|billion|trillion|dollar)\b)", "one ", t)
    t = re.sub(rf"\b({'|'.join([*ONES, *TENS])}|\d+) and a half\b", r"\1 point five", t)
    t = re.sub(r"\b(\d+) point (?=five\b)five\b", r"\1.5", t)
    t = re.sub(r"\$\s?(\d+(?:\.\d+)?)((?: (?:thousand|million|billion|trillion))?)", lambda m: f"{m[1]}{m[2]} dollars " if m[2] or "." not in m[1] else (f"{m[1].split('.')[0]} dollars " if int(m[1].split('.')[0]) else "") + f"{int((m[1].split('.')[1] + '0')[:2])} cents ", t)
    t = t.replace("%", " percent ").replace("\u00a2", " cents ").replace("&", " and ").replace("-", " ").replace("/", " ")
    t = re.sub(r"\b(\d+)(st|nd|rd|th)\b", lambda m: ORDER[int(m[1])] if int(m[1]) < len(ORDER) else m[0], t)
    w = re.findall(r"\d+(?:\.\d+)?(?:st|nd|rd|th)?|[a-z']+", re.sub(r"(?<=\d)(?=[a-z])(?!(?:st|nd|rd|th)\b)|(?<=[a-z])(?=\d)", " ", t))
    w = [x.replace("'", "") for x in w if x.strip("'")]
    out, i, pair = [], 0, None
    while i < len(w):
        v, j = _number(w, i)
        if v is None:
            out.append({"dollar": "dollars", "cent": "cents"}.get(w[i], w[i]))
            i, pair = i + 1, None
            continue
        v = int(v) if float(v).is_integer() else round(v, 6)
        if pair is not None and isinstance(v, int) and 9 < v < 100 and 9 < pair < 100:      # twenty | twenty-seven -> 2027
            out[-1], pair = str(pair * 100 + v), None
        else:
            out.append(str(v))
            pair = v if isinstance(v, int) else None
        i = j
    out = [x for k, x in enumerate(out) if not (x == "and" and 0 < k < len(out) - 1 and out[k - 1] == "dollars" and out[k + 1].isdigit())]
    for k in range(len(out) - 1, 0, -1):             # "a dollar fifty" is a dollar and fifty cents
        if out[k - 1] == "dollars" and out[k].isdigit() and int(out[k]) < 100 and out[k + 1:k + 2] != ["cents"]:
            out.insert(k + 1, "cents")
    return out


def differences(want, heard, accept=()):
    """-> [(places in the script, words of the script, words that were heard)]; word breaks do not count (cyber attacks = cyberattacks)"""
    a, b = canon(want, accept), canon(heard, accept)
    out = []
    for op, i, j, p, q in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal" and "".join(a[i:j]) != "".join(b[p:q]):
            out.append((set(range(i, j)) or {i, i - 1}, " ".join(a[i:j]), " ".join(b[p:q])))
    return out


def in_both(x, y):
    """differences both recognisers have at the same place"""
    return [d for d in x if any(d[0] & e[0] for e in y)]


# ------------------------------------------------------------------ two recognisers
def _one(kind, name):
    hit = sorted(glob.glob(f"{MODELS}/{kind}/**/{name}", recursive=True))
    if not hit:
        raise SystemExit(f"no {kind} model in {MODELS}: run video-engine/setup.sh")
    return hit[0]


@functools.lru_cache(None)
def _ear(kind):
    import sherpa_onnx as so
    n = os.cpu_count() or 4
    if kind == "parakeet":
        return so.OfflineRecognizer.from_transducer(encoder=_one(kind, "encoder*.onnx"), decoder=_one(kind, "decoder*.onnx"), joiner=_one(kind, "joiner*.onnx"), tokens=_one(kind, "tokens.txt"), model_type="nemo_transducer", num_threads=n)
    return so.OfflineRecognizer.from_whisper(encoder=_one(kind, "*encoder.int8.onnx"), decoder=_one(kind, "*decoder.int8.onnx"), tokens=_one(kind, "*tokens.txt"), language="en", task="transcribe", num_threads=n)


def _listen(kind, a):
    r = _ear(kind)
    s = r.create_stream()
    s.accept_waveform(16000, a.astype(np.float32))
    r.decode_stream(s)
    return s.result


def hear(a, sr, kind="parakeet", words=False):
    """a mono sound -> what this recogniser understands; words=True -> [{w, s, e}] from parakeet"""
    a = soxr.resample(np.concatenate([np.zeros(int(.2 * sr)), a, np.zeros(int(.4 * sr))]), sr, 16000)
    if kind == "whisper":                            # takes 30 s at most: cut at the quietest spot before 28 s
        out, i, piece = [], 0, 28 * 16000
        while i < len(a):
            j = min(len(a), i + piece)
            if j < len(a):
                e = [float((a[k:k + 1600] ** 2).mean()) for k in range(j - 96000, j - 1600, 1600)]
                j = j - 96000 + int(np.argmin(e)) * 1600 + 800
            out.append(_listen(kind, a[i:j]).text.strip())
            i = j
        return re.sub(r"\[[^\]]*\]|\([^)]*\)|\u266a", "", " ".join(out)).strip()
    r = _listen(kind, a)
    if not words:
        return r.text.strip()
    W = []
    for t, ts in zip(r.tokens, r.timestamps):
        if t.startswith((" ", "\u2581")) or not W:
            W.append(dict(w=t.strip(" \u2581"), s=max(0, float(ts) - .2), e=float(ts) - .12))
        else:
            W[-1]["w"] += t
            W[-1]["e"] = float(ts) - .12
    return W


def sound_of(file):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", file, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


# ------------------------------------------------------------------ takes
@functools.lru_cache(None)
def _kokoro():
    from kokoro_onnx import Kokoro
    return Kokoro(_one("kokoro", "kokoro-v1.0.onnx"), _one("kokoro", "voices-v1.0.bin"))


def say(text, voice, speed):
    """-> mono sound without the silence around it, sample rate. voice: one name, a+b (60/40) or .45*a+b"""
    k = _kokoro()
    v = voice
    if "+" in voice:
        a, b = voice.split("+")
        share, a = (float(a.split("*")[0]), a.split("*")[1]) if "*" in a else (.6, a)
        v = share * k.get_voice_style(a) + (1 - share) * k.get_voice_style(b)
    a, sr = k.create(text, voice=v, speed=speed, lang="en-us")
    i = np.where(np.abs(a) > .006)[0]
    return a[max(0, i[0] - int(.02 * sr)):i[-1] + int(.09 * sr)], sr


def melody(a, sr):
    """how much the pitch moves (half tones): flat readings are thrown out"""
    n, h, out = int(.04 * sr), int(.01 * sr), []
    for i in range(0, len(a) - n, h):
        w = a[i:i + n] * np.hanning(n)
        if np.sqrt((w ** 2).mean()) < .012:
            continue
        r = np.fft.irfft(np.abs(np.fft.rfft(w, 4 * n)) ** 2)[:n]
        lo, hi = int(sr / 380), int(sr / 70)
        k = lo + int(r[lo:hi].argmax())
        if r[k] > .45 * r[0]:
            out.append(12 * np.log2(sr / k / 55))
    p = np.array(out)
    if len(p) < 8:
        return 0.
    return float(p[(p > np.percentile(p, 4)) & (p < np.percentile(p, 96))].std())


def choose(x, accept, before=None, after=None):
    """five speeds; the liveliest take that both recognisers read right wins. None right: more speeds and blends, and then it also has to be right between its neighbours"""
    right = lambda a, sr, kind, want: not differences(want, hear(a, sr, kind), accept)
    first = []
    for k in (.94, .97, 1., 1.03, 1.06):
        a, sr = say(x.said, x.voice, x.speed * k)
        first.append((right(a, sr, "parakeet", x.said), melody(a, sr), a, sr, x.voice, round(x.speed * k, 4)))
    first.sort(key=lambda q: (-q[0], -q[1]))
    for q in first:
        if q[0] and right(q[2], q[3], "whisper", x.said):
            return q[1:], "right in both"
    a, _, b = x.voice.partition("+")
    blends = [x.voice] + ([f"{s}*{a.split('*')[-1]}+{b}" for s in (.45, .75, .3)] if b else [])
    edge = [np.zeros(0), np.zeros(0)] if before is None and after is None else [x_ if x_ is not None else np.zeros(0) for x_ in (before, after)]
    for v in blends:
        for k in (.90, 1.0, .96, 1.08, 1.04, .88, 1.12):
            a_, sr = say(x.said, v, x.speed * k)
            if all(right(a_, sr, kind, x.said) for kind in ("parakeet", "whisper")):
                full = np.concatenate([edge[0][-2 * sr:], np.zeros(int(.5 * sr)), a_, np.zeros(int(.5 * sr)), edge[1][:2 * sr]])
                want = " ".join(canon(x.said, accept))
                if any(want in " ".join(canon(hear(full, sr, kind), accept)) for kind in ("parakeet", "whisper")):
                    return (melody(a_, sr), a_, sr, v, round(x.speed * k, 4)), "right in both, second round"
    return first[0][1:], "LOOK: " + ("only parakeet reads it right" if first[0][0] else "neither recogniser reads it right")


def make(only=()):
    """takes for the lines that need one (or for the lines that are named), then the timeline"""
    L, accept = script()
    bad = [k for k in only if k not in [x.name for x in L]]
    if bad:
        raise SystemExit(f"no such line: {bad}")
    keep = path("code/takes.json")
    T = json.load(open(keep)) if os.path.exists(keep) else {}
    wav = lambda x: path("frames/audio/lines", x.name + ".wav")
    sounds, worst = {}, []
    for x in L:
        t, same = T.get(x.name), False
        if t and t["text"] == x.said and t["script"] == [x.voice, x.speed] and x.name not in only and x.voice != "files":
            same = True
            if not os.path.exists(wav(x)):           # another machine: the stored take is made again
                a, sr = say(x.said, t["voice"], t["speed"])
                sf.write(wav(x), a, sr)
                if abs(len(a) / sr - t["seconds"]) > .03:      # no reason to stop: the word times are made new below
                    print(f"{x.name} is {len(a) / sr - t['seconds']:+.2f} s off its stored length", flush=True)
        if x.voice == "files":                       # spoken by another tool: taken as it is, but checked
            if not os.path.exists(wav(x)):
                raise SystemExit(f"voice: files, but {wav(x)} is missing")
            a, sr = sf.read(wav(x))
            bad = [k for k in ("parakeet", "whisper") if differences(x.said, hear(a, sr, k), accept)]
            T[x.name], same = dict(text=x.said, script=[x.voice, x.speed], voice=x.voice, speed=1., seconds=round(len(a) / sr, 4)), True
            print(f"{x.name:6} {len(a) / sr:5.2f} s  melody {melody(a, sr):4.2f}  " + (f"LOOK: {' and '.join(bad)} hear something else" if bad else "right in both"), flush=True)
            worst += [x.name] * (len(bad) > 1)
        if not same:
            near = [sounds.get(y.name) for y in L]
            i = L.index(x)
            (m, a, sr, voice, speed), how = choose(x, accept, near[i - 1] if i else None)
            sf.write(wav(x), a, sr)
            T[x.name] = dict(text=x.said, script=[x.voice, x.speed], voice=voice, speed=speed, seconds=round(len(a) / sr, 4))
            print(f"{x.name:6} {len(a) / sr:5.2f} s  melody {m:4.2f}  speed {speed:.3f}  {how}", flush=True)
            if how.startswith("LOOK"):
                worst.append(x.name + " " + how)
                print("       script :", x.said, *(f"\n       {k:8}: {hear(a, sr, k)}" for k in ("parakeet", "whisper")), flush=True)
        sounds[x.name] = sf.read(wav(x))[0]
    json.dump({x.name: T[x.name] for x in L}, open(keep, "w"), indent=1)
    timeline(L, accept)
    if worst:
        print("LOOK AT:", "; ".join(worst), "- change the wording or the spelling in lines.txt")
        return 1
    return 0


# ------------------------------------------------------------------ word times
def timeline(L, accept=()):
    """lines + pauses -> frames/audio/voice.wav and code/timeline.json"""
    V, t, W, LN = [np.zeros(int(LEAD * SR))], LEAD, [], {}
    for x in L:
        a, sr = sf.read(path("frames/audio/lines", x.name + ".wav"))
        b = soxr.resample(a, sr, SR)
        d, f = len(b) / SR, int(.006 * SR)
        b[:f] *= np.linspace(0, 1, f)
        b[-f:] *= np.linspace(1, 0, f)
        LN[x.name] = [round(t, 3), round(t + d, 3)]
        sp, heard = spoken(x.said), hear(b, SR, words=True)
        n = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
        st = [None] * len(sp)
        for i, j, k in difflib.SequenceMatcher(None, [n(w) for w in sp], [n(q["w"]) for q in heard], autojunk=False).get_matching_blocks():
            for q in range(k):
                st[i + q] = min(d, heard[j + q]["s"])
        st[0] = 0. if st[0] is None else min(st[0], .12)
        size = [len(w) + 1.5 for w in sp] + [0]
        st.append(d)
        i = 0
        while i < len(sp):                           # words that were written differently (numbers) get their share of the gap
            if st[i] is None:
                j = i
                while st[j] is None:
                    j += 1
                s0, total = st[i - 1], sum(size[i - 1:j])
                for k in range(i, j):
                    st[k] = s0 + (st[j] - s0) * sum(size[i - 1:k]) / total
                i = j
            i += 1
        k = 0
        for w, c in x.shown:
            W.append(dict(w=w, s=round(t + st[k], 3), e=round(t + min(st[k + c], d), 3), line=x.name))
            k += c
        if k != len(sp):
            raise SystemExit(f"{x.name}: {len(sp)} spoken words but the captions stand for {k}")
        V += [b, np.zeros(int(x.gap * SR))]
        t += d + x.gap
    v = np.concatenate(V)
    sf.write(path("frames/audio/voice.wav"), v, SR)
    new = dict(frames=int(round(len(v) / SR * FPS)), lines=LN, words=W)
    p = path("code/timeline.json")
    old = json.load(open(p)) if os.path.exists(p) else None
    close = old and old["frames"] == new["frames"] and [w["w"] for w in old["words"]] == [w["w"] for w in W] and list(old["lines"]) == list(LN) and all(abs(a - b) < .012 for k in LN for a, b in zip(LN[k], old["lines"][k]))
    if not close:                                    # the same voice made again leaves the file alone, so nothing has to be composed twice
        json.dump(new, open(p, "w"), indent=0)
    print(f"{new['frames']} frames, {new['frames'] / FPS:.2f} s", "(timeline unchanged)" if close else "")
    print(" ".join(f"{w['w']}@{w['s']:.2f}" for w in W))
