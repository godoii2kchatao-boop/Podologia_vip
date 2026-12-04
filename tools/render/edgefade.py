# Soft alpha fade near the edges of the FULL frame, applied to a frame or to a region of it.
import sys, numpy as np
from PIL import Image
def fade(img, region=(0,0,1,1), m=0.07):
    a = np.asarray(img).astype(np.float32)
    H, W = a.shape[:2]
    x0, y0, x1, y1 = region
    xs = x0 + (np.arange(W) + 0.5) / W * (x1 - x0)
    ys = y0 + (np.arange(H) + 0.5) / H * (y1 - y0)
    def ramp(t): t = np.clip(t / m, 0, 1); return t*t*(3-2*t)
    fx = ramp(np.minimum(xs, 1 - xs)); fy = ramp(np.minimum(ys, 1 - ys))
    a[..., 3] *= fy[:, None] * fx[None, :]
    return Image.fromarray(a.astype(np.uint8), 'RGBA')
