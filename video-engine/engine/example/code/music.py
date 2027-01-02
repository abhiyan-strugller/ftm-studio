"""A small music box in A minor that turns to C major with the sum; one coin for the cent, a pour of them for the heap."""
from engine.sound import *

song = Bars(100)


def music(m):
    for i, t in song:
        name = ("Am9", "Fmaj7", "C", "C")[i % 4]
        m.add(upright(root(name, 33), song.beat * 2.4), t, .13)
        m.add(upright(root(name, 33) + 7, song.beat * 1.4), t + 2.5 * song.beat, .08)
        for k, n in enumerate(chord(name, 69) * 2):
            m.add(celesta(n + 12 * (k > 3), 1.2, .8), t + k * song.beat / 2, .032, -.5 + .14 * k)
            m.add(shaker(), t + k * song.beat / 2, .012 if k % 2 else .006, .4)


def effects(s):
    s.add(coin(), T.word("l1", "one"), .07)
    for name, t in cuts():
        s.add(swish(.6), t - .30, .09)
        s.add(pills(1.1, 60, 2200, 7800), t - .05, .07)
    s.add(shimmer(), T.word("l1", "$5"), .035)
