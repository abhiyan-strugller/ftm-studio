"""Music and effects, all synthesised here, and the mix with the voice.

code/music.py of an episode:    from engine.sound import *
                                song = Bars(84)                          # whole bars that fill the film, so that it loops
                                def music(m):
                                    for i, t in song:                    # bar number, second in which it begins
                                        for k, n in enumerate(chord(("Dm9", "Gm7")[i % 2])): m.add(vibes(n, 2.), t + k * .02, .03, pan=-.4 + .3 * k)
                                def effects(s):
                                    s.add(thud(), T.start("l2"), .12)    # sound, second, loudness (.02 hardly there, .05 clear, .15 strong), pan
n = note number (60 = middle C), d = seconds, v = how hard. The engine sets the music below the voice and ducks it while someone speaks.
music.py may also set ROOM = (seconds, share) of the music's reverb (1.9, .22), ABOVE = dB the voice is above the music (11), DUCK = dB the music
goes down for the voice (9), BREATHS = [lines before which someone breathes in]. An instrument that is not here: a few lines with secs, hz, noise, band."""
import functools
import re
import subprocess

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

from .draw import CPS
from .episode import Film, Timeline, load, path

SR = 48000
T = Timeline()
END = T.end
rng = np.random.default_rng(101)
film = functools.lru_cache(None)(Film)


# ------------------------------------------------------------------ when things happen
class Bars:
    """for i, t in Bars(84): bar number and the second it begins. .bar and .beat are seconds, .n is the number of bars, .bpm the real tempo"""

    def __init__(self, bpm, beats=4):
        self.n = max(1, int(round(END / (beats * 60 / bpm))))
        self.bar = END / self.n
        self.beat, self.beats = self.bar / beats, beats
        self.bpm = 60 / self.beat

    def __iter__(self):
        return iter([(i, i * self.bar) for i in range(self.n)])


def cuts():
    """[(shot, its first second)] without the first shot"""
    f = film()
    return [(s, a / 30) for s, a, _ in f.cuts[1:]]


def rows():
    """[(second in which a panel row comes, the row)]"""
    return [(r.at, r) for p in film().panels for r in p.rows if r.at is not None]


KINDS = {"": (0, 4, 7), "m": (0, 3, 7), "5": (0, 7, 12), "6": (0, 4, 7, 9), "m6": (0, 3, 7, 9), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10), "m7b5": (0, 3, 6, 10), "maj7": (0, 4, 7, 11), "9": (0, 4, 10, 14), "m9": (0, 3, 10, 14), "maj9": (0, 4, 11, 14), "add9": (0, 4, 7, 14), "madd9": (0, 3, 7, 14), "sus2": (0, 2, 7), "sus4": (0, 5, 7), "7sus4": (0, 5, 7, 10), "dim": (0, 3, 6), "aug": (0, 4, 8)}


def root(name, low=36):
    """chord name -> its bass note at or above low"""
    k = "C D EF G A B".index(name[0]) + (name[1:2] == "#") - (name[1:2] == "b")
    return low + (k - low) % 12


def chord(name, low=60):
    """chord("Am9") -> four notes close together from low upwards"""
    kind = name[2:] if name[1:2] in ("#", "b") else name[1:]
    if kind not in KINDS:
        raise SystemExit(f"chord {name!r}: known are C, Cm, C7 ... with {' '.join(k for k in KINDS if k)}")
    return sorted(low + (root(name, 0) + q - low) % 12 for q in KINDS[kind])


# ------------------------------------------------------------------ tools, also for the episode's own instruments
def secs(d):
    return np.arange(int(d * SR)) / SR


def noise(d):
    return rng.standard_normal(int(d * SR))


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def band(x, lo, hi, order=2):
    """keeps what is between lo and hi hertz; None = open on that side"""
    s = butter(order, [lo, hi], "band", fs=SR, output="sos") if lo and hi else butter(order, lo or hi, "high" if lo else "low", fs=SR, output="sos")
    return sosfilt(s, x, axis=0)


def fades(t, a=.005, b=.1):
    return np.minimum(1, t / a) * np.minimum(1, (len(t) / SR - t) / b)


def _parts(t, f, *k):
    """sum of (multiple of f, loudness, how fast it dies)"""
    return sum(a * np.sin(2 * np.pi * f * q * t + .7 * i) * np.exp(-t * d) for i, (q, a, d) in enumerate(k) if f * q < 16000)


def verb(x, d=1.6, wet=.25, hp=300, seed=1):
    """a room: seconds it rings, how much of it"""
    t = secs(d)
    ir = band(np.random.default_rng(seed).standard_normal((len(t), 2)) * np.exp(-t * 5 / d)[:, None], hp, 5200)
    ir /= np.sqrt((ir ** 2).sum(0))
    return x + wet * np.stack([fftconvolve(x[:, k], ir[:, k])[:len(x)] for k in (0, 1)], 1)


class Track:
    def __init__(self):
        self.x = np.zeros((int(END * SR), 2))

    def add(self, sound, t, level=.05, pan=0.):
        i = int(t * SR)
        if i < 0:
            sound, i = sound[-i:], 0
        sound = sound[:max(0, len(self.x) - i)]
        if len(sound):
            a = (pan + 1) * np.pi / 4
            side = np.array([np.cos(a), np.sin(a)]) * 1.414
            self.x[i:i + len(sound)] += (sound if sound.ndim == 2 else sound[:, None]) * level * side


# ------------------------------------------------------------------ instruments
def felt(n, d=2.6, v=1.):
    """felt piano: soft hammer, the high partials die first"""
    t, f, h = secs(d), hz(n), secs(.09)
    o = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + .00035 * k * k) * t + rng.uniform(0, 6)) * np.exp(-t * (1.3 + .75 * k + f / 900)) / k ** 1.75 * (1 if k < 5 else .5) for k in range(1, 9) if f * k < 9000)
    o = o * np.minimum(1, t / .009)
    o[:len(h)] += band(noise(.09), 90, 900) * np.exp(-h * 55) * .16
    return o * v * np.minimum(1, (d - t) / .25)


def epiano(n, d=2., v=1.):
    """electric piano with tines and a slow tremolo"""
    t, f = secs(d), hz(n)
    md = (1.5 * v * np.exp(-t * 5.5) + .16) * np.sin(2 * np.pi * f * t) + .34 * v * np.exp(-t * 16) * np.sin(2 * np.pi * f * 14 * t)
    y = np.sin(2 * np.pi * f * t + md) * np.exp(-t * (1.3 + .006 * n)) + .22 * np.sin(4 * np.pi * f * t) * np.exp(-t * 3.2)
    return y * v * fades(t, .004, .12) * (1 + .10 * np.sin(2 * np.pi * 4.6 * t))


def celesta(n, d=1.9, v=1.):
    t = secs(d)
    return _parts(t, hz(n), (1, 1, 3.2), (4, .38, 9), (7.1, .10, 24)) * v * fades(t, .0015, .2)


def vibes(n, d=2., v=1.):
    """vibraphone: struck bar with a slow motor"""
    t = secs(d)
    return _parts(t, hz(n), (1, 1, 1.5), (3.98, .24 * v, 7), (10.6, .05 * v, 22)) * fades(t, .003, .15) * (1 + .20 * np.sin(2 * np.pi * 5.1 * t))


def tubes(n, d=1.6, v=1.):
    """a struck metal tube, soft mallet"""
    t = secs(d)
    return (_parts(t, hz(n), (1, 1, 2.6), (2.756, .21, 5.5), (5.404, .10, 10), (8.933, .04, 17)) + .10 * band(noise(d), 700, 3200) * np.exp(-t * 160)) * v * fades(t, .0015, .1)


def bell(n, d=1.8, v=1.):
    t, f = secs(d), hz(n)
    return (np.sin(2 * np.pi * f * t + .9 * np.exp(-t * 7) * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3.4) + .22 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 8)) * fades(t, .003, .1) * v


@functools.lru_cache(None)
def pluck(n, d=1.5, mute=.985, bright=2600):
    """plucked string: a burst of noise runs round a tuned delay. mute .97 = damped by the palm, .996 = rings like a nylon guitar"""
    p = SR / hz(n) - .5
    k, fr = int(p), p - int(p)
    x, a = np.zeros(int(d * SR)), np.zeros(k + 3)
    b = band(np.random.default_rng(int(n * 7)).standard_normal(k + 400), None, bright)[400:]
    x[:k] = b - b.mean()
    a[0], a[k], a[k + 1], a[k + 2] = 1, -mute * .5 * (1 - fr), -mute * .5, -mute * .5 * fr
    y = band(lfilter([1.], a, x), 70, None)
    return y / np.abs(y).max() * np.minimum(1, (d - secs(d)) / .1)


def pad(notes, d, cut=1500):
    """soft wide chord that swells and fades; stereo"""
    t, o = secs(d), np.zeros((int(d * SR), 2))
    for n in notes:
        for c, dt in ((0, -.06), (1, .06), (0, .03), (1, -.02)):
            ph = 2 * np.pi * hz(n + dt) * t + rng.uniform(0, 6)
            o[:, c] += np.sin(ph) + .45 * np.sin(2 * ph) + .20 * np.sin(3 * ph) + .10 * np.sin(4 * ph)
    return band(o, 140, cut) / len(notes) * (np.sin(np.pi * np.minimum(1, t / d)) ** .6)[:, None]


def strings(notes, d, cut=2100):
    """bowed chord"""
    t, o = secs(d), 0
    for n in notes:
        for dt in (-.07, 0, .06):
            ph = 2 * np.pi * hz(n + dt) * t + .05 * np.sin(2 * np.pi * 4.7 * t + rng.uniform(0, 6))
            o = o + sum(a * np.sin(k * ph + rng.uniform(0, 6)) for k, a in ((1, 1), (2, .45), (3, .26), (4, .12)))
    return band(o, 120, cut) / len(notes) * np.sin(np.pi * np.minimum(1, t / d)) ** .7


def bass(n, d=.9, v=1.):
    """round synthetic bass"""
    t, p = secs(d), 2 * np.pi * hz(n) * secs(d)
    return np.tanh(1.3 * (np.sin(p) + .22 * np.sin(2 * p) + .05 * np.sin(3 * p))) * np.exp(-t * 1.5) * fades(t, .012, .12) * v


def upright(n, d=.9, v=1.):
    """double bass: plucked string on a wooden body"""
    t = secs(d)
    f = hz(n) * (1 + .006 * np.exp(-t * 40))
    y = sum(a * np.sin(2 * np.pi * f * k * t + .3 * k) * np.exp(-t * (2.2 + 1.9 * k)) for k, a in enumerate((1., .55, .28, .16, .08), 1))
    return np.tanh(1.2 * (y + .22 * v * band(noise(d), 300, 1400) * np.exp(-t * 70))) * fades(t, .006, .06) * v


def kick(d=.34):
    t = secs(d)
    return np.sin(2 * np.pi * (44 * t + 42 * (1 - np.exp(-t * 34)) / 34)) * np.exp(-t * 9.5)


def brush(d=.22):
    t = secs(d)
    return band(noise(d), 2400, 11000) * np.minimum(1, t / .03) * np.exp(-t * 15)


def hat(d=.06):
    return band(noise(d), 6000, 13000) * np.exp(-secs(d) * 70)


def shaker(d=.07):
    t = secs(d)
    return band(noise(d), 5200, 11000) * np.exp(-t * 55) * np.minimum(1, t / .006)


def rim(d=.07):
    return _parts(secs(d), 820, (1, 1, 90), (2.085, .6, 90))


def snap(d=.14):
    t = secs(d)
    return (band(noise(d), 1400, 4200) * np.exp(-t * 60) + .5 * np.sin(2 * np.pi * 1750 * t) * np.exp(-t * 90)) * np.minimum(1, t / .001)


# ------------------------------------------------------------------ effects
def click(f=2400, d=.04):
    """switch, button, lock"""
    t = secs(d)
    return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.63 * t)) * np.exp(-t * 240) + .5 * noise(d) * np.exp(-t * 500)


def relay():
    return np.concatenate([click(1100), np.zeros(int(.03 * SR)), click(760)])


def latch():
    return np.concatenate([click(260, .085) * .7, click(180, .2)])


def key():
    """typewriter, one letter"""
    t, f = secs(.055), rng.uniform(1500, 2300)
    return band(noise(.055), 900, 7500) * np.exp(-t * 130) + .5 * np.sin(2 * np.pi * f * t) * np.exp(-t * 190) + .5 * np.sin(2 * np.pi * 240 * t) * np.exp(-t * 90)


def typing(s, t, text, level=.021, sound=key):
    """the sound of a typed panel row that begins at t"""
    step = min(1, 22 / len(text)) / CPS
    for k in range(0, len(text), 2):
        s.add(sound(), t + k * step + rng.normal(0, .006), level * rng.uniform(.6, 1.15), -.35 + .7 * k / len(text))


def thud(d=.34, f=74):
    """rubber stamp, a heavy thing put down"""
    t = secs(d)
    return np.sin(2 * np.pi * (f * t + 46 * (1 - np.exp(-t * 42)) / 42)) * np.exp(-t * 17) + .55 * band(noise(d), 250, 2600) * np.exp(-t * 60) + .25 * band(noise(d), 2500, 7000) * np.exp(-np.abs(t - .075) * 120) * (t > .06)


def knock(f=190, d=.25):
    """on wood"""
    t = secs(d)
    return np.sin(2 * np.pi * (f * t + 20 * (1 - np.exp(-t * 50)) / 50)) * np.exp(-t * 26) + .25 * band(noise(d), 300, 2000) * np.exp(-t * 90)


def clunk(f=120, d=.22):
    """a car door, a pump nozzle"""
    t = secs(d)
    return _parts(t, f, (1, 1, 26), (3.7, .5, 48)) + .4 * band(noise(d), 500, 3500) * np.exp(-t * 80)


def swish(d=.5, lo=300, hi=3200, late=False):
    """something passes: the usual sound for a cut, start it d / 2 before. late = swells up to its end"""
    t = secs(d)
    return band(noise(d), lo, hi) * (t / d) ** 2.2 * np.minimum(1, (d - t) / .04) if late else band(noise(d), lo, hi) * np.sin(np.pi * t / d) ** 2


def flip(d=.62):
    """a thumb runs along cards or folders"""
    t = secs(d)
    u = t / d
    return (band(noise(d), 700, 3800) * .8 + band(noise(d), 200, 700) * .5) * sum(np.exp(-((u - c) / .075) ** 2) for c in (.24, .40, .56, .72)) * np.sin(np.pi * u)


def paper(d=.5):
    t = secs(d)
    return band(noise(d), 1500, 7500) * np.interp(t, np.linspace(0, d, 14), rng.uniform(0, 1, 14)) ** 2 * np.sin(np.pi * t / d)


def tearing(d=.55):
    t = secs(d)
    return band(noise(d), 900, 7500) * np.interp(t, np.linspace(0, d, 70), rng.uniform(.25, 1, 70)) * np.sin(np.pi * np.minimum(1, t / d * 1.05)) ** 1.3


def pen(d=.8):
    """writing"""
    t = secs(d)
    return band(noise(d), 1500, 5200) * np.sin(np.pi * np.minimum(1, t / d * 1.1)) ** .6 * (.75 + .25 * np.sin(2 * np.pi * 31 * t))


def drawer(d=1.15):
    """steel on rollers"""
    t = secs(d)
    u = t / d
    return (band(noise(d), 90, 520) * 1.1 + .35 * band(noise(d), 900, 3000) * (.5 + .5 * np.sin(2 * np.pi * 31 * t * (1 - .3 * u)))) * np.sin(np.pi * np.minimum(1, u * 1.05) ** .7) ** 1.3


def printer(d=.5):
    t = secs(d)
    on = np.sin(2 * np.pi * 58 * t) > 0
    return (band(noise(d), 1400, 5200) * (.35 + .65 * on) + .22 * np.sin(2 * np.pi * 410 * t) * on) * fades(t, .01, .02)


def motor(d=.9):
    t = secs(d)
    ph = 2 * np.pi * np.cumsum(95 + 55 * np.sin(np.pi * t / d)) / SR
    return band(np.sign(np.sin(ph)) * .4 + .5 * noise(d) * (.5 + .5 * np.sin(ph * 2)), 180, 2200) * np.sin(np.pi * t / d) ** .4


def metal(f=300, d=.8):
    """a struck sheet or rod"""
    t = secs(d)
    return .6 * _parts(t, f, (1, .8, 8), (2.32, .5, 11), (3.87, .4, 15), (5.9, .25, 22), (8.3, .15, 30)) + .5 * band(noise(d), 500, 4200) * np.exp(-t * 80)


def scrape(d=.6, tones=(740, 1310, 2140)):
    """metal slides on metal"""
    t, n = secs(d), noise(d)
    return (.35 * band(n, 500, 4200) + sum(band(n, f * .985, f * 1.015) * 2.2 for f in tones)) * np.sin(np.pi * np.minimum(1, t / d)) ** .7 * (1 + .4 * np.sin(2 * np.pi * 31 * t))


def coin(f=3300, d=.55):
    t = secs(d)
    return _parts(t, f, (1, 1, 9), (1.47, .7, 14), (2.09, .5, 19), (2.76, .35, 24)) + .5 * band(noise(d), 3000, 9000) * np.exp(-t * 160)


def clink(f=1480, d=.8):
    """glass"""
    return _parts(secs(d), f, (1, .7, 10), (1.75, 1, 13), (2.784, .5, 16), (3.858, .3, 19))


def ting(f=1870, d=3.):
    """the bell on a counter"""
    t = secs(d)
    return _parts(t, f, (1, 1, 1.7), (1.006, .5, 1.9), (2.42, .5, 3.6), (4.15, .25, 7)) * fades(t, .001, .3)


def pills(d=.11, n=9, lo=1500, hi=6500):
    """small hard things in a box; n = how many"""
    y = np.zeros(int((d + .06) * SR))
    t = secs(.05)
    for _ in range(n):
        x = np.sin(2 * np.pi * rng.uniform(lo, hi) * t + rng.uniform(0, 6)) * np.exp(-t * rng.uniform(140, 380)) + .5 * rng.standard_normal(len(t)) * np.exp(-t * 420)
        i = int(rng.beta(1.5, 2.2) * d * SR)
        y[i:i + len(x)] += x[:len(y) - i] * rng.uniform(.25, 1)
    return band(y, 900, 9000)


def crack(d=.5):
    """ice, plaster"""
    y, t = np.zeros(int((d + .1) * SR)), secs(.06)
    for _ in range(11):
        x = (np.sin(2 * np.pi * rng.uniform(1600, 5200) * t) * .7 + rng.standard_normal(len(t)) * .6) * np.exp(-t * rng.uniform(90, 320))
        i = int(rng.beta(.9, 2.4) * d * SR)
        y[i:i + len(x)] += x[:len(y) - i] * rng.uniform(.2, 1)
    return band(y, 700, 9000)


def drip(f=620, d=.22):
    t = secs(d)
    return np.sin(2 * np.pi * (f * t + 900 * t * t)) * np.exp(-t * 26) * np.minimum(1, t / .002)


def flow(d=1.):
    """a liquid in a hose"""
    t = secs(d)
    return band(noise(d), 260, 1500) * (.75 + .25 * np.sin(2 * np.pi * 7 * t + 2 * np.sin(2 * np.pi * 1.7 * t))) * fades(t, .15, .12)


def spray(d=1.1):
    t = secs(d)
    return (band(noise(d), 2200, 9500) * .9 + band(noise(d), 500, 2000) * .45) * (np.exp(-t * 3.6) + .25 * np.exp(-t * 1.6)) * fades(t, .012, .2)


def wind(d=3.):
    t = secs(d)
    return band(noise(d), 240, 820) * (.6 + .4 * np.sin(2 * np.pi * .33 * t + 1)) * fades(t, .5, .5)


def hum(d=3., f=118):
    """a transformer, a lamp"""
    t = secs(d)
    return (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t) + .15 * np.sin(10 * np.pi * f * t)) * (.6 + .4 * np.sin(2 * np.pi * .52 * t + .6)) * fades(t, .2, .3)


def buzz(d=.42):
    """refused"""
    t = secs(d)
    return (_parts(t, 158, (1, 1, 0), (2, .5, 0), (3, .25, 0)) + .18 * band(noise(d), 200, 900)) * fades(t, .02, .05)


def beep(f=1040, d=.10):
    t = secs(d)
    return (np.sin(2 * np.pi * f * t) + .22 * np.sin(4 * np.pi * f * t)) * fades(t, .005, .04)


def sweep(d=.6, a=180, b=900, k=1.):
    """a tone that climbs or falls"""
    t = secs(d)
    p = 2 * np.pi * np.cumsum(a * (b / a) ** ((t / d) ** k)) / SR
    return (np.sin(p) + .35 * np.sin(2 * p) + .18 * np.sin(3 * p)) * fades(t, .03, .05)


def shimmer(d=1.6, n=84):
    """something turns out well"""
    t = secs(d)
    return sum(np.sin(2 * np.pi * hz(n + q) * t + k) * np.exp(-t * (2.2 + k * .5)) * np.minimum(1, t / (.01 + .05 * k)) for k, q in enumerate((0, 4, 7, 12, 16))) / 3


def boom(d=1.6, f=38):
    """deep hit for the one big moment"""
    t = secs(d)
    return (np.sin(2 * np.pi * (f * t + 40 * (1 - np.exp(-t * 14)) / 14)) * np.exp(-t * 3.2) + .3 * band(noise(d), 40, 240) * np.exp(-t * 8)) * np.minimum(1, (d - t) / .1)


def rumble(d=2.):
    t = secs(d)
    return (np.sign(np.sin(2 * np.pi * 31 * t + .6 * np.sin(2 * np.pi * 3 * t))) * .35 + np.sin(2 * np.pi * 62 * t)) * np.sin(np.pi * np.minimum(1, t / d)) ** .8 + .5 * band(noise(d), 50, 260) * np.sin(np.pi * t / d)


# ------------------------------------------------------------------ the mix
def limit(x, c=.71):
    n = int(.004 * SR)
    g = np.minimum(1, c / np.maximum(maximum_filter1d(np.abs(x).max(1), 2 * n + 1), 1e-9))
    return x * uniform_filter1d(g, n)[:, None]


def loudness(file):
    """-> LUFS, true peak (dB)"""
    o = subprocess.run(["ffmpeg", "-nostats", "-i", file, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1])


def speaking(v):
    """where someone speaks: soft curve 0..1, and a mask of the clear parts"""
    env = np.sqrt(uniform_filter1d(v ** 2, int(.03 * SR)) + 1e-9)
    return env, uniform_filter1d(maximum_filter1d((env > .012).astype(float), int(.30 * SR)), int(.22 * SR)), env > .02


def level(x, on):
    return 20 * np.log10(np.sqrt((x[on] ** 2).mean()) + 1e-9)


def mix():
    """voice + music + effects -> frames/audio/mix.wav at -14 LUFS"""
    m, f = load("music"), film()
    opt = lambda k, d: getattr(m, k, d)
    M, S = Track(), Track()
    m.music(M)
    opt("effects", lambda s: None)(S)
    M, n = verb(M.x, *opt("ROOM", (1.9, .22)), 260, 2), len(M.x)
    room = band(noise(END + .1)[:n], 60, 420) * .0024
    S = verb(S.x + np.stack([room, np.roll(room, 777)], 1), .8, .14, 350, 3)

    # the voice: a light clean-up, loud words a little softer, quiet breaths between two thoughts
    v, _ = sf.read(path("frames/audio/voice.wav"))
    v = band(np.pad(v, (0, max(0, n - len(v))))[:n], 70, None)
    v = v + .10 * band(v, 2800, 7000) + .08 * band(v, 120, 260)
    env, _, _ = speaking(v)
    ref = np.percentile(env[env > .01], 80)
    v = v * uniform_filter1d(np.where(env > .004, np.minimum(1, (ref / np.maximum(env, 1e-6)) ** .28), 1), int(.02 * SR))
    v /= np.abs(v).max()
    L = list(T.lines.items())
    for k in opt("BREATHS", [b for (_, p), (b, q) in zip(L, L[1:]) if q[0] - p[1] >= .30]):
        t, i = secs(.26), int((T.start(k) - .29) * SR)
        v[i:i + len(t)] += band(noise(.26), 700, 4200) * np.sin(np.pi * t / .26) ** 1.6 * (.7 + .3 * t / .26) * .012
    V = verb(np.stack([v, v], 1) * .80, .28, .035, 500, 5)

    education = f.lane == "education"
    above, duck = opt("ABOVE", 12 if education else 11), opt("DUCK", 8 if education else 9)
    _, act, on = speaking(v)
    M = M * 10 ** ((level(V, on) - level(M, on) - (above - duck)) / 20) * (1 - act * (1 - 10 ** (-duck / 20)))[:, None]
    S = S * (1 - act * .35)[:, None]
    for x in (M, S):
        x[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))[:, None]
    gap, rest = level(V, on) - level(M, on), level(V, on) - level(M + S, on)
    out, g = path("frames/audio/mix.wav"), 1.
    for _ in range(8):
        sf.write(out, limit((V + M + S) * g), SR, subtype="PCM_24")
        I, peak = loudness(out)
        if abs(I + 14) < .15:
            break
        g *= 10 ** ((-14 - I) / 20)
    for k, x in (("voice_clean", V), ("music", M), ("effects", S)):
        sf.write(path("frames/audio", k + ".wav"), np.clip(x, -1, 1), SR)
    print(f"{I:.1f} LUFS, true peak {peak:.1f} dB, voice above music {gap:.1f} dB, above music and effects {rest:.1f} dB")
    for k, x in (("voice", V), ("music", M), ("effects", S)):
        print(f"{k:8}" + " ".join(f"{level(x[i * SR:(i + 1) * SR], slice(None)):4.0f}" for i in range(n // SR)))
    return 0
