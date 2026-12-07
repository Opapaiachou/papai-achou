"""Variedade da Central de Postagem (opapaiachou.com.br/postar.html): TODAS as marcas, com e sem desconto.

A vitrine (docs/ofertas.json) só traz ofertas com desconto, e quase todas Shopee/Magalu. Este módulo lê o
catálogo completo das marcas (ramo "catalogo": marcas/indice.json + marcas/<slug>/<n>.json, publicado pelo
robô) e separa, de cada marca, POR_MARCA_DESCONTO produtos com desconto + POR_MARCA_CHEIO de preço cheio
(rodízio diário, sem repetidos, sem produto bloqueado, só com foto). Cada item sai no padrão Papai Achou:
texto do grupo (post.texto_canal), link curto /o/<código> e o CARTÃO da marca (cartao.garantir).

Saídas:
- dados/compartilhar.json: a lista que a Central de Postagem mistura com as ofertas;
- dados/compartilhar_links.json: código curto -> link de afiliado (30 dias), lido pela docs/404.html.

Roda no fim de cada rodada do robô (robo/main.py). A escolha é fixa no dia, então os cartões feitos na
primeira rodada servem para as outras; só a primeira do dia gasta tempo baixando fotos.
"""

import hashlib
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone

import requests

from robo import cartao, fotos, links, post, regras, semelhanca

RAIZ = os.path.dirname(os.path.dirname(__file__))
SAIDA = os.path.join(RAIZ, "dados", "compartilhar.json")
REGISTRO = os.path.join(RAIZ, "dados", "compartilhar_links.json")
CATALOGO = "https://raw.githubusercontent.com/Opapaiachou/papai-achou/catalogo/marcas/"
POR_MARCA_DESCONTO = 12
POR_MARCA_CHEIO = 12
PRECO_MIN, PRECO_MAX = 20, 1500
DIAS_LINKS = 30
TEMPO_CARTOES = 5 * 60           # segundos gerando cartões (fotos novas) por rodada
BRASILIA = timezone(timedelta(hours=-3))


def _ler_json(caminho, padrao):
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return padrao


def _gravar(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)


def baixar_catalogo(pasta_local=None):
    """marca -> lista de produtos. pasta_local: cópia do ramo catalogo (para rodar sem internet)."""
    def pegar(rel):
        if pasta_local:
            return _ler_json(os.path.join(pasta_local, rel), None)
        r = requests.get(CATALOGO + rel, timeout=60)
        r.raise_for_status()
        return r.json()

    indice = pegar("indice.json") or {}
    saida = {}
    for marca, info in (indice.get("marcas") or {}).items():
        itens = []
        for n in range(1, int(info.get("partes") or 1) + 1):
            try:
                parte = pegar(f"{info['slug']}/{n}.json") or []
            except Exception as erro:
                print(f"Aviso catálogo {marca} parte {n}: {erro}")
                continue
            for l in parte:
                itens.append({"chave": l[0], "nome": l[1], "preco": l[2], "preco_antigo": l[3], "desconto": l[4] or 0,
                              "categoria": l[5] or "Outros", "foto": l[6], "link": l[7], "plataforma": marca, "loja": marca})
        saida[marca] = itens
    return saida


def _ordem_do_dia(dia, chave):
    return hashlib.sha1(f"{dia}|{chave}".encode("utf-8")).hexdigest()


def escolher(catalogo, chaves_site=(), dia=None):
    """De cada marca: até POR_MARCA_DESCONTO com desconto (10%+) e POR_MARCA_CHEIO de preço cheio."""
    dia = dia or datetime.now(BRASILIA).date().isoformat()
    site = set(chaves_site or ())
    escolhidos = []
    for marca, itens in sorted(catalogo.items()):
        com, sem = [], []
        for o in itens:
            if o["chave"] in site or not o.get("foto") or not o.get("link"):
                continue
            if not PRECO_MIN <= (o.get("preco") or 0) <= PRECO_MAX or regras.motivo_bloqueio(o["nome"]):
                continue
            antigo = o.get("preco_antigo") or 0
            if antigo > o["preco"] and (o.get("desconto") or 0) >= 10:
                com.append(o)
            else:
                sem.append(dict(o, preco_antigo=None, desconto=0, preco_cheio=True))
        for grupo, qtd in ((com, POR_MARCA_DESCONTO), (sem, POR_MARCA_CHEIO)):
            # "Outros" (categoria desconhecida) vai para o fim; o resto em rodízio diário.
            grupo.sort(key=lambda o: ((o.get("categoria") or "Outros") == "Outros", _ordem_do_dia(dia, o["chave"])))
            escolhidos += semelhanca.sem_repetidos(grupo[: qtd * 8])[:qtd]  # só o começo: comparar 18 mil é lento
        print(f"{marca}: {len(com)} com desconto e {len(sem)} de preço cheio no catálogo.")
    return escolhidos


def montar(catalogo, chaves_site=(), com_cartao=True, agora=None):
    agora = agora or datetime.now(timezone.utc)
    itens = escolher(catalogo, chaves_site)
    # As fotos têm um limite de tempo por rodada (fotos.py); aqui ganham mais TEMPO_CARTOES só para esta etapa.
    ja_usado = time.monotonic() - fotos._inicio if getattr(fotos, "_inicio", None) else 0
    fotos.TEMPO_MAXIMO_FOTOS = ja_usado + TEMPO_CARTOES
    inicio = time.monotonic()
    saida = []
    for o in itens:
        o = dict(o, data=agora.isoformat(), curto=links.codigo(o["chave"]), compartilhar=True)
        o["post"] = post.texto_canal(o)
        if com_cartao and time.monotonic() - inicio < TEMPO_CARTOES:
            card = cartao.garantir(o)
            if card:
                o["foto_card"] = card
                foto = fotos.garantir(o["chave"], o.get("foto"))
                if foto:
                    o["foto_post"] = foto
        saida.append(o)
    return saida


def registrar_links(itens, agora=None):
    agora = agora or datetime.now(timezone.utc)
    reg = _ler_json(REGISTRO, {})
    for o in itens:
        reg[o["curto"]] = {"link": o["link"], "loja": o["plataforma"], "nome": (o.get("nome") or "")[:90],
                           "preco": o.get("preco"), "quando": agora.isoformat()}
    limite = (agora - timedelta(days=DIAS_LINKS)).isoformat()
    reg = {c: d for c, d in reg.items() if d.get("quando", "") >= limite}
    _gravar(REGISTRO, reg)


def rodar(pasta_local=None, com_cartao=True):
    catalogo = baixar_catalogo(pasta_local)
    if not catalogo:
        print("Catálogo das marcas vazio; mantive a lista anterior.")
        return []
    site = {o.get("chave") for o in _ler_json(os.path.join(RAIZ, "docs", "ofertas.json"), [])}
    itens = montar(catalogo, site, com_cartao=com_cartao)
    if not itens:
        print("Nenhum produto escolhido; mantive a lista anterior.")
        return []
    if com_cartao:  # padrão: na Central só vai o que tem o cartão do Papai Achou
        sem = sum(1 for o in itens if not o.get("foto_card"))
        itens = [o for o in itens if o.get("foto_card")]
        if sem:
            print(f"Central de Postagem: {sem} produtos sem cartão ficaram de fora.")
    registrar_links(itens)
    _gravar(SAIDA, itens)
    cartoes = sum(1 for o in itens if o.get("foto_card"))
    print(f"Central de Postagem: {len(itens)} produtos de {len({o['plataforma'] for o in itens})} marcas "
          f"({sum(1 for o in itens if o.get('preco_cheio'))} de preço cheio), {cartoes} com cartão.")
    return itens


if __name__ == "__main__":
    pasta = None
    if "--local" in sys.argv:
        pasta = sys.argv[sys.argv.index("--local") + 1]
    rodar(pasta, com_cartao="--sem-cartao" not in sys.argv)
