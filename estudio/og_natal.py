"""Gera docs/img/compartilhar-natal.png (1200x630, prévia de link do /natal.html).

Uso (na raiz do repositório):  python3 estudio/og_natal.py
Depois: commit de docs/img/compartilhar-natal.png e, no docs/natal.html, trocar
compartilhar.png por compartilhar-natal.png nas 3 tags (og:image, og:image:secure_url,
twitter:image) e o texto de og:image:alt (ver estudio/MELHORIAS.md, item 11).
Paleta fixa e fonte Outfit (baixada do google/fonts se não existir em /tmp).
"""
import os, urllib.request
from PIL import Image, ImageDraw, ImageFont

FONTE = '/tmp/Outfit.ttf'
if not os.path.exists(FONTE):
    urllib.request.urlretrieve('https://raw.githubusercontent.com/google/fonts/main/ofl/outfit/Outfit%5Bwght%5D.ttf', FONTE)

W, H = 1200, 630
VIO = (0x5B, 0x2E, 0xFF); ESC = (0x1A, 0x0B, 0x5C); LIM = (0xC6, 0xF4, 0x32); BR = (255, 255, 255)

def fonte(tam, peso):
    f = ImageFont.truetype(FONTE, tam); f.set_variation_by_name(peso); return f

im = Image.new('RGB', (W, H), VIO); d = ImageDraw.Draw(im)
# círculo com o mascote de gorro (mesma composição da compartilhar.png)
cx, cy, r = 320, 315, 262
m = Image.open('docs/img/mascote-natal.png').convert('RGB').resize((2 * r, 2 * r), Image.LANCZOS)
mask = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
im.paste(m, (cx - r, cy - r), mask)
d.ellipse((cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4), outline=LIM, width=6)
x = 640
f = fonte(30, 'ExtraBold'); t = 'ESPECIAL DE NATAL'
tw = d.textlength(t, font=f)
d.rounded_rectangle((x, 118, x + tw + 44, 168), radius=25, fill=LIM)
d.text((x + 22, 143), t, font=f, fill=ESC, anchor='lm')
f = fonte(84, 'ExtraBold')
d.text((x, 190), 'Presentes', font=f, fill=BR)
d.text((x, 282), 'de Natal', font=f, fill=LIM)
d.text((x, 402), 'conferidos por um pai', font=fonte(40, 'Bold'), fill=BR)
f = fonte(30, 'SemiBold')
d.text((x, 466), 'Mãe, pai, criança e', font=f, fill=BR)
d.text((x, 504), 'amigo secreto até R$ 50', font=f, fill=BR)
im.save('docs/img/compartilhar-natal.png', optimize=True)
print('ok docs/img/compartilhar-natal.png', os.path.getsize('docs/img/compartilhar-natal.png'), 'bytes')
