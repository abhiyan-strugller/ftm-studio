"""Two photographs: one cent on a desk, and the same desk under a heap of them."""
from engine.blender import *


def face(c):
    """the relief of an invented coin: white is high"""
    for r, w in ((.475, .030), (.400, .008)):
        c.arc(500, 500, r * 1000, 0, 7)
        c.set_line_width(w * 1000)
        rgba(c, (1, 1, 1))
        c.stroke()
    center(c, "1", 500, 672, "serif", 560, (1, 1, 1))
    center(c, "ONE CENT", 500, 800, "sb", 86, (1, 1, 1))


def desk():
    world("interior", .30, .22, tint=(1, .86, .70))
    slab(wood(0), 1.2, -.5, .9)
    area((-.45, .25, .42), (0, 0, 0), (.22, .30), 9, (1, .80, .56))
    area((.40, -.10, .30), (0, 0, .01), (.10, .40), 1.6, (.62, .78, 1))
    area((-.10, -.60, .30), (0, 0, .01), (.50, .34), 5, (1, .90, .78))      # metal shows what is behind the camera: a big soft light
    return printed("cent", 1000, 1000, face, (0, 0, 0))


@shot(exposure=.1, time=60)
def A():
    img = desk()
    coin(img, "c", (0, 0, .0123), (rad(84), 0, rad(-14)))
    crumbs(160, ((-.12, .12), (-.10, .30)), dust())
    camera((.012, -.210, .052), (0, 0, .0085), 78, 4.)
    bokeh(16, (1.4, 2.6), (-.14, .14), (.06, .20), 4, [(1, .62, .28), (1, .74, .44)], (2, 7), (.006, .011))
    point("coin", (0, -.001, .0235))


@shot(exposure=.1, time=75)
def B():
    img, q = desk(), random.Random(8)
    for x, y, n in [(0, 0, 30)] + [(.0285 * (i % 7 - 3) + q.uniform(-.002, .002), .030 * (1 + i // 7) + q.uniform(-.002, .002), q.randint(14, 46)) for i in range(28)] + [(-.036, -.006, 11), (.037, -.010, 7)]:
        for k in range(n):
            coin(img, "c", (x + q.gauss(0, .0005), y + q.gauss(0, .0005), .00105 + k * .00212), (0, 0, q.uniform(0, 6.3)))
    for x, y in ((-.019, -.032), (.014, -.045), (.045, -.036), (-.050, -.040)):
        coin(img, "c", (x, y, .0011), (0, 0, q.uniform(0, 6.3)))
    camera((.030, -.330, .150), (0, .020, .030), 62, 5.6, focus=(0, 0, .05))
    point("top", (0, -.008, .0640))
