"""Carrossel no padrão "Impacto" (estrutura clonada do CarrosseIA), com a identidade do Papai Achou.

Estrutura de cada card (1080x1350): @opapaiachou no topo, pílula da etiqueta à direita, título grande,
traço limão, texto de apoio, contador NN/TT, pontinhos de progresso e "ARRASTA".
Capa e último card com o Papai realista (quadro de uma cena de midia/cenas). Paleta fixa da marca.

Uso: python carrossel_clone.py roteiro.json pasta_saida
roteiro.json: {"cena_capa": ["arquivo.mp4", seg], "cena_fecho": ["arquivo.mp4", seg],
               "slides": [{"titulo": "...", "texto": "...", "etiqueta": "...", "destaque": "parte do título em limão"}]}
"""
import json, os, sys
from PIL import Image, ImageDraw
import motor as m
import capas_papai as cp

W, H = 1080, 1350
AZUL, VIOLETA, LIMAO, LILAS, BRANCO = m.AZUL, m.VIOLETA, m.LIMAO, (244, 241, 255), m.BRANCO
M = 70  # margem
ARROBA = "@opapaiachou"


def quebrar(d, txt, f, larg):
    linhas, atual = [], ""
    for p in txt.split():
        t = (atual + " " + p).strip()
        if d.textlength(t, font=f) <= larg:
            atual = t
        else:
            if atual:
                linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def caber(d, txt, peso, tam_max, larg, max_linhas):
    tam = tam_max
    while tam > 40:
        f = m.fonte(tam, peso)
        ls = quebrar(d, txt, f, larg)
        if len(ls) <= max_linhas:
            return f, ls, tam
        tam -= 4
    f = m.fonte(tam, peso)
    return f, quebrar(d, txt, f, larg), tam


_AVATAR = {}


def avatar(cena, seg, tam=64):
    """Rosto do Papai realista em círculo (assinatura de todos os cards)."""
    if "im" not in _AVATAR:
        q = cp.quadro(cena, seg)
        w, h = q.size
        lado = int(w * 0.62)
        x0, y0 = (w - lado) // 2, int(h * 0.09)
        rosto = q.crop((x0, y0, x0 + lado, y0 + lado)).resize((tam * 4, tam * 4), Image.LANCZOS)
        masc = Image.new("L", rosto.size, 0)
        ImageDraw.Draw(masc).ellipse((0, 0) + rosto.size, fill=255)
        bola = Image.new("RGBA", rosto.size, (0, 0, 0, 0))
        bola.paste(rosto, (0, 0), masc)
        ImageDraw.Draw(bola).ellipse((0, 0, rosto.size[0] - 1, rosto.size[1] - 1), outline=LIMAO, width=14)
        _AVATAR["im"] = bola.resize((tam, tam), Image.LANCZOS)
    return _AVATAR["im"]


def moldura(im, n, total, etiqueta, claro=False):
    d = ImageDraw.Draw(im)
    cor_txt = AZUL if claro else BRANCO
    if "im" in _AVATAR:
        im.alpha_composite(_AVATAR["im"], (M, 48))
        d.text((M + 78, 64), ARROBA, font=m.fonte(30, "Bold"), fill=cor_txt)
    else:
        d.text((M, 62), ARROBA, font=m.fonte(30, "Bold"), fill=cor_txt)
    if etiqueta:
        pil = cp.pilula(etiqueta.upper(), 26, LIMAO + (255,), AZUL)
        im.alpha_composite(pil, (W - M - pil.width, 52))
    d.text((M, H - 92), f"{n:02d}/{total:02d}", font=m.fonte(26, "Bold"), fill=cor_txt)
    # pontinhos
    passo, x0 = 26, W // 2 - (total * 26) // 2
    for i in range(total):
        x = x0 + i * passo
        if i == n - 1:
            d.rounded_rectangle((x, H - 88, x + 16, H - 72), radius=4, fill=LIMAO)
        else:
            d.rounded_rectangle((x + 3, H - 85, x + 13, H - 75), radius=3, fill=LILAS if not claro else (190, 180, 230))
    if n < total:
        f = m.fonte(26, "Bold")
        d.text((W - M - d.textlength("ARRASTA →", font=f), H - 92), "ARRASTA →", font=f, fill=cor_txt)


def titulo_destacado(d, xy, linhas, f, destaque, cor):
    """Escreve as linhas; as palavras que estiverem em 'destaque' saem em limão."""
    alvo = set((destaque or "").lower().split())
    x0, y = xy
    esp = d.textlength(" ", font=f)
    alt = int(f.size * 1.12)
    for ln in linhas:
        x = x0
        for p in ln.split():
            c = (VIOLETA if cor == AZUL else LIMAO) if p.lower() in alvo else cor
            d.text((x, y), p, font=f, fill=c)
            x += d.textlength(p, font=f) + esp
        y += alt
    return y


def card_texto(n, total, s, claro=False):
    fundo = LILAS if claro else (AZUL if n % 2 else VIOLETA)
    im = Image.new("RGBA", (W, H), fundo + (255,))
    d = ImageDraw.Draw(im)
    cor = AZUL if claro else BRANCO
    f, ls, tam = caber(d, s["titulo"], "Black", 104, W - 2 * M, 5)
    ft = m.fonte(36, "Medium")
    apoio = quebrar(d, s.get("texto", ""), ft, W - 2 * M)
    alto = len(ls) * int(tam * 1.12) + 60 + len(apoio) * 50
    y = max(220, (H - alto) // 2 - 40)
    y = titulo_destacado(d, (M, y), ls, f, s.get("destaque"), cor)
    d.rounded_rectangle((M, y + 18, M + 90, y + 28), radius=5, fill=LIMAO)
    y += 60
    for ln in apoio:
        d.text((M, y), ln, font=ft, fill=cor if claro else LILAS)
        y += 50
    moldura(im, n, total, s.get("etiqueta"), claro)
    return im


def card_foto(n, total, s, cena, seg, capa=True):
    im = cp.base(cp.quadro(cena, seg))
    im = cp.degrade(im, topo=False, altura=760, forca=250)
    im = cp.degrade(im, topo=True, altura=200, forca=150)
    d = ImageDraw.Draw(im)
    f, ls, tam = caber(d, s["titulo"], "Black", 96 if capa else 76, W - 2 * M, 4 if capa else 4)
    ft = m.fonte(36, "Medium")
    apoio = quebrar(d, s.get("texto", ""), ft, W - 2 * M)[:6]
    y = H - 150 - len(apoio) * 48 - 50 - len(ls) * int(tam * 1.12)
    y = titulo_destacado(d, (M, y), ls, f, s.get("destaque"), BRANCO)
    d.rounded_rectangle((M, y + 14, M + 90, y + 24), radius=5, fill=LIMAO)
    y += 50
    for ln in apoio:
        d.text((M, y), ln, font=ft, fill=BRANCO)
        y += 48
    moldura(im, n, total, s.get("etiqueta"))
    return im


def gerar(roteiro, pasta):
    os.makedirs(pasta, exist_ok=True)
    sl = roteiro["slides"]
    T = len(sl)
    avatar(*roteiro["cena_capa"])
    for i, s in enumerate(sl, 1):
        if i == 1:
            im = card_foto(i, T, s, *roteiro["cena_capa"], capa=True)
        elif i == T:
            im = card_foto(i, T, s, *roteiro["cena_fecho"], capa=False)
        else:
            im = card_texto(i, T, s, claro=s.get("claro", False))
        im.convert("RGB").save(os.path.join(pasta, f"{i:02d}.jpg"), quality=92)
    print("carrossel:", T, "cards em", pasta)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        gerar(json.load(f), sys.argv[2])
