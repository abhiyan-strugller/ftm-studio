#!/usr/bin/env python3
"""Generate an ORIGINAL, catchy music bed for Reels — procedural, so there is
never a copyright claim on the audio. Each reel gets a melodic hook (a looping
riff in a pentatonic scale, so it is always consonant and easy to listen to), a
bassline, groove (kick / hats / clap) and a chord pad, plus a bass hit synced to
every slide cut. One of several STYLES is chosen from the seed, so reels rotate
between distinct feels and no two sound alike.

Pure Python standard library — NO numpy, NO third-party deps. The bed renders on
every reel, several times a day, so a run must never depend on a pip install.
Deterministic per seed/params; reproducible and varied.

  python3 scripts/gen-reel-bed.py --seconds 30 --out /tmp/bed.wav \
      [--seed 7] [--bpm 96] [--root 55] [--cuts 2.7,6.2,9.8] [--style bounce]
"""
import argparse, array, math, random, wave

SR = 44100
TWO_PI = 2.0 * math.pi

# Minor and major pentatonic (semitone intervals) — both stay consonant.
PENT_MIN = [0, 3, 5, 7, 10]
PENT_MAJ = [0, 2, 4, 7, 9]

# Catchy 16-step riffs as (scale-degree, octave) or None for a rest. Degree
# indexes the pentatonic scale and can exceed its length (wraps up an octave).
RIFFS = [
    [0, None, 2, 3, None, 2, 4, None, 3, None, 2, 0, None, 2, None, None],
    [4, 4, None, 3, 2, None, 0, None, 2, None, 3, None, 4, None, 2, None],
    [0, None, None, 2, None, 3, None, 4, 3, None, 2, None, 0, None, 3, 2],
    [2, None, 3, None, 4, 3, 2, None, 0, None, 0, 2, 3, None, None, None],
    [0, 2, 3, 4, None, 4, 3, 2, 0, None, 2, None, 3, None, 4, None],
]

# Styles. Each sets feel, which elements play, and the drum patterns over 16
# sixteenth-steps (1 bar = 4 beats). '1' = hit.
STYLES = {
    "pulse":  dict(scale=PENT_MIN, lead=0.16, bassg=0.5, padg=0.09, swing=0.0,
                   kick="1000001000100000", hat="0010001000100010", clap="0000000000000000",
                   hatg=0.05, leadoct=2, timbre="soft"),
    "bounce": dict(scale=PENT_MIN, lead=0.22, bassg=0.55, padg=0.07, swing=0.12,
                   kick="1000000010010000", hat="1010101010101011", clap="0000100000001000",
                   hatg=0.08, leadoct=2, timbre="pluck"),
    "lofi":   dict(scale=PENT_MAJ, lead=0.18, bassg=0.5, padg=0.11, swing=0.16,
                   kick="1000000000100000", hat="0010001000100010", clap="0000100000000000",
                   hatg=0.05, leadoct=2, timbre="soft"),
    "drive":  dict(scale=PENT_MIN, lead=0.2, bassg=0.6, padg=0.06, swing=0.0,
                   kick="1001001000100100", hat="1111111111111111", clap="0000100000001000",
                   hatg=0.045, leadoct=3, timbre="pluck"),
    "anthem": dict(scale=PENT_MAJ, lead=0.24, bassg=0.5, padg=0.1, swing=0.0,
                   kick="1000001000100000", hat="0010101000101010", clap="0000100000001000",
                   hatg=0.06, leadoct=3, timbre="bright"),
}
# Dark minor with a flat 2nd: the "rage" sound (hard 808s, rolling hats, stabs)
PENT_DARK = [0, 1, 3, 7, 8]
STYLES["rage"] = dict(scale=PENT_DARK, lead=0.17, bassg=0.0, padg=0.05, swing=0.0,
                      kick="1000000100100000", hat="1010101010101010", clap="0000000010000000",
                      hatg=0.07, leadoct=2, timbre="rage", r808="1000001000100110", g808=0.62)
# More original hard styles so reels rotate between distinct tastes.
STYLES["phonk"] = dict(scale=PENT_DARK, lead=0.14, bassg=0.0, padg=0.04, swing=0.05,
                       kick="1000000010100000", hat="0010001000100010", clap="0000100000001000",
                       hatg=0.06, leadoct=2, timbre="rage", r808="1001000000100100", g808=0.66,
                       cow="1001001010010010", bpm_mul=0.92)
STYLES["drill"] = dict(scale=PENT_MIN, lead=0.16, bassg=0.0, padg=0.05, swing=0.0,
                       kick="1000000000100000", hat="1010101010101010", clap="0000000010000000",
                       hatg=0.06, leadoct=3, timbre="pluck", r808="1000010000001010", g808=0.7, bpm_mul=1.0)
STYLES["hype"] = dict(scale=PENT_MIN, lead=0.22, bassg=0.45, padg=0.06, swing=0.0,
                      kick="1000100010001000", hat="0010001000100010", clap="0000100000001000",
                      hatg=0.08, leadoct=3, timbre="bright", bpm_mul=0.9)
STYLES["dread"] = dict(scale=PENT_DARK, lead=0.12, bassg=0.35, padg=0.12, swing=0.0,
                       kick="1000000000001000", hat="0000000000000000", clap="0000000000000000",
                       hatg=0.0, leadoct=3, timbre="soft", r808="1000000000000000", g808=0.6, bpm_mul=0.5)
HARD_STYLES = ["rage", "phonk", "drill", "hype", "dread"]

# Rage variants: each reel gets different drum/808 patterns, root note and riff,
# so the beds do not all sound like the same loop sped up or slowed down.
RAGE_ROOTS = [41.2, 43.65, 46.25, 49.0, 51.9, 55.0]
RAGE_RIFFS = [
    [0, None, None, 1, None, 0, None, 3, None, None, 4, None, 3, None, 1, None],
    [4, None, 4, None, 3, None, None, 1, 0, None, None, 1, None, 3, None, None],
    [0, 0, None, None, 2, None, 1, None, None, 3, None, None, 4, 3, None, 1],
    [None, 2, None, 0, None, None, 1, None, 3, None, 2, None, None, 4, None, 0],
]
RAGE_VARIANTS = [
    dict(kick="1000000100100000", r808="1000001000100110", hat="1010101010101010", clap="0000000010000000", roll=6),
    dict(kick="1000001000100010", r808="1001000010010010", hat="1011101110111011", clap="0000000010000000", roll=3),
    dict(kick="1010000100100001", r808="1000010000101000", hat="1111111111111111", clap="0000000010000010", roll=7),
    dict(kick="1000000010001000", r808="1000000100000110", hat="1010101110101011", clap="0000000010000000", roll=5),
]
STYLE_NAMES = list(STYLES.keys())


def semitone(root, n):
    return root * (2.0 ** (n / 12.0))


def scale_freq(root, scale, degree, octave):
    o, d = divmod(degree, len(scale))
    return semitone(root, scale[d] + 12 * (o + octave))


def add_note(mix, n, start, freq, dur, gain, timbre, rng):
    s = int(start * SR)
    ln = int(dur * SR)
    if s >= n:
        return
    phase = 0.0
    # pluck/bright add harmonics; soft is near-sine
    h2 = {"soft": 0.12, "pluck": 0.5, "bright": 0.7, "rage": 0.9}.get(timbre, 0.3)
    h3 = {"soft": 0.03, "pluck": 0.22, "bright": 0.4, "rage": 0.6}.get(timbre, 0.12)
    dec = {"soft": 4.5, "pluck": 7.5, "bright": 5.5, "rage": 8.5}.get(timbre, 6.0)
    vib = 0.004 if timbre == "bright" else 0.0
    for j in range(min(ln, n - s)):
        tt = j / SR
        f = freq * (1 + vib * math.sin(TWO_PI * 5.5 * tt))
        phase += TWO_PI * f / SR
        env = math.exp(-tt * dec) * (1 - math.exp(-tt * 120))  # tiny attack
        v = math.sin(phase) + h2 * math.sin(2 * phase) + h3 * math.sin(3 * phase)
        mix[s + j] += gain * v * env


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--bpm", type=float, default=96.0)
    ap.add_argument("--root", type=float, default=55.0)
    ap.add_argument("--cuts", type=str, default="")
    ap.add_argument("--style", type=str, default="")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    # default sound is "rage" (hard 808 trap); other styles only when asked for by name
    style_name = args.style if args.style in STYLES else HARD_STYLES[(args.seed // 11) % len(HARD_STYLES)]
    st = STYLES[style_name]
    riff = RIFFS[(args.seed // 7) % len(RIFFS)]
    if style_name == "rage":
        st = dict(st, **RAGE_VARIANTS[(args.seed // 3) % len(RAGE_VARIANTS)])
    if style_name in HARD_STYLES:
        riff = RAGE_RIFFS[(args.seed // 5) % len(RAGE_RIFFS)]
    scale = st["scale"]

    n = int(SR * args.seconds)
    mix = [0.0] * n
    beat = 60.0 / (args.bpm * st.get("bpm_mul", 1.0))
    step = beat / 4.0                       # sixteenth note
    root = args.root
    if style_name in HARD_STYLES and args.root == 55.0:
        root = RAGE_ROOTS[args.seed % len(RAGE_ROOTS)]
    # bass walks a short loop among scale tones; melody sits 2-3 octaves up
    bass_loop = [0, 0, len(scale), len(scale) - 2]  # root, root, octave, 5th-ish
    lead_base_oct = st["leadoct"]

    total_steps = int(args.seconds / step)
    for i in range(total_steps):
        t = i * step
        t += (st["swing"] * step) if (i % 2 == 1) else 0.0  # swing offbeats
        bar_step = i % 16
        bar = i // 16

        # --- kick / hat / clap
        if st["kick"][bar_step] == "1":
            add_kick(mix, n, t, 0.9)
        if st["hat"][bar_step] == "1":
            add_hat(mix, n, t, st["hatg"], rng)
        if st["clap"][bar_step] == "1":
            add_clap(mix, n, t, 0.16, rng)

        if st.get("cow") and st["cow"][bar_step] == "1":       # phonk cowbell
            add_cowbell(mix, n, t, 0.11 if bar_step % 4 else 0.15)

        # --- rage: distorted gliding 808 + hat rolls at the end of every 4th bar
        if st.get("r808"):
            if st["r808"][bar_step] == "1":
                d808 = bass_loop[(bar * 2 + bar_step // 8) % len(bass_loop)]
                add_808(mix, n, t, scale_freq(root, scale, d808, 0), beat * 0.95, st["g808"])
            if bar % 4 == 3 and bar_step >= 12:
                add_hat(mix, n, t + step / 2, st["hatg"] * 0.9, rng)
                add_hat(mix, n, t + step / 4, st["hatg"] * 0.6, rng)
            if bar % 2 == 1 and bar_step == st.get("roll", 6):        # hat roll fill
                for k in range(1, 4):
                    add_hat(mix, n, t + step * k / 4, st["hatg"] * (0.5 + 0.15 * k), rng)
            if bar % 8 == 7 and bar_step >= 8:                  # snare-roll build every 8 bars
                add_clap(mix, n, t, 0.07 + 0.02 * (bar_step - 8), rng)
                add_clap(mix, n, t + step / 2, 0.06 + 0.02 * (bar_step - 8), rng)
            if bar % 8 == 0 and bar_step == 0 and bar > 0:      # phrase restart: big hit
                add_kick(mix, n, t, 1.0)
                add_808(mix, n, t, scale_freq(root, scale, 0, 0), beat * 2.0, st["g808"])

        # --- bass on quarter notes
        if st["bassg"] > 0 and bar_step % 4 == 0:
            bdeg = bass_loop[(bar * 4 + bar_step // 4) % len(bass_loop)]
            add_note(mix, n, t, scale_freq(root, scale, bdeg, 1), beat * 0.9,
                     st["bassg"], "soft", rng)

        # --- melody riff
        deg = riff[bar_step]
        if st.get("r808") and bar % 8 in (0, 4):               # breathe: drop the lead on phrase starts
            deg = None
        if deg is not None:
            if st.get("r808") and bar % 4 == 3:                 # lift an octave on every 4th bar
                deg += len(scale)
            freq = scale_freq(root, scale, deg, lead_base_oct)
            add_note(mix, n, t, freq, step * 1.8, st["lead"], st["timbre"], rng)

    # --- chord pad: slow fifth drone that swells
    for i in range(n):
        tt = i / SR
        swell = 0.3 + 0.7 * (i / n)
        pad = 0.5 * math.sin(TWO_PI * semitone(root, 12) * tt) \
            + 0.5 * math.sin(TWO_PI * semitone(root, 19) * tt + 0.3)
        pad *= st["padg"] * swell * (0.85 + 0.15 * math.sin(TWO_PI * (1.0 / (3 * beat)) * tt))
        mix[i] += pad

    # --- slide-cut hits (keep the edit glued to the sound)
    cuts = [float(c) for c in args.cuts.split(",") if c.strip()]
    for c in cuts:
        add_kick(mix, n, c, 1.0)
        rdur = int(0.5 * SR)
        s = int(c * SR)
        rs = max(0, s - rdur)
        if s > rs:
            raw = [rng.uniform(-1, 1) for _ in range(s - rs)]
            win, acc = 48, 0.0
            sm = [0.0] * len(raw)
            for j in range(len(raw)):
                acc += raw[j]
                if j >= win:
                    acc -= raw[j - win]
                sm[j] = acc / win
            for j in range(len(raw)):
                mix[rs + j] += 0.1 * sm[j] * (j / len(raw)) ** 2

    # --- fade, soft-clip, normalise under the voice
    fi, fo = int(0.3 * SR), int(1.1 * SR)
    for i in range(n):
        e = 1.0
        if i < fi:
            e = i / fi
        elif i > n - fo:
            e = max(0.0, (n - i) / fo)
        mix[i] = math.tanh(mix[i] * e * 1.05)
    peak = max((abs(v) for v in mix), default=1.0) or 1.0
    scale_out = 0.74 / peak
    pcm = array.array("h", (int(max(-1.0, min(1.0, v * scale_out)) * 32767) for v in mix))
    with wave.open(args.out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"bed: {args.out} ({args.seconds:.1f}s, seed {args.seed}, style {style_name}, "
          f"bpm {args.bpm:.0f}, root {args.root:.1f}Hz, riff {(args.seed//7)%len(RIFFS)}, "
          f"{len(cuts)} cuts, numpy-free)")


def add_cowbell(mix, n, t, g):
    s = int(t * SR)
    for j in range(min(int(0.22 * SR), n - s)):
        if s + j < 0:
            continue
        tt = j / SR
        v = math.copysign(1.0, math.sin(TWO_PI * 587 * tt)) + math.copysign(1.0, math.sin(TWO_PI * 845 * tt))
        mix[s + j] += g * 0.35 * v * math.exp(-tt * 18)


def add_808(mix, n, t, freq, dur, g):
    """Heavy sub with a quick downward glide, long tail, then driven through tanh for grit."""
    s = int(t * SR)
    ln = int(dur * SR)
    phase = 0.0
    for j in range(min(ln, n - s)):
        if s + j < 0:
            continue
        tt = j / SR
        f = freq * (1.0 + 1.2 * math.exp(-tt * 40))
        phase += TWO_PI * f / SR
        env = math.exp(-tt * 3.2) * (1 - math.exp(-tt * 400))
        mix[s + j] += g * math.tanh(3.2 * math.sin(phase)) * env * 0.55


def add_kick(mix, n, t, g):
    s = int(t * SR)
    dur = int(0.3 * SR)
    phase = 0.0
    for j in range(min(dur, n - s)):
        if s + j < 0:
            continue
        tt = j / SR
        f = 120 * math.exp(-tt * 22) + 44
        phase += TWO_PI * f / SR
        mix[s + j] += g * 0.5 * math.sin(phase) * math.exp(-tt * 9)


def add_hat(mix, n, t, g, rng):
    s = int(t * SR)
    dur = int(0.04 * SR)
    for j in range(min(dur, n - s)):
        if s + j < 0:
            continue
        mix[s + j] += g * rng.uniform(-1, 1) * math.exp(-j / (0.004 * SR))


def add_clap(mix, n, t, g, rng):
    s = int(t * SR)
    dur = int(0.12 * SR)
    for j in range(min(dur, n - s)):
        if s + j < 0:
            continue
        env = math.exp(-j / (0.03 * SR)) * (1 - math.exp(-j / (0.001 * SR)))
        mix[s + j] += g * rng.uniform(-1, 1) * env


if __name__ == "__main__":
    main()
