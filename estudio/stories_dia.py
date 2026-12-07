"""Stories do dia em IMAGEM (1080x1920), sem créditos: 10 achados + 1 convite do grupo.

Como usar (Gerente de marketing): crie estudio/stories/<AAAA-MM-DD>.json e faça commit.
  {"qtd": 10}                                  -> escolhe sozinho as melhores ofertas
  {"qtd": 10, "chaves": ["shopee-123", ...]}   -> usa estas primeiro (completa se faltar)
O workflow do estúdio publica em midia/posts/post_stories-<AAAA-MM-DD>/:
  01.jpg ... 10.jpg  (produtos)  +  11.jpg (entra no grupo)
  links.json         (ordem, horário sugerido, produto, preço e o LINK com UTM para o adesivo)
Página para postar pelo celular, se precisar: https://opapaiachou.com.br/stories.html?d=AAAA-MM-DD

Regras: só oferta com foto já baixada pelo robô (foto_post), desconto entre 15% e 70%, preço de R$ 15 a R$ 400,
no máximo 3 por loja e 3 por categoria, lojas intercaladas, sem repetir produto dos stories dos últimos 3 dias.
Preço cheio (desde 07/12): CHEIO_POR_DIA dos stories são originais de marca sem desconto (dados/preco_cheio.json),
com o selo "ORIGINAL DE MARCA", sem "de/por" e com o link curto /o/<código> (o produto não fica na vitrine).
No pedido, {"cheio": 0} desliga e {"cheio": 5} muda a quantidade.
Área livre para o adesivo de link: logo abaixo da seta do "TOQUE NO LINK" até y=1640.
"""
import glob
import hashlib
import io
import json
import os
import re
import urllib.request
from datetime import date, datetime, timedelta

from PIL import Image, ImageDraw, ImageFilter

import motor as m

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, ".."))
W, H = 1080, 1920
SITE = "https://opapaiachou.com.br/"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
CHEIO_POR_DIA = 3
ALFABETO = "0123456789abcdefghijklmnopqrstuvwxyz"
HORARIOS = ["08:30", "08:35", "08:40", "12:30", "12:35", "12:40", "12:45", "19:30", "19:35", "19:40", "19:45"]


def moeda(v):
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def id_do(o):
    """Mesmo hash de docs/app.js (idDo): abre o site já com o achado em destaque."""
    t = o.get("chave") or o.get("link") or o.get("nome") or ""
    h = 5381
    for ch in t:
        h = ((h * 33) ^ ord(ch)) & 0xFFFFFFFF
    s, n = "", h
    dig = "0123456789abcdefghijklmnopqrstuvwxyz"
    while True:
        n, r = divmod(n, 36)
        s = dig[r] + s
        if n == 0:
            return s


def codigo_curto(chave):
    """Mesmo código de robo/links.py (opapaiachou.com.br/o/<código>)."""
    numero = int(hashlib.sha1(str(chave).encode("utf-8")).hexdigest()[:12], 16)
    texto = ""
    while numero:
        numero, resto = divmod(numero, 36)
        texto = ALFABETO[resto] + texto
    return texto[:7]


def link_utm(o, dia, i):
    ddmm = dia.strftime("%d%m")
    if o.get("preco_cheio"):  # não está na vitrine: vai direto pelo link curto (a origem vai para o Analytics)
        return f"{SITE}o/{codigo_curto(o['chave'])}?z=story{i:02d}_{ddmm}"
    return (f"{SITE}?achado={id_do(o)}&utm_source=instagram&utm_medium=story"
            f"&utm_campaign=natal_{ddmm}&utm_content=story{i:02d}_{o.get('curto') or id_do(o)}")


def foto(o):
    url = o.get("foto_post") or o.get("foto")
    local = None
    m_ = re.search(r"/dados/fotos/([^/?]+)$", url or "")
    if m_:
        local = os.path.join(RAIZ, "dados", "fotos", m_.group(1))
    try:
        if local and os.path.exists(local):
            return Image.open(local).convert("RGBA")
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25) as r:
            return Image.open(io.BytesIO(r.read())).convert("RGBA")
    except Exception as e:
        print("story sem foto:", (url or "")[:70], e)
        return None


# ---------- escolha ----------
def usados_recentes(dia, dias=3):
    out = set()
    for k in range(1, dias + 1):
        d = (dia - timedelta(days=k)).isoformat()
        arq = os.path.join(RAIZ, "midia", "posts", f"post_stories-{d}", "links.json")
        if os.path.exists(arq):
            out |= {x.get("chave") for x in json.load(open(arq, encoding="utf-8")).get("stories", [])}
    return out


def escolher(ofertas, qtd, chaves, dia):
    por_chave = {o["chave"]: o for o in ofertas}
    evitar = usados_recentes(dia)
    lojas, cats, tipos, esc = {}, {}, set(), []

    def cabe(o):
        if o["chave"] in evitar or o in esc or not o.get("foto_post"):
            return False
        if not (15 <= (o.get("desconto") or 0) <= 70) or not (15 <= (o.get("preco") or 0) <= 400):
            return False
        if not o.get("preco_antigo") or o["preco_antigo"] <= o["preco"]:
            return False
        t = re.sub(r"[^a-zà-ú]", "", (o["nome"].lower().split() or [""])[0])
        if t in tipos or lojas.get(o["plataforma"], 0) >= 3 or cats.get(o.get("categoria"), 0) >= 3:
            return False
        return True

    def pega(o):
        esc.append(o)
        lojas[o["plataforma"]] = lojas.get(o["plataforma"], 0) + 1
        cats[o.get("categoria")] = cats.get(o.get("categoria"), 0) + 1
        tipos.add(re.sub(r"[^a-zà-ú]", "", (o["nome"].lower().split() or [""])[0]))

    for c in chaves or []:
        o = por_chave.get(c)
        if o and cabe(o) and len(esc) < qtd:
            pega(o)
    hoje = dia.isoformat()
    ordem = sorted(ofertas, key=lambda o: ((o.get("data") or "")[:10] == hoje, o.get("desconto") or 0), reverse=True)
    for o in ordem:
        if len(esc) >= qtd:
            break
        if cabe(o):
            pega(o)
    # intercala as lojas (nada de 3 da mesma loja seguidas)
    grupos = {}
    for o in esc:
        grupos.setdefault(o["plataforma"], []).append(o)
    mix = []
    while any(grupos.values()):
        for k in sorted(grupos, key=lambda k: -len(grupos[k])):
            if grupos[k]:
                mix.append(grupos[k].pop(0))
    return mix


def escolher_cheio(qtd, dia, evitar=()):
    """Originais de marca (preço cheio) para os stories: uma loja de cada, rodízio do dia."""
    cheios = []
    try:
        cheios = json.load(open(os.path.join(RAIZ, "dados", "preco_cheio.json"), encoding="utf-8"))
    except (OSError, ValueError):
        pass
    bons = [dict(o, preco_cheio=True, preco_antigo=None, desconto=0) for o in cheios
            if o.get("chave") not in evitar and o.get("foto") and o.get("link") and 30 <= (o.get("preco") or 0) <= 600]
    bons.sort(key=lambda o: hashlib.sha1(f"{dia}|{o['chave']}".encode()).hexdigest())
    esc, lojas = [], set()
    for o in bons:
        if len(esc) >= qtd:
            break
        if o.get("plataforma") in lojas:
            continue
        lojas.add(o.get("plataforma"))
        esc.append(o)
    return esc


def intercalar(desc, cheios):
    """Coloca os de preço cheio espalhados entre os de desconto (ex.: 3º, 6º, 9º)."""
    if not cheios:
        return desc
    passo = max(2, (len(desc) + len(cheios)) // len(cheios))
    out, fila = [], list(cheios)
    for o in desc:
        out.append(o)
        if fila and len(out) % passo == passo - 1:
            out.append(fila.pop(0))
    return out + fila


# ---------- arte ----------
def fundo():
    img = Image.new("RGBA", (W, H), m.AZUL + (255,))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.ellipse((-400, -200, 900, 1000), fill=m.VIOLETA + (160,))
    g.ellipse((400, 1200, 1500, 2300), fill=m.VIOLETA + (120,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(220)))
    d = ImageDraw.Draw(img)
    for y in range(40, H, 60):
        for x in range(40, W, 60):
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 255, 255, 26))
    return img


def cabecalho(img, n, total):
    # abaixo da barra de progresso e do nome do perfil do Instagram (topo ~200 px livre)
    d = ImageDraw.Draw(img)
    img.alpha_composite(m.sprite_mascote(84, anel=False), (70, 228))
    d.text((170, 232), "Papai Achou", font=m.fonte(42, "Black"), fill=m.BRANCO)
    d.text((170, 280), "o Papai confere o preço", font=m.fonte(28, "Medium"), fill=m.LILAS)
    if n:
        p = m.sprite_pilula(f"ACHADO {n}/{total}", 30, pad=(24, 10))
        img.alpha_composite(p, (W - 70 - p.width, 246))


def selo(desc, d=200):
    s = Image.new("RGBA", (d, d), (0, 0, 0, 0))
    g = ImageDraw.Draw(s)
    g.ellipse((0, 0, d - 1, d - 1), fill=m.LIMAO, outline=m.AZUL, width=6)
    f1, f2 = m.fonte(int(d * .34), "Black"), m.fonte(int(d * .16), "Black")
    t1 = f"-{int(round(desc))}%"
    g.text(((d - f1.getlength(t1)) / 2, d * .22), t1, font=f1, fill=m.AZUL)
    g.text(((d - f2.getlength("OFF")) / 2, d * .6), "OFF", font=f2, fill=m.AZUL)
    return s.rotate(10, resample=Image.BICUBIC, expand=True)


def nome_curto(nome, f, larg, linhas=2):
    out = ""
    for w in nome.replace("*", "").split():
        t = (out + " " + w).strip()
        if len(m.quebrar(t + "…", f, larg)) > linhas:
            return out.rstrip(",;-– ") + "…"
        out = t
    return out


def seta_link(img, y):
    """Pílula 'TOQUE NO LINK' + seta para a área do adesivo."""
    p = m.sprite_pilula("TOQUE NO LINK", 46, pad=(44, 18))
    x = (W - p.width) // 2
    img.alpha_composite(p, (x, y))
    d = ImageDraw.Draw(img)
    cx, ty = W // 2, y + p.height + 14
    d.polygon([(cx - 34, ty), (cx + 34, ty), (cx, ty + 40)], fill=m.LIMAO)


def story_produto(o, n, total, dia):
    img = fundo()
    cabecalho(img, n, total)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 80, 350, W - 80, 960
    d.rounded_rectangle((x0, y0, x1, y1), radius=48, fill=m.BRANCO)
    f = foto(o)
    if f is None:
        return None
    f.thumbnail((x1 - x0 - 80, y1 - y0 - 120), Image.LANCZOS)
    img.alpha_composite(f, ((W - f.width) // 2, y0 + 60 + (y1 - y0 - 120 - f.height) // 2))
    loja = m.sprite_pilula(o["plataforma"], 32, fundo=m.VIOLETA, cor=m.BRANCO, peso="Bold", pad=(24, 10))
    img.alpha_composite(loja, (x0 + 30, y0 + 28))
    if o.get("preco_cheio"):
        orig = m.sprite_pilula("ORIGINAL DE MARCA", 34, pad=(30, 12))
        img.alpha_composite(orig, (x1 - orig.width - 30, y1 - orig.height - 28))
    else:
        s = selo(o["desconto"])
        img.alpha_composite(s, (x1 - s.width + 30, y0 - 50))
    # nome + de/por (dentro da área segura: 80 px de cada lado)
    fn = m.fonte(50, "Bold")
    titulo = o["nome"][:1].upper() + o["nome"][1:]  # alguns feeds (C&A) mandam tudo em minúsculas
    nome = m.sprite_texto(nome_curto(titulo, fn, W - 200), 50, W - 200, peso="Bold", cor=m.BRANCO, entrelinha=1.1)
    img.alpha_composite(nome, (100, 995))
    y = 995 + nome.height + 8
    fde, fpor = m.fonte(44, "SemiBold"), m.fonte(118, "Black")
    if o.get("preco_cheio"):
        d.text((100, y), f"na loja oficial {o['plataforma']}", font=fde, fill=m.LILAS)
    else:
        de = "de " + moeda(o["preco_antigo"])
        d.text((100, y), de, font=fde, fill=m.LILAS)
        d.line([(100 + fde.getlength("de "), y + 30), (100 + fde.getlength(de), y + 30)], fill=m.LIMAO, width=6)
    por = moeda(o["preco"])
    tam = 118
    while fpor.getlength(por) > W - 200 and tam > 70:
        tam -= 6
        fpor = m.fonte(tam, "Black")
    d.text((96, y + 50), por, font=fpor, fill=m.LIMAO)
    asc, desc_ = fpor.getmetrics()
    seta_link(img, max(1300, y + 50 + asc + desc_ + 20))
    # abaixo da seta (até y=1640) fica LIVRE para o adesivo de link
    r = f"Preço conferido em {dia.strftime('%d/%m')} • pode mudar • link de afiliado"
    fr = m.fonte(26, "Medium")
    d.text(((W - fr.getlength(r)) / 2, 1660), r, font=fr, fill=m.LILAS)
    return img


def story_grupo(dia, total):
    img = fundo()
    cabecalho(img, None, total)
    mas = m.sprite_mascote(380)
    img.alpha_composite(mas, ((W - mas.width) // 2, 380))
    t = m.sprite_texto("Os achados chegam *primeiro* no grupo do Papai", 84, W - 180, alinhar="center")
    img.alpha_composite(t, (90, 860))
    s = m.sprite_texto("Grupo de ofertas no WhatsApp • é de graça", 42, W - 180, peso="SemiBold", cor=m.LILAS,
                       alinhar="center")
    img.alpha_composite(s, (90, 880 + t.height + 20))
    p = m.sprite_pilula("ENTRA NO GRUPO", 46, pad=(44, 18))
    img.alpha_composite(p, ((W - p.width) // 2, 1340))
    d = ImageDraw.Draw(img)
    cx, ty = W // 2, 1340 + p.height + 14
    d.polygon([(cx - 34, ty), (cx + 34, ty), (cx, ty + 40)], fill=m.LIMAO)
    return img


def gerar():
    pedidos = sorted(glob.glob(os.path.join(AQUI, "stories", "*.json")))
    if not pedidos:
        return
    ofertas = json.load(open(os.path.join(RAIZ, "docs", "ofertas.json"), encoding="utf-8"))
    for arq in pedidos:
        base = os.path.splitext(os.path.basename(arq))[0]
        try:
            dia = datetime.strptime(base[:10], "%Y-%m-%d").date()
        except ValueError:
            continue
        if os.path.exists(os.path.join(RAIZ, "midia", "posts", f"post_stories-{base}", "links.json")):
            continue  # já gerado
        if dia < date.today() - timedelta(days=1):
            continue  # pedido velho
        ped = json.load(open(arq, encoding="utf-8"))
        qtd = int(ped.get("qtd", 10))
        n_cheio = max(0, min(int(ped.get("cheio", CHEIO_POR_DIA)), qtd))
        esc = escolher(ofertas, qtd - n_cheio + 4, ped.get("chaves"), dia)  # folga para foto que falhar
        cheios = escolher_cheio(n_cheio + 2, dia, usados_recentes(dia))
        esc = intercalar(esc[: qtd - n_cheio], cheios[:n_cheio]) + esc[qtd - n_cheio:] + cheios[n_cheio:]
        pasta = os.path.join(AQUI, "saida", f"post_stories-{base}")
        os.makedirs(pasta, exist_ok=True)
        lista, n = [], 0
        for o in esc:
            if n >= qtd:
                break
            img = story_produto(o, n + 1, qtd, dia)
            if img is None:
                continue
            n += 1
            img.convert("RGB").save(os.path.join(pasta, f"{n:02d}.jpg"), quality=92)
            lista.append({"ordem": n, "arquivo": f"{n:02d}.jpg", "horario": HORARIOS[min(n - 1, len(HORARIOS) - 1)],
                          "chave": o["chave"], "nome": o["nome"], "loja": o["plataforma"], "preco": o["preco"],
                          "preco_antigo": o["preco_antigo"], "desconto": o["desconto"], "preco_cheio": bool(o.get("preco_cheio")),
                          "link": link_utm(o, dia, n)})
        story_grupo(dia, qtd).convert("RGB").save(os.path.join(pasta, f"{n + 1:02d}.jpg"), quality=92)
        lista.append({"ordem": n + 1, "arquivo": f"{n + 1:02d}.jpg", "horario": "19:50", "chave": "grupo",
                      "nome": "Entra no grupo do Papai", "link": f"{SITE}zap?z=story&utm_campaign=natal_{dia.strftime('%d%m')}"})
        url = f"https://raw.githubusercontent.com/Opapaiachou/papai-achou/main/midia/posts/post_stories-{base}/"
        json.dump({"data": base, "base_url": url, "adesivo": "colar logo abaixo da seta do TOQUE NO LINK (área livre até y=1640)", "stories": lista},
                  open(os.path.join(pasta, "links.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"stories {base}: {n} produtos + grupo")


if __name__ == "__main__":
    gerar()
