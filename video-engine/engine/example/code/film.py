"""How it looks: warm brass light, cream letters on brown boxes, a spoken word in copper; the cut is a flash that runs over the coins."""
from engine.film import *

LANE = "news"
CREAM, COPPER, BROWN = (.98, .94, .86), (.95, .56, .30), (.13, .075, .045)
STYLE = dict(text=CREAM, ink=BROWN, mark=COPPER, box=(*BROWN, .88), paper=(*CREAM, .95), radius=23)
GRADE = dict(contrast=.30, shadows=(.012, .004, -.002), mids=(.010, .002, -.008))

CUTS = [("A", 0), ("B", T.word("l1", "On") - .14), ("A2", END - 1.5)]
CUT_FRAMES = 6
STILL = dict(A2="A")                                 # the first picture again, so that the film runs in a loop
CAM = dict(A=cam((1.06, 1.16), par=(16, -6), roll=.5, at=(.5, .56)), B=cam((1.14, 1.03), par=(-22, 10), slide=14, at=(.5, .50)))
CAM["A2"] = back(CAM["A"])

DAY, SUM = T.word("l1", "30"), T.word("l1", "$5")
SOURCES = [(0, "Calculation: 1 cent doubled every day, day 1 to day 30")]
TAGS = [("A", "coin", T.word("l1", "one"), CUTS[1][1] - .12, "Day 1", 210, -150, COPPER)]
PANELS = [P(CUTS[1][1], CUTS[2][1], R("DAY 30", 58, at=DAY, col=COPPER, font="sb"), R("$5,368,709", 128, at=SUM, kind="count"))]


def row_count(c, r, x, y, h, t, a):
    """digits that roll until the sum stands still"""
    u = rise(t, r.at, r.at + .7)
    if t >= r.at:
        center(c, f"${int(5368709 * u ** 3):,}", x, y + h * .76, "xb", r.size, CREAM, a * ease((t - r.at) / .2))


def transition(old, new, p, v):
    edge = big(np.clip((SX + SY * .35) / 260 - 6.4 + p * 8.4, 0, 1))
    return (old * (1 - edge) + new * edge) * (1 + 1.1 * edge * (1 - edge) * np.array(COPPER, np.float32))


def effects(im, v):
    return motes(breathe(im, v.t), v.t, .16, (1, .86, .66))
