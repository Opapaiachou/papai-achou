"""Cartão do Papai Achou (1080x1350) para cada post do grupo e do Telegram.

Em vez da foto crua do produto, o post sai com a arte da marca: logo, loja, foto, selo de desconto,
"de" riscado e "por" grande (ou "ORIGINAL DE MARCA" quando é preço cheio), sempre na paleta
violeta #5B2EFF / violeta escuro #1A0B5C / limão #C6F432 / lilás.

Os cartões ficam em dados/cards/AAAAMMDD-<hash>.jpg (o hash muda quando o preço muda) e são
apagados depois de DIAS_GUARDAR dias. A Central de Postagem lê pelo raw.githubusercontent.com.
"""

import hashlib
import os
import re
from datetime import datetime, timedelta, timezone

import requests

from robo import fotos

RAIZ = os.path.dirname(os.path.dirname(__file__))
PASTA = os.path.join(RAIZ, "dados", "cards")
URL_PUBLICA = "https://raw.githubusercontent.com/Opapaiachou/papai-achou/main/dados/cards/{arquivo}"
MASCOTE = os.path.join(RAIZ, "docs", "img", "mascote.png")
FONTE_URL = "https://github.com/google/fonts/raw/main/ofl/outfit/Outfit%5Bwght%5D.ttf"
FONTE_CACHE = os.path.join("/tmp", "papai-outfit.ttf")
DIAS_GUARDAR = 3
W, H = 1080, 1350
BRASILIA = timezone(timedelta(hours=-3))

VIOLETA = (91, 46, 255)
ESCURO = (26, 11, 92)
LIMAO = (198, 244, 50)
LILAS = (185, 166, 255)
BRANCO = (255, 255, 255)

_fonte_ok = None


def _caminho_fonte():
    global _fonte_ok
    if _fonte_ok is not None:
        return _fonte_ok
    if not os.path.exists(FONTE_CACHE):
        try:
            r = requests.get(FONTE_URL, timeout=60)
            r.raise_for_status()
            if r.content[:4] in (b"\x00\x01\x00\x00", b"true", b"OTTO"):
                with open(FONTE_CACHE, "wb") as f:
                    f.write(r.content)
        except Exception as erro:
            print(f"Aviso cartão: fonte Outfit não baixou ({erro}); usando fonte do sistema.")
    _fonte_ok = FONTE_CACHE if os.path.exists(FONTE_CACHE) else ""
    return _fonte_ok


def fonte(tam, peso="Bold"):
    from PIL import ImageFont
    caminho = _caminho_fonte()
    if caminho:
        f = ImageFont.truetype(caminho, tam)
        try:
            f.set_variation_by_name(peso)
        except Exception:
            pass
        return f
    for alt in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(alt, tam)
        except OSError:
            continue
    return ImageFont.load_default()


def _moeda(v):
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _quebrar(texto, f, largura, linhas=2):
    palavras, saida, atual = texto.split(), [], ""
    for p in palavras:
        t = (atual + " " + p).strip()
        if f.getlength(t) <= largura:
            atual = t
            continue
        if atual:
            saida.append(atual)
        atual = p
        if len(saida) == linhas:
            break
    if atual and len(saida) < linhas:
        saida.append(atual)
    usadas = " ".join(saida).split()
    if len(usadas) < len(palavras):  # cortou: reticências na última linha
        ultima = saida[-1]
        while ultima and f.getlength(ultima + "…") > largura:
            ultima = ultima.rsplit(" ", 1)[0] if " " in ultima else ultima[:-1]
        saida[-1] = ultima.rstrip(",;-– ") + "…"
    return saida


def _pilula(d, x, y, texto, tam, fundo, cor, peso="ExtraBold", centro=False):
    f = fonte(tam, peso)
    larg, alt = f.getlength(texto) + tam * 1.2, tam * 1.7
    if centro:
        x = x - larg / 2
    d.rounded_rectangle((x, y, x + larg, y + alt), radius=alt / 2, fill=fundo)
    d.text((x + tam * 0.6, y + alt / 2), texto, font=f, fill=cor, anchor="lm")
    return larg, alt


def _foto_local(oferta):
    """Foto já guardada pelo robô (dados/fotos); se ainda não tiver, baixa agora."""
    from PIL import Image
    url = oferta.get("foto_post") or fotos.garantir(oferta["chave"], oferta.get("foto"))
    if not url:
        return None
    caminho = os.path.join(fotos.PASTA, os.path.basename(url))
    try:
        return Image.open(caminho).convert("RGBA")
    except Exception:
        return None


def nome_arquivo(oferta, hoje=None):
    hoje = hoje or datetime.now(BRASILIA).strftime("%Y%m%d")
    base = f"{oferta['chave']}|{oferta.get('preco')}|{oferta.get('preco_antigo')}"
    return f"{hoje}-{hashlib.sha1(base.encode('utf-8')).hexdigest()[:14]}.jpg"


def desenhar(oferta, foto):
    from PIL import Image, ImageDraw, ImageFilter
    img = Image.new("RGBA", (W, H), ESCURO + (255,))
    brilho = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(brilho)
    g.ellipse((-400, -400, 800, 700), fill=VIOLETA + (170,))
    g.ellipse((500, 800, 1500, 1800), fill=VIOLETA + (120,))
    img.alpha_composite(brilho.filter(ImageFilter.GaussianBlur(200)))
    d = ImageDraw.Draw(img)
    for y in range(40, H, 60):
        for x in range(40, W, 60):
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 255, 255, 26))

    # cabeçalho: mascote + Papai Achou + loja
    try:
        m = Image.open(MASCOTE).convert("RGBA").resize((88, 88), Image.LANCZOS)
        mascara = Image.new("L", (88, 88), 0)
        ImageDraw.Draw(mascara).ellipse((0, 0, 87, 87), fill=255)
        m.putalpha(mascara)
        img.alpha_composite(m, (64, 52))
    except Exception:
        pass
    d.text((168, 56), "Papai Achou", font=fonte(44, "Black"), fill=BRANCO)
    d.text((168, 106), "@opapaiachou", font=fonte(28, "Medium"), fill=LILAS)
    loja = oferta.get("plataforma") or "Shopee"
    f_loja = fonte(32, "Bold")
    larg = f_loja.getlength(loja) + 40
    d.rounded_rectangle((W - 64 - larg, 70, W - 64, 124), radius=27, fill=VIOLETA)
    d.text((W - 64 - larg / 2, 97), loja, font=f_loja, fill=BRANCO, anchor="mm")

    # cartão branco com a foto
    x0, y0, x1, y1 = 64, 170, W - 64, 830
    d.rounded_rectangle((x0, y0, x1, y1), radius=44, fill=BRANCO)
    if foto is not None:
        f = foto.copy()
        f.thumbnail((x1 - x0 - 80, y1 - y0 - 80), Image.LANCZOS)
        img.alpha_composite(f, ((W - f.width) // 2, y0 + (y1 - y0 - f.height) // 2))
    desconto = oferta.get("desconto") or 0
    if oferta.get("preco_cheio"):
        _pilula(d, x0 + 24, y1 - 76, "ORIGINAL DE MARCA", 30, LIMAO, ESCURO)
    elif desconto >= 5 and oferta.get("preco_antigo"):
        selo = Image.new("RGBA", (210, 210), (0, 0, 0, 0))
        s = ImageDraw.Draw(selo)
        s.ellipse((0, 0, 209, 209), fill=LIMAO, outline=ESCURO, width=6)
        s.text((105, 88), f"-{desconto:.0f}%", font=fonte(66, "Black"), fill=ESCURO, anchor="mm")
        s.text((105, 146), "OFF", font=fonte(34, "Black"), fill=ESCURO, anchor="mm")
        selo = selo.rotate(10, resample=Image.BICUBIC, expand=True)
        img.alpha_composite(selo, (x1 - selo.width + 34, y0 - 46))
    elif oferta.get("preco_mercado"):
        _pilula(d, x0 + 24, y1 - 76, "PREÇO BOM", 30, LIMAO, ESCURO)

    # nome + preços
    f_nome = fonte(50, "Bold")
    y = 862
    for linha in _quebrar(re.sub(r"\s+", " ", oferta.get("nome") or ""), f_nome, W - 160):
        d.text((80, y), linha, font=f_nome, fill=BRANCO)
        y += 60
    y += 8
    if oferta.get("preco_antigo") and not oferta.get("preco_cheio"):
        f_de = fonte(42, "SemiBold")
        de = "de " + _moeda(oferta["preco_antigo"])
        d.text((80, y), de, font=f_de, fill=LILAS)
        d.line([(80 + f_de.getlength("de "), y + 28), (80 + f_de.getlength(de), y + 28)], fill=LIMAO, width=6)
        y += 56
    elif oferta.get("preco_mercado"):
        txt = f"em outra loja: {_moeda(oferta['preco_mercado'])}"
        d.text((80, y), txt, font=fonte(38, "SemiBold"), fill=LILAS)
        y += 52
    por = _moeda(oferta["preco"])
    tam = 120
    f_por = fonte(tam, "Black")
    while f_por.getlength(por) > W - 160 and tam > 70:
        tam -= 6
        f_por = fonte(tam, "Black")
    d.text((76, y), por, font=f_por, fill=LIMAO)

    # rodapé
    _pilula(d, W / 2, 1196, "LINK NA MENSAGEM", 36, LIMAO, ESCURO, centro=True)
    hoje = datetime.now(BRASILIA).strftime("%d/%m")
    d.text((W / 2, 1306), f"Preço conferido em {hoje} • pode mudar • link de afiliado", font=fonte(26, "Medium"),
           fill=LILAS, anchor="mm")
    return img.convert("RGB")


def garantir(oferta, local=False):
    """Gera o cartão (se ainda não existe) e devolve o endereço público (ou o caminho local, com local=True).
    Devolve None se não houver foto do produto."""
    arquivo = nome_arquivo(oferta)
    caminho = os.path.join(PASTA, arquivo)
    if not os.path.exists(caminho):
        foto = _foto_local(oferta)
        if foto is None:
            return None
        try:
            os.makedirs(PASTA, exist_ok=True)
            desenhar(oferta, foto).save(caminho, "JPEG", quality=84, optimize=True)
        except Exception as erro:  # cartão é bônus: falha aqui não derruba a rodada
            print(f"Aviso cartão {oferta.get('chave')}: {erro}")
            return None
    return caminho if local else URL_PUBLICA.format(arquivo=arquivo)


def limpar(dias=DIAS_GUARDAR):
    """Apaga cartões com mais de `dias` dias (o nome começa com a data)."""
    if not os.path.isdir(PASTA):
        return
    corte = (datetime.now(BRASILIA) - timedelta(days=dias)).strftime("%Y%m%d")
    for nome in os.listdir(PASTA):
        if nome[:8].isdigit() and nome[:8] < corte:
            try:
                os.remove(os.path.join(PASTA, nome))
            except OSError:
                pass
