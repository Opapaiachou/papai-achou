"""E-mails do Papai Achou: preenche o modelo com os achados do dia (onboarding E1–E4 e newsletter).

Lê docs/ofertas.json (a mesma fonte da vitrine), escolhe os achados de cada e-mail e segmento
e grava o HTML pronto em midia/emails/<AAAA-MM-DD>/, com um indice.json (assunto, pré-cabeçalho,
achados usados). O agente de CRM pega esses arquivos e monta os envios no HubSpot.
NADA é enviado por aqui. Nenhum e-mail sai sem o texto exato aprovado pelo Bruno.

Regras de escolha (as mesmas da vitrine e do grupo):
  - só achado que está no site hoje, com foto que baixou (foto_post) e link curto;
  - desconto real (10% ou mais) ou "preço bom" (mais barato que na Magalu);
  - desconto acima de 64% conta como 64 na ordem (preço "de" costuma estar inflado);
  - nunca bebida alcoólica nem lingerie no e-mail;
  - lojas intercaladas: nunca dois achados da mesma loja no mesmo e-mail, se der.

Links: /o/<código>?z=em-<email> (vai para o GA4 e vira clickref na Awin) + utm_source=email.

Uso:
  python -m robo.emails                gera todos os e-mails de hoje
  python -m robo.emails --data 2026-12-20
"""

import html
import json
import os
import sys
from datetime import datetime, timedelta, timezone

from robo import regras

RAIZ = os.path.dirname(os.path.dirname(__file__))
OFERTAS = os.path.join(RAIZ, "docs", "ofertas.json")
SAIDA = os.path.join(RAIZ, "midia", "emails")
SITE = "https://opapaiachou.com.br"
MASCOTE = SITE + "/img/mascote.png"
BRASILIA = timezone(timedelta(hours=-3))
DESCONTO_TETO = 64
MARCAS = {"Nike", "adidas", "Mizuno", "Olympikus", "Lego", "Arno", "Kabum", "Dafiti", "C&A", "Shark-Ninja"}
CATEGORIAS = ["Fitness", "Casa e cozinha", "Escola", "Crianças", "Moda", "Maquiagem e beleza",
              "Tecnologia útil", "Gamer", "Presentes"]

# Listas do HubSpot -> categorias do site. None = todas.
SEGMENTOS = {
    "geral": None,
    "presente": {"Presentes", "Crianças", "Gamer", "Maquiagem e beleza", "Moda", "Tecnologia útil"},
    "maes-e-pais": {"Crianças", "Escola", "Casa e cozinha"},
    "casa": {"Casa e cozinha"},
    "so-promocao": None,   # ordenado só por desconto
    "vip": None,           # marcas oficiais e "preço bom"
}

# ---------- Textos (RASCUNHO até o Bruno aprovar; ver claude/onboarding-email-papai-achou.md) ----------
APROVADO = False
TEXTOS = {
    "e1": {
        "assunto": "Chegou! Os achados do Papai agora no seu e-mail 🔎",
        "pre": "Achados conferidos por um pai: sem cilada, sem spam.",
        "selo": "1 de 4 · Boas-vindas",
        "titulo": "Bem-vindo(a) à família Papai Achou",
        "abertura": "Eu sou pai e comecei a conferir promoção porque cansei de cair em desconto falso. "
                    "Agora faço isso todo dia, pra família toda: presente, casa, criança, tecnologia, moda e esporte. "
                    "Aqui você recebe só o que passou no meu filtro.",
        "bloco_achados": "Já separei 2 achados pra você",
        "conteudo_titulo": "O que você vai receber",
        "conteudo": [("Achados conferidos", "preço checado no histórico e loja confiável."),
                     ("Poucos e-mails", "os primeiros dias de apresentação e depois 1 por semana."),
                     ("Sem pegadinha", "se não vale a pena, não chega até você.")],
        "botao": "Ver os achados de hoje", "grupo": True, "qtd": 2,
    },
    "e2": {
        "assunto": "O truque do \"de R$ 200 por R$ 99\" (e como eu fujo dele)",
        "pre": "Os 5 testes que um achado precisa passar.",
        "selo": "2 de 4 · Como eu confiro",
        "titulo": "Desconto bom é desconto conferido",
        "abertura": "Tem loja que sobe o preço antes de \"dar\" desconto. "
                    "Por isso nenhum achado chega até você sem passar por 5 testes.",
        "bloco_achados": "2 achados que passaram nos 5 testes hoje",
        "conteudo_titulo": "Os 5 testes do Papai",
        "conteudo": [("Histórico de preço", "comparo com o preço dos últimos dias; se o \"de\" foi inventado, não entra."),
                     ("Comparação com outra loja", "quando dá, confiro o mesmo produto na Magalu e mostro \"Na Magalu: R$ X\"."),
                     ("Avaliação e vendas", "nota alta e muita gente já comprando."),
                     ("Loja confiável", "só lojas oficiais e parceiras: nada de réplica."),
                     ("Desconto que faz sentido", "desconto exagerado demais é tratado como suspeito e fica de fora.")],
        "fecho": "Eu confiro várias vezes por dia e tiro do ar o que esgotou. Por isso cada achado tem o selo \"✓ Checado em\".",
        "botao": "Ver todos os achados conferidos", "grupo": False, "qtd": 2,
    },
    "e3": {
        "assunto": "{marcas}… onde o Papai procura",
        "pre": "As lojas e marcas que eu confiro todo dia.",
        "selo": "3 de 4 · Lojas e marcas",
        "titulo": "Onde o Papai garimpa",
        "abertura": "Eu confiro preço em grandes lojas e direto nas marcas, sempre por links oficiais. "
                    "Assim você compra com a garantia da loja, e eu ganho uma pequena comissão sem você pagar nada a mais.",
        "bloco_achados": "Um achado de cada loja",
        "conteudo_titulo": "Onde eu procuro",
        "conteudo": None,  # montado com as lojas que estão no site hoje
        "botao": "Ver achados por marca", "link_botao": "/marca.html", "grupo": True, "qtd": 4,
    },
    "e4": {
        "assunto": "{{ contact.firstname }}, como você prefere receber os achados?",
        "pre": "Grupo, Telegram ou só o e-mail da semana. Você escolhe.",
        "selo": "4 de 4 · Do seu jeito",
        "titulo": "Agora você escolhe o ritmo",
        "abertura": "A partir de agora você recebe 1 e-mail por semana com os melhores achados. "
                    "Se quiser os achados na hora, tem o grupo e o Telegram.",
        "bloco_achados": "Pensando em quem você compra",
        "conteudo_titulo": "Três jeitos de acompanhar",
        "conteudo": [("E-mail da semana", "toda quinta, os melhores achados. Não precisa fazer nada."),
                     ("Grupo do WhatsApp", "de 3 a 5 achados, 3 vezes por dia."),
                     ("Telegram", "os mesmos achados, para quem prefere.")],
        "fecho": "Me conta: pra quem você mais compra presente? Responde este e-mail com uma palavra "
                 "(filho, mãe, casa, você mesmo…) que eu passo a caprichar nisso.",
        "botao": "Entrar no grupo do WhatsApp", "link_botao": "/zap", "grupo": False, "qtd": 2,
    },
    "news": {
        "assunto": "Os {n} achados da semana que passaram no teste",
        "pre": "Só desconto de verdade: a seleção do Papai.",
        "selo": "Achados da semana",
        "titulo": "Os achados da semana",
        "abertura": "Separei o que mais valeu a pena nos últimos dias. Tudo conferido hoje: preço, loja e avaliação.",
        "bloco_achados": "Conferidos hoje",
        "conteudo_titulo": None, "conteudo": None,
        "botao": "Ver todos os achados", "grupo": True, "qtd": 6,
    },
}


# ---------- Escolha dos achados ----------
def _ok(o):
    if not o.get("curto") or not o.get("foto_post") or not o.get("nome"):  # só foto que baixou
        return False
    if regras.eh_bebida_alcoolica(o["nome"]) or regras.eh_lingerie(o["nome"]):
        return False
    preco_bom = bool(o.get("preco_mercado")) and o["preco"] < o["preco_mercado"]
    return (o.get("desconto") or 0) >= 10 or preco_bom


def _nota(o, foco):
    d = min(o.get("desconto") or 0, DESCONTO_TETO)
    preco_bom = bool(o.get("preco_mercado")) and o["preco"] < o["preco_mercado"]
    if foco == "desconto":
        return d
    p = d + (12 if preco_bom else 0) + (6 if (o.get("nota") or 0) >= 4.5 else 0)
    if foco == "marca":
        p += 25 if o.get("loja") in MARCAS else 0
    if foco == "preco_bom":
        p += 40 if preco_bom else 0
    return p


def escolher(ofertas, qtd, categorias=None, foco="geral", usados=()):
    base = [o for o in ofertas if _ok(o) and o["curto"] not in usados]
    if foco == "preco_bom":
        bons = [o for o in base if o.get("preco_mercado") and o["preco"] < o["preco_mercado"]]
        if len(bons) >= qtd:
            base = bons
    if categorias:
        filtrada = [o for o in base if o.get("categoria") in categorias]
        if len(filtrada) >= qtd:
            base = filtrada
    base.sort(key=lambda o: _nota(o, foco), reverse=True)
    lista, lojas = [], set()
    for o in base:  # 1ª passada: uma por loja
        if o.get("loja") not in lojas:
            lista.append(o); lojas.add(o.get("loja"))
        if len(lista) == qtd:
            return lista
    for o in base:  # completa se faltar loja diferente
        if o not in lista:
            lista.append(o)
        if len(lista) == qtd:
            break
    return lista


# ---------- HTML ----------
def _r(v):
    return ("R$ %.2f" % v).replace(".", ",")


def _esc(t):
    return html.escape(t or "", quote=True)


def _link(caminho, campanha, z):
    sep = "&" if "?" in caminho else "?"
    return f"{SITE}{caminho}{sep}z={z}&utm_source=email&utm_medium=email&utm_campaign={campanha}"


def _cartao(o, campanha, z):
    link = _link("/o/" + o["curto"], campanha, z)
    foto = o["foto_post"]
    data = o.get("data", "")[:10]
    checado = f"{data[8:10]}/{data[5:7]}" if len(data) == 10 else ""
    selo = (f'<span style="display:inline-block;background:#C6F432;color:#1A0B5C;font-size:12px;font-weight:bold;'
            f'padding:3px 8px;border-radius:999px;">-{int(round(o["desconto"]))}%</span>' if (o.get("desconto") or 0) >= 10 else "")
    de = (f'<p style="margin:0 0 2px;font-size:13px;color:#5a5480;text-decoration:line-through;">De {_r(o["preco_antigo"])}</p>'
          if o.get("preco_antigo") and o["preco_antigo"] > o["preco"] else "")
    mercado = (f'<p style="margin:0 0 6px;font-size:12px;color:#5B2EFF;font-weight:bold;">Na Magalu: {_r(o["preco_mercado"])}</p>'
               if o.get("preco_mercado") and o["preco"] < o["preco_mercado"] else "")
    return f'''<td class="col" width="50%" valign="top" style="padding:8px;">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border:1px solid #E4DDFF;border-radius:16px;">
          <tr><td style="padding:12px 12px 0;"><a href="{link}"><img src="{_esc(foto)}" width="244" alt="{_esc(o["nome"])}" style="display:block;width:100%;height:auto;border-radius:12px;"></a></td></tr>
          <tr><td style="padding:10px 14px 14px;">
            {selo}<span style="font-size:11px;color:#5a5480;"> ✓ Checado em {checado}</span>
            <p style="margin:8px 0 4px;font-size:15px;font-weight:bold;line-height:1.3;">{_esc(o["nome"][:80])}</p>
            {de}<p style="margin:0 0 6px;font-size:20px;font-weight:bold;color:#5B2EFF;">Por {_r(o["preco"])}</p>{mercado}
            <p style="margin:0 0 12px;font-size:12px;color:#5a5480;">{_esc(o.get("plataforma") or o.get("loja"))} · Código {_esc(o["curto"].upper())}</p>
            <a href="{link}" style="display:block;text-align:center;background:#5B2EFF;color:#FFFFFF;font-weight:bold;font-size:15px;text-decoration:none;padding:12px;border-radius:999px;">Ver achado</a>
          </td></tr>
        </table>
      </td>'''


def montar(t, achados, campanha, z):
    linhas = ""
    for i in range(0, len(achados), 2):
        par = achados[i:i + 2]
        celulas = "".join(_cartao(o, campanha, z) for o in par)
        if len(par) == 1:
            celulas += '<td class="col" width="50%"></td>'
        linhas += f'<tr>{celulas}</tr>'
    conteudo = ""
    if t.get("conteudo"):
        itens = "".join(
            f'<tr><td width="34" valign="top" style="font-size:18px;padding:4px 0;">✅</td>'
            f'<td style="font-size:15px;line-height:1.45;padding:4px 0;"><b>{_esc(a)}</b> — {_esc(b)}</td></tr>'
            for a, b in t["conteudo"])
        conteudo = (f'<tr><td style="padding:18px 28px 8px;" class="px"><h2 style="margin:0 0 10px;font-size:21px;color:#5B2EFF;">'
                    f'{_esc(t["conteudo_titulo"])}</h2><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">'
                    f'{itens}</table></td></tr>')
    fecho = (f'<tr><td style="padding:8px 28px 0;" class="px"><p style="margin:0;font-size:15px;line-height:1.55;">{_esc(t["fecho"])}</p></td></tr>'
             if t.get("fecho") else "")
    grupo = (f'''<tr><td style="padding:0 20px 24px;" class="px">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#1A0B5C;border-radius:16px;border-left:6px solid #C6F432;">
      <tr><td style="padding:18px 20px;">
        <p style="margin:0 0 4px;font-size:17px;font-weight:bold;color:#FFFFFF;">💬 Quer os achados na hora?</p>
        <p style="margin:0 0 12px;font-size:14px;line-height:1.45;color:#F4F1FF;">No grupo do WhatsApp o Papai manda de 3 a 5 achados, 3 vezes por dia. É de graça e você sai quando quiser.</p>
        <a href="{SITE}/zap?z={z}" style="color:#C6F432;font-weight:bold;font-size:15px;">Entrar no grupo →</a>
        <span style="color:#F4F1FF;font-size:14px;"> &nbsp;ou&nbsp; </span>
        <a href="{SITE}/tg?z={z}" style="color:#C6F432;font-weight:bold;font-size:15px;">Telegram →</a>
      </td></tr></table></td></tr>''' if t.get("grupo") else "")
    botao_link = (f"{SITE}{t['link_botao']}?z={z}" if t.get("link_botao") == "/zap"
                  else _link(t.get("link_botao", "/"), campanha, z))
    return f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_esc(t["assunto"])}</title>
<style>body{{margin:0;padding:0;background:#F4F1FF}}@media (max-width:620px){{.w{{width:100%!important}}.col{{display:block!important;width:100%!important}}.px{{padding-left:18px!important;padding-right:18px!important}}.h1{{font-size:26px!important}}}}</style>
</head><body style="margin:0;padding:0;background:#F4F1FF;">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">{_esc(t["pre"])}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#F4F1FF;"><tr><td align="center" style="padding:20px 10px;">
<table role="presentation" class="w" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;max-width:600px;background:#FFFFFF;border-radius:20px;overflow:hidden;font-family:Arial,Helvetica,sans-serif;color:#1A0B5C;">
  <tr><td style="background:#1A0B5C;padding:16px 28px;" class="px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
    <td style="vertical-align:middle;"><img src="{MASCOTE}" width="44" height="44" alt="" style="display:inline-block;vertical-align:middle;border-radius:50%;background:#F4F1FF;">
    <span style="display:inline-block;vertical-align:middle;margin-left:10px;font-size:20px;font-weight:bold;color:#FFFFFF;">papai <span style="color:#C6F432;">achou</span></span></td>
    <td align="right" style="vertical-align:middle;font-size:12px;color:#C6F432;">{_esc(t["selo"])}</td></tr></table></td></tr>
  <tr><td style="background:#5B2EFF;padding:30px 28px 26px;border-bottom:6px solid #C6F432;" class="px">
    <p style="margin:0 0 8px;font-size:15px;color:#F4F1FF;">Oi, {{{{ contact.firstname }}}}!</p>
    <h1 class="h1" style="margin:0 0 12px;font-size:30px;line-height:1.15;color:#FFFFFF;">{_esc(t["titulo"])}</h1>
    <p style="margin:0;font-size:16px;line-height:1.5;color:#F4F1FF;">{_esc(t["abertura"])}</p></td></tr>
  <tr><td style="padding:26px 20px 6px;" class="px">
    <p style="margin:0 0 14px 8px;font-size:13px;font-weight:bold;letter-spacing:1px;color:#5B2EFF;text-transform:uppercase;">{_esc(t["bloco_achados"])}</p>
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{linhas}</table></td></tr>
  {conteudo}{fecho}
  <tr><td align="center" style="padding:18px 28px 26px;" class="px">
    <a href="{botao_link}" style="display:inline-block;background:#C6F432;color:#1A0B5C;font-weight:bold;font-size:17px;text-decoration:none;padding:15px 34px;border-radius:999px;">{_esc(t["botao"])}</a></td></tr>
  {grupo}
  <tr><td style="padding:0 28px 24px;" class="px"><p style="margin:0;font-size:15px;line-height:1.5;">Até o próximo achado,<br><b>Papai Achou</b> 🔎</p>
    <p style="margin:10px 0 0;font-size:13px;color:#5a5480;">É só responder este e-mail para falar com o Papai.</p></td></tr>
  <tr><td style="background:#F4F1FF;padding:18px 28px 22px;font-size:12px;line-height:1.5;color:#5a5480;" class="px">
    <p style="margin:0 0 8px;"><b>#publi</b> Os links deste e-mail são de afiliado: você não paga nada a mais e o Papai ganha uma pequena comissão se você comprar. Preços e estoque podem mudar a qualquer momento; confira na loja antes de finalizar.</p>
    <p style="margin:0 0 8px;">Você recebe este e-mail porque se cadastrou em opapaiachou.com.br e aceitou receber ofertas. Cadastro só para maiores de 18 anos.</p>
    <p style="margin:0;"><a href="{SITE}/privacidade.html" style="color:#5B2EFF;">Política de Privacidade</a> · <a href="{{{{ unsubscribe_link }}}}" style="color:#5B2EFF;">Não quero mais receber</a> · <a href="https://www.instagram.com/opapaiachou/" style="color:#5B2EFF;">Instagram</a> · <a href="https://www.tiktok.com/@opapaiachou" style="color:#5B2EFF;">TikTok</a></p></td></tr>
</table></td></tr></table></body></html>
'''


# ---------- Geração ----------
def gerar(data=None):
    data = data or datetime.now(BRASILIA).strftime("%Y-%m-%d")
    ofertas = json.load(open(OFERTAS, encoding="utf-8"))
    pasta = os.path.join(SAIDA, data)
    os.makedirs(pasta, exist_ok=True)
    indice = {"data": data, "textos_aprovados": APROVADO, "emails": []}

    def salvar(nome, chave, t, achados, campanha, z, segmento):
        if not achados:
            return
        caminho = os.path.join(pasta, nome + ".html")
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(montar(t, achados, campanha, z))
        indice["emails"].append({
            "arquivo": f"midia/emails/{data}/{nome}.html", "email": chave, "segmento": segmento,
            "assunto": t["assunto"], "pre_cabecalho": t["pre"],
            "achados": [{"codigo": o["curto"], "nome": o["nome"][:80], "loja": o.get("loja"),
                         "preco": o["preco"], "desconto": o.get("desconto")} for o in achados]})

    # E1: uma versão por Categoria favorita + uma geral
    t = TEXTOS["e1"]
    salvar("e1-geral", "e1", t, escolher(ofertas, t["qtd"]), "onb_e1", "em-e1", "geral")
    for cat in CATEGORIAS:
        slug = regras._sem_acento(cat).lower().replace(" ", "-") if hasattr(regras, "_sem_acento") else cat.lower()
        salvar("e1-" + slug, "e1", t, escolher(ofertas, t["qtd"], {cat}), "onb_e1", "em-e1", cat)

    # E2: achados com "preço bom" (comparação com a Magalu) primeiro
    t = TEXTOS["e2"]
    salvar("e2-geral", "e2", t, escolher(ofertas, t["qtd"], foco="preco_bom"), "onb_e2", "em-e2", "geral")

    # E3: 4 lojas diferentes, marcas oficiais primeiro; lista de lojas do dia no texto
    t = dict(TEXTOS["e3"])
    achados = escolher(ofertas, t["qtd"], foco="marca")
    lojas = {o.get("loja") for o in ofertas if _ok(o)}
    grupos = [("Marketplaces", ["Shopee", "Magalu"]),
              ("Esporte", ["Nike", "adidas", "Mizuno", "Olympikus"]),
              ("Criança e casa", ["Lego", "Arno", "Shark-Ninja"]),
              ("Tecnologia e moda", ["Kabum", "Dafiti", "C&A"])]
    t["conteudo"] = [(g, ", ".join(x for x in nomes if x in lojas) + ".") for g, nomes in grupos
                     if any(x in lojas for x in nomes)]
    marcas_assunto = [o.get("loja") for o in achados if o.get("loja") in MARCAS][:3] or ["Nike", "Lego", "Kabum"]
    t["assunto"] = t["assunto"].format(marcas=", ".join(marcas_assunto))
    salvar("e3-geral", "e3", t, achados, "onb_e3", "em-e3", "geral")

    # E4: foco em presente
    t = TEXTOS["e4"]
    salvar("e4-geral", "e4", t, escolher(ofertas, t["qtd"], SEGMENTOS["presente"]), "onb_e4", "em-e4", "geral")

    # Newsletter: uma versão por lista do HubSpot
    camp = "news_" + data.replace("-", "")
    for seg, cats in SEGMENTOS.items():
        t = dict(TEXTOS["news"])
        foco = {"so-promocao": "desconto", "vip": "marca"}.get(seg, "geral")
        achados = escolher(ofertas, t["qtd"], cats, foco)
        t["assunto"] = t["assunto"].format(n=len(achados))
        salvar("news-" + seg, "news", t, achados, camp, "em-news", seg)

    with open(os.path.join(pasta, "indice.json"), "w", encoding="utf-8") as f:
        json.dump(indice, f, ensure_ascii=False, indent=1)
    return pasta, indice


if __name__ == "__main__":
    d = sys.argv[sys.argv.index("--data") + 1] if "--data" in sys.argv else None
    pasta, ind = gerar(d)
    print(f"{len(ind['emails'])} e-mails em {pasta} · textos aprovados: {ind['textos_aprovados']}")
    for e in ind["emails"]:
        print(f"  {e['arquivo'].split('/')[-1]:28} {e['assunto'][:60]:60} " + ", ".join(a["loja"] or "" for a in e["achados"]))
