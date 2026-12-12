#!/usr/bin/env python3
"""Peças gráficas do Papai Achou em PNG (paleta fixa), usadas pelo pós e pela capa.

- fonte(peso, tamanho): Outfit (800/900) baixada pelo npm na 1ª vez (estudio/mg/fontes), com Inter/DejaVu de reserva.
- grafico_preco(chave, ...): cartão lilás com o histórico de preço do dados/monitor_precos.json (robô do Papai).
- selo(texto, tipo): carimbo "APROVADO" (limão) ou "CILADA" (violeta escuro), para o pop-in no pós.
Paleta: violeta #5B2EFF, violeta escuro #1A0B5C, limão #C6F432, lilás #F4F1FF, branco. Nenhuma outra cor.
"""
import glob
import json
import os
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, ".."))
FONTES = os.path.join(AQUI, "mg", "fontes")
VIOLETA, ESCURO, LIMAO, LILAS, BRANCO = "#5B2EFF", "#1A0B5C", "#C6F432", "#F4F1FF", "#FFFFFF"


def _baixar_outfit():
    if glob.glob(os.path.join(FONTES, "outfit-latin-900-normal.woff2")):
        return
    os.makedirs(FONTES, exist_ok=True)
    tmp = os.path.join(AQUI, "mg", "_npm_outfit")
    os.makedirs(tmp, exist_ok=True)
    try:
        subprocess.run(["npm", "pack", "@fontsource/outfit"], cwd=tmp, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for tgz in glob.glob(os.path.join(tmp, "*.tgz")):
            subprocess.run(["tar", "xzf", tgz, "-C", tmp], check=True)
        for p in ("800", "900", "600"):
            for f in glob.glob(os.path.join(tmp, "package", "files", f"outfit-latin-{p}-normal.woff2")):
                shutil.copy(f, FONTES)
    except Exception as e:  # sem rede: usa a reserva
        print("outfit indisponível:", e)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def fonte(peso=900, tam=60):
    _baixar_outfit()
    cands = [os.path.join(FONTES, f"outfit-latin-{peso}-normal.woff2"),
             "/usr/share/fonts/opentype/inter/Inter-Black.otf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, tam)
    return ImageFont.load_default()


def brl(v):
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def historico(chave):
    m = json.load(open(os.path.join(RAIZ, "dados", "monitor_precos.json")))
    if chave not in m:
        raise SystemExit(f"{chave} não está em dados/monitor_precos.json")
    p = m[chave]["p"]
    datas = sorted(p)
    return datas, [p[d] for d in datas]


def grafico_preco(chave, destino, loja="", conferido="", w=960, h=700):
    """Cartão lilás arredondado: título, linha do preço por dia (violeta), último ponto em limão com o valor."""
    datas, vals = historico(chave)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 44, fill=LILAS, outline=ESCURO, width=6)
    d.text((48, 36), "HISTÓRICO DO PREÇO", font=fonte(900, 50), fill=VIOLETA)
    sub = f"{loja} · {len(datas)} dias no robô do Papai" if loja else f"{len(datas)} dias no robô do Papai"
    d.text((48, 100), sub, font=fonte(600, 34), fill=ESCURO)
    # área do gráfico
    x0, x1, y0, y1 = 70, w - 200, 200, h - 150
    lo, hi = min(vals), max(vals)
    pad = (hi - lo) * 0.15 or hi * 0.1
    lo, hi = lo - pad, hi + pad
    n = len(vals)
    pts = [(x0 + (x1 - x0) * i / max(n - 1, 1), y1 - (y1 - y0) * (v - lo) / (hi - lo)) for i, v in enumerate(vals)]
    # degraus (preço vale o dia inteiro)
    deg = []
    for i, (x, y) in enumerate(pts):
        if i:
            deg.append((x, pts[i - 1][1]))
        deg.append((x, y))
    area = deg + [(pts[-1][0], y1), (x0, y1)]
    camada = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(camada).polygon(area, fill=(91, 46, 255, 60))
    im.alpha_composite(camada)
    d = ImageDraw.Draw(im)
    d.line([(x0, y1), (x1, y1)], fill=ESCURO, width=3)
    d.line(deg, fill=VIOLETA, width=10, joint="curve")
    # maior preço (o "de" real) marcado em violeta escuro
    imax = max(range(n), key=lambda i: vals[i])
    xm, ym = pts[imax]
    d.ellipse([xm - 12, ym - 12, xm + 12, ym + 12], fill=ESCURO)
    d.text((min(xm, x1 - 220), ym - 62), brl(vals[imax]), font=fonte(800, 38), fill=ESCURO)
    # preço do 1º dia, quando o "de" subiu depois (sinal de desconto maquiado)
    if vals[0] < vals[imax] and imax > 0:
        x_, y_ = pts[0]
        d.ellipse([x_ - 10, y_ - 10, x_ + 10, y_ + 10], fill=ESCURO)
        d.text((x_ + 4, y_ + 14), brl(vals[0]), font=fonte(800, 34), fill=ESCURO)
    # hoje em limão
    xh, yh = pts[-1]
    d.ellipse([xh - 22, yh - 22, xh + 22, yh + 22], fill=LIMAO, outline=ESCURO, width=6)
    f = fonte(900, 52)
    txt = brl(vals[-1])
    bw = d.textbbox((0, 0), txt, font=f)[2] + 36
    bx = min(xh + 30, w - bw - 20)
    by = max(yh - 40, y0 - 40) if yh - 40 > y0 - 40 else y0 - 40
    d.rounded_rectangle([bx, by - 10, bx + bw, by + 70], 20, fill=LIMAO, outline=ESCURO, width=4)
    d.text((bx + 18, by), txt, font=f, fill=ESCURO)
    # datas
    fd = fonte(600, 32)
    a, b = datas[0], datas[-1]
    d.text((x0, y1 + 14), f"{a[8:10]}/{a[5:7]}", font=fd, fill=ESCURO)
    d.text((x1 - 110, y1 + 14), "hoje", font=fd, fill=ESCURO)
    if conferido:
        d.text((48, h - 84), conferido, font=fonte(800, 38), fill=VIOLETA)
    im.save(destino)
    return destino


def selo(texto, destino, tipo="ok", tam=1.0):
    """Carimbo inclinado. tipo ok = limão com texto violeta escuro; cilada = violeta escuro com texto limão."""
    f = fonte(900, int(110 * tam))
    tmp = Image.new("RGBA", (10, 10))
    bb = ImageDraw.Draw(tmp).textbbox((0, 0), texto, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pw, ph = int(tw + 90 * tam), int(th + 70 * tam)
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fundo, cor, borda = (LIMAO, ESCURO, ESCURO) if tipo == "ok" else (ESCURO, LIMAO, LIMAO)
    d.rounded_rectangle([0, 0, pw - 1, ph - 1], int(30 * tam), fill=fundo, outline=borda, width=max(4, int(10 * tam)))
    d.text(((pw - tw) / 2 - bb[0], (ph - th) / 2 - bb[1]), texto, font=f, fill=cor)
    im = im.rotate(-8, expand=True, resample=Image.BICUBIC)
    im.save(destino)
    return destino


if __name__ == "__main__":
    import sys
    grafico_preco(sys.argv[1], sys.argv[2], loja=sys.argv[3] if len(sys.argv) > 3 else "",
                  conferido="Preço conferido em 12/12")
