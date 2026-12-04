# Gera os WebP do site a partir dos renders finais (composição sobre verde profundo).
import subprocess, sys, os
from PIL import Image
PY = '../bvenv/bin/python'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/img/')
def comp(src, dst, c):
    subprocess.run([PY, 'compose.py', src, dst, c], check=True)
comp('F_desk_geral.png', 'C_desk_geral.png', '0.62,0.5')
comp('F_mob_geral.png', 'C_mob_geral.png', '0.6,0.55')
comp('F_desk_unha.png', 'C_desk_unha.png', '0.62,0.45')
comp('F_mob_unha.png', 'C_mob_unha.png', '0.5,0.3')
def save(im, name, widths, q=90):
    for w in widths:
        h = round(im.height * w / im.width)
        r = im if w == im.width else im.resize((w, h), Image.LANCZOS)
        p = OUT + f'{name}-{w}.webp'
        r.save(p, 'WEBP', quality=q, method=6)
        r.save(p[:-5] + '.avif', 'AVIF', quality=72, speed=4)
        print(p, r.size)
dg = Image.open('C_desk_geral.png').convert('RGB')
save(dg, 'cena-geral', [1200, 1600, 2400])
save(Image.open('C_desk_unha.png').convert('RGB'), 'cena-unha', [1200, 1600, 2400])
mg = Image.open('C_mob_geral.png').convert('RGB')
save(mg, 'cena-geral-m', [720, 1080])
save(Image.open('C_mob_unha.png').convert('RGB'), 'cena-unha-m', [720, 1080])
# abertura: 4:5 do render geral (desktop) e 4:3 do render vertical (celular)
nx = float(sys.argv[1]) if len(sys.argv) > 1 else 0.6187
x0 = int(min(max(nx * 2400 - 560, 0), 2400 - 1080))
save(dg.crop((x0, 0, x0 + 1080, 1350)), 'abertura', [600, 900, 1080], q=90)
ny = float(sys.argv[2]) if len(sys.argv) > 2 else 0.6268
y0 = int(min(max(ny * 1920 - 380, 0), 1920 - 810))
save(mg.crop((0, y0, 1080, y0 + 810)), 'abertura-m', [720, 1080], q=90)
# imagem de compartilhamento (1200x630) a partir da vista geral
sh = dg.crop((0, 0, 2400, 1260)).resize((1200, 630), Image.LANCZOS)
sh.save(OUT + 'share.jpg', 'JPEG', quality=84, optimize=True, progressive=True)
print('share.jpg')
