"""Slow camera move through a still, using its depth map (near things move more).
from move import frame;  frame(img_bgr, depth_gray, t)  t runs 0..1, returns a 1080x1920 frame."""
import cv2, numpy as np
W, H = 1080, 1920

def frame(img, depth, t, push=0.07, side=18.0):
    big = cv2.resize(img, (W, H), interpolation=cv2.INTER_LANCZOS4)
    d = cv2.GaussianBlur(cv2.resize(depth, (W, H)), (0, 0), 9).astype(np.float32) / 255.0
    e = t * t * (3 - 2 * t)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    zoom = 1.0 + 0.04 + push * e * (0.5 + d)
    mx = W / 2 + (x - W / 2) / zoom + side * (e - 0.5) * (d - 0.5) * 2
    my = H / 2 + (y - H / 2) / zoom
    return cv2.remap(big, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
