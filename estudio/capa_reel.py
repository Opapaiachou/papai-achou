#!/usr/bin/env python3
"""Capa de Reel/TikTok com TEXTO GRANDE (produto + preço), no padrão da marca (MELHORIAS P0 17/22).

Nunca mais a mesma foto de gorro sem informação: a capa traz o Papai (quadro de uma cena de midia/cenas),
uma pílula com o tema, o título e o PREÇO gigante em limão, dentro do recorte 4:5 do perfil (y 285 a 1635).

Uso:
  python estudio/capa_reel.py midia/posts/capas/13-12_como_escolhe_v2.jpg \
     --cena cozinha_frigideira_66f542f3 --seg 2 \
     --tema "SEM CILADA" --titulo "Câmera de segurança" --preco "R$ 119,90" --de "R$ 279,90"
Saída: JPG 1080x1920. No Metricool: videoThumbnailUrl (raw.githubusercontent.com); no Business Suite/TikTok
Studio: "Editar capa > Enviar imagem". Testado em 12/12.
"""
import argparse
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marca_png as mp  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

RAIZ = mp.RAIZ


def caber(d, texto, peso, tam, larg):
    while tam > 40:
        f = mp.fonte(peso, tam)
        if d.textbbox((0, 0), texto, font=f)[2] <= larg:
            return f
        tam -= 4
    return mp.fonte(peso, tam)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("saida")
    ap.add_argument("--cena", required=True)
    ap.add_argument("--seg", type=float, default=2)
    ap.add_argument("--tema", default="O PAPAI ACHOU")
    ap.add_argument("--titulo", required=True)
    ap.add_argument("--preco", required=True)
    ap.add_argument("--de", default="")
    a = ap.parse_args()

    tmp = tempfile.mkdtemp()
    q = os.path.join(tmp, "q.png")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(a.seg), "-i",
                    os.path.join(RAIZ, "midia", "cenas", a.cena + ".mp4"), "-frames:v", "1",
                    "-vf", "crop=540:960:90:162,scale=1080:1920:flags=lanczos", q], check=True)
    im = Image.open(q).convert("RGBA")
    # degradê violeta -> violeta escuro na metade de baixo (o rosto fica livre em cima)
    grad = Image.new("RGBA", im.size, (0, 0, 0, 0))
    g = ImageDraw.Draw(grad)
    for y in range(820, 1920):
        k = min(1, (y - 820) / 420)
        r = int(91 + (26 - 91) * (y - 820) / 1100)
        gg = int(46 + (11 - 46) * (y - 820) / 1100)
        b = int(255 + (92 - 255) * (y - 820) / 1100)
        g.line([(0, y), (1080, y)], fill=(r, gg, b, int(235 * k)))
    im.alpha_composite(grad)
    d = ImageDraw.Draw(im)
    # logo
    d.text((70, 1040), "papai ", font=mp.fonte(900, 58), fill=mp.BRANCO)
    w = d.textbbox((70, 1040), "papai ", font=mp.fonte(900, 58))[2]
    d.text((w, 1040), "achou", font=mp.fonte(900, 58), fill=mp.LIMAO)
    # pílula do tema
    ft = mp.fonte(900, 54)
    tb = d.textbbox((0, 0), a.tema, font=ft)
    y = 1130
    d.rounded_rectangle([70, y, 70 + tb[2] + 60, y + tb[3] + 36], 40, fill=mp.LIMAO)
    d.text((100, y + 14), a.tema, font=ft, fill=mp.ESCURO)
    # título (até 2 linhas)
    y += tb[3] + 66
    fti = caber(d, a.titulo, 900, 104, 940)
    d.text((70, y), a.titulo, font=fti, fill=mp.BRANCO, stroke_width=4, stroke_fill=mp.ESCURO)
    y += d.textbbox((0, 0), a.titulo, font=fti)[3] + 24
    if a.de:
        fde = mp.fonte(800, 56)
        t = "de " + a.de
        bb = d.textbbox((70, y), t, font=fde)
        d.text((70, y), t, font=fde, fill=mp.LILAS)
        d.line([(bb[0] + 70, (bb[1] + bb[3]) // 2 + 4), (bb[2], (bb[1] + bb[3]) // 2 + 4)], fill=mp.LIMAO, width=7)
        y = bb[3] + 10
    fp = caber(d, a.preco, 900, 220, 940)
    d.text((64, y), a.preco, font=fp, fill=mp.LIMAO, stroke_width=6, stroke_fill=mp.ESCURO)
    d.text((70, 1760), "@opapaiachou · opapaiachou.com.br", font=mp.fonte(800, 44), fill=mp.LILAS)
    os.makedirs(os.path.dirname(os.path.abspath(a.saida)), exist_ok=True)
    im.convert("RGB").save(a.saida, quality=92)
    print("capa:", a.saida)


if __name__ == "__main__":
    main()
