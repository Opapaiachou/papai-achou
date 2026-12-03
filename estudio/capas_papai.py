"""Capa e fechamento dos carrosséis com o Papai realista (quadro de uma cena do Flow em midia/cenas).

Padrão aprovado: capa com foto do Papai, logo papai achou, selo limão, título branco + linha limão
e "arrasta pro lado"; fechamento com foto do Papai, botão VER TODOS NO SITE e site/link na bio.
Os slides de produto (preço de/por, selo de desconto, loja) vêm do semana.carrossel().
"""
import os, subprocess, tempfile
from datetime import date
from PIL import Image, ImageDraw, ImageFilter
import motor as m

AQUI = os.path.dirname(os.path.abspath(__file__))
CENAS = os.path.join(AQUI, "..", "midia", "cenas")
ICONE = os.path.join(AQUI, "..", "docs", "img", "icone.png")
W, H = 1080, 1350
AZUL, VIOLETA, LIMAO, BRANCO = m.AZUL + (255,), m.VIOLETA + (255,), m.LIMAO + (255,), m.BRANCO + (255,)


def quadro(cena, segundo, recorte=None):
    """Extrai um quadro da cena (mp4) e recorta (x0, y0, x1, y1) se pedido."""
    arq = os.path.join(CENAS, cena)
    saida = os.path.join(tempfile.mkdtemp(), "q.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(segundo), "-i", arq, "-frames:v", "1", saida], check=True)
    im = Image.open(saida).convert("RGB")
    return im.crop(recorte) if recorte else im


def base(im):
    esc = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * esc), round(im.height * esc)), Image.LANCZOS)
    x = (im.width - W) // 2
    return im.crop((x, 0, x + W, H)).convert("RGBA")


def degrade(im, topo=True, altura=620, forca=215):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for i in range(altura):
        a = int(forca * (1 - i / altura) ** 1.4)
        y = i if topo else H - 1 - i
        d.line([(0, y), (W, y)], fill=(26, 11, 92, a))
    im.alpha_composite(g)
    return im


def pilula(txt, tam, fundo, cor, peso="Black"):
    f = m.fonte(tam, peso)
    w = int(ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(txt, font=f)) + tam
    h = int(tam * 1.75)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=fundo)
    d.text((tam // 2, int(tam * .27)), txt, font=f, fill=cor)
    return im


def texto_sombra(im, xy, txt, f, cor):
    s = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).text((xy[0] + 3, xy[1] + 4), txt, font=f, fill=(0, 0, 0, 150))
    im.alpha_composite(s.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text(xy, txt, font=f, fill=cor)


def marca(im):
    ic = Image.open(ICONE).convert("RGBA").resize((64, 64))
    im.alpha_composite(ic, (56, 50))
    d = ImageDraw.Draw(im)
    f = m.fonte(36, "Bold")
    d.text((132, 56), "papai", font=f, fill=BRANCO)
    d.text((132 + d.textlength("papai ", font=f), 56), "achou", font=m.fonte(36, "Black"), fill=LIMAO)


def capa(foto, kicker, linha1, linha2, sub, saida, desce=330):
    foto_im = base(foto).crop((0, 0, W, H - desce))
    fundo = base(foto).filter(ImageFilter.GaussianBlur(28))
    im = fundo.copy()
    im.alpha_composite(Image.new("RGBA", (W, H), (26, 11, 92, 170)))
    mascara = Image.new("L", foto_im.size, 255)
    d = ImageDraw.Draw(mascara)
    for i in range(260):
        d.line([(0, i), (W, i)], fill=int(255 * (i / 260) ** 1.2))
    foto_im.putalpha(mascara)
    im.alpha_composite(foto_im, (0, desce))
    im = degrade(im, True, desce + 160, 150)
    marca(im)
    im.alpha_composite(pilula(kicker, 40, LIMAO, AZUL), (56, 150))
    f1 = m.fonte(100, "Black")
    texto_sombra(im, (56, 222), linha1, f1, BRANCO)
    texto_sombra(im, (56, 328), linha2, f1, LIMAO)
    texto_sombra(im, (60, 450), sub, m.fonte(40, "SemiBold"), BRANCO)
    a = pilula("arrasta pro lado  →", 36, VIOLETA, BRANCO, "Bold")
    im.alpha_composite(a, (W - a.width - 50, H - a.height - 50))
    im.convert("RGB").save(saida, quality=92)


def fecho(foto, linha1, linha2, saida):
    im = degrade(base(foto), False, 720, 245)
    marca(im)
    f1 = m.fonte(84, "Black")
    texto_sombra(im, (60, 800), linha1, f1, BRANCO)
    texto_sombra(im, (60, 900), linha2, f1, LIMAO)
    im.alpha_composite(pilula("VER TODOS NO SITE  →", 54, LIMAO, AZUL), (60, 1030))
    texto_sombra(im, (64, 1150), "opapaiachou.com.br  •  link na bio", m.fonte(38, "Bold"), BRANCO)
    hoje = date.today().strftime("%d/%m")
    texto_sombra(im, (64, 1215), f"Preços de {hoje}, podem mudar  •  links de afiliado", m.fonte(28, "Medium"), (220, 215, 255, 255))
    im.convert("RGB").save(saida, quality=92)


def trocar(pasta, capa_args, fecho_args):
    """Troca o primeiro e o último slide do carrossel pelas versões com o Papai."""
    slides = sorted(f for f in os.listdir(pasta) if f.endswith(".jpg"))
    capa(*capa_args, os.path.join(pasta, slides[0]))
    fecho(*fecho_args, os.path.join(pasta, slides[-1]))
    print("capa e fechamento com o Papai:", pasta)


def gerar():
    import dia_0312
    dia_0312.gerar()  # carrossel do dia (cartões de produto) antes de trocar capa e fechamento
    pasta = os.path.join(AQUI, "saida", "post_03-12-amigo-secreto")
    if os.path.isdir(pasta):
        trocar(pasta,
               (quadro("presentes_entregando_caixa_fa818719.mp4", 1), "AMIGO SECRETO", "Até R$ 50", "no amigo secreto",
                "Presente bom pra família toda"),
               (quadro("gamer_videogame_0265d135.mp4", 5), "Achou o presente?", "Tem mais no site"))
    pasta = os.path.join(AQUI, "saida", "post_02-12-marcas")
    if not os.path.isdir(pasta):
        return
    trocar(pasta,
           (quadro("esporte_basquete_767ef85b.mp4", 1, (0, 40, 720, 940)), "PRESENTE DE MARCA", "Até 70% OFF", "em marca",
            "Nike, adidas e Mizuno pra família toda"),
           (quadro("presentes_segurando_presentes_513da984.mp4", 5), "Filtro por marca", "no site do Papai"))


if __name__ == "__main__":
    gerar()
