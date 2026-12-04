# Shadow tint, edge fade, crop, export WebP (alpha, or flattened on a colour).
import argparse, numpy as np, sys
from PIL import Image
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edgefade import fade
ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('widths')
ap.add_argument('--flat'); ap.add_argument('--crop'); ap.add_argument('--region', default='0,0,1,1')
ap.add_argument('--nofade', action='store_true'); ap.add_argument('--q', type=int, default=82)
A = ap.parse_args()
a = np.asarray(Image.open(A.src)).astype(np.float32)
a /= 65535.0 if a.max() > 255 else 255.0
rgb, al = a[..., :3], a[..., 3:4]
col = rgb / np.maximum(al, 1e-4)
lum = col.max(-1, keepdims=True)
w = np.clip((lum - 0.10) / 0.25, 0, 1); w = w*w*(3-2*w)
warm = np.array([0.24, 0.19, 0.14], np.float32)
col = warm*(1-w) + col*w
al = al*(0.9 + 0.1*w)
o = np.concatenate([np.clip(col, 0, 1), np.clip(al, 0, 1)], -1)
img = Image.fromarray((o*255 + 0.5).astype(np.uint8), 'RGBA')
if not A.nofade:
    img = fade(img, tuple(float(x) for x in A.region.split(',')))
if A.crop:
    c = [float(x) for x in A.crop.split(',')]; W, H = img.size
    img = img.crop((round(c[0]*W), round(c[1]*H), round(c[2]*W), round(c[3]*H)))
if A.flat:
    img = Image.alpha_composite(Image.new('RGBA', img.size, A.flat), img).convert('RGB')
for wd in [int(x) for x in A.widths.split(',')]:
    h = round(img.size[1] * wd / img.size[0])
    r = img.resize((wd, h), Image.LANCZOS) if wd != img.size[0] else img
    p = f'{A.out}-{wd}.webp'
    r.save(p, 'WEBP', quality=A.q, method=6, alpha_quality=90)
    print(p, r.size)
