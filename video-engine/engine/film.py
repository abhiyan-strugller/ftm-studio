"""Everything code/film.py of an episode needs: from engine.film import *"""
import math                                          # noqa: F401

import cairocffi as cairo                            # noqa: F401
import cv2                                           # noqa: F401
import numpy as np                                   # noqa: F401

from .draw import P, R, center, clamp, ease, fit, font, lerp, mask, pill, put, rgba, rise, rr, smooth, smoother, surface, pixels, track, tw      # noqa: F401
from .episode import FPS, H, W, Timeline             # noqa: F401
from .picture import SX, SY, XX, YY, back, big, breathe, cam, clouds, fade, fog, motes, snow, sweep, zoomed      # noqa: F401

T = Timeline()                                       # T.word("l2", "fifth"), T.start("l2"), T.stop("l2"), T.mid("l1", "l2"), T.end
END = T.end
