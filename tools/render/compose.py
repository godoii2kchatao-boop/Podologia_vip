# Compõe o render RGBA (sombra via shadow catcher) sobre um fundo verde profundo com luz suave.
import sys, numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
cx, cy = (float(v) for v in (sys.argv[3] if len(sys.argv) > 3 else '0.62,0.45').split(','))
im = np.asarray(Image.open(src)).astype(np.float64)
im = im / (65535.0 if im.max() > 255 else 255.0)
h, w = im.shape[:2]
rgb, a = im[..., :3], im[..., 3:4]
def lin(c): c = np.asarray(c) / 255; return np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
def srgb(c): return np.where(c > 0.0031308, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055, 12.92 * c)
dark, light = lin([10, 34, 27]), lin([30, 78, 63])
yy, xx = np.mgrid[0:h, 0:w]
s = max(w, h)
d = np.sqrt(((xx - cx * w) / s) ** 2 + ((yy - cy * h) / s) ** 2)
t = np.clip(1 - d / 0.85, 0, 1) ** 1.8
bg = dark + (light - dark) * t[..., None]
# o PNG do Blender vem em sRGB (já com AgX); a mistura é feita em linear
rl = lin(np.clip(rgb, 0, 1) * 255)
# PNG com alfa do Blender não é pré-multiplicado
outl = bg * (1 - a) + rl * a
o = srgb(outl)
# grão fino para evitar faixas no gradiente
o = o + (np.random.default_rng(1).random(o.shape) - 0.5) / 255
Image.fromarray((np.clip(o, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out)
