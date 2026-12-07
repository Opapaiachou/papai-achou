"""Busca ofertas na loja do Papai Achou no Magalu (Influenciador Magalu).

O link de afiliado do Magalu é o próprio endereço do produto dentro da loja do divulgador
(magazinevoce.com.br/magazineopapaiachou/...). A página de busca da loja traz os produtos
com preço, preço "de", preço no Pix, nota e número de avaliações, então o robô consegue
buscar e montar as ofertas sozinho, sem planilha.
"""

import json
import re
import time
from datetime import datetime

import requests

from robo import config

BASE = "https://www.magazinevoce.com.br"
CABECALHOS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/131.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "pt-BR,pt;q=0.9",
}

# Freio da rodada: se a Magalu começa a recusar ou segurar as conexões do GitHub (07/12 ela passou a
# responder 403 nas fotos e a demorar nas buscas), o robô desiste dela até a próxima rodada em vez de
# esperar 30 s por pedido e estourar o limite de 20 minutos do workflow.
TEMPO_RESPOSTA = 15
FALHAS_PARA_DESISTIR = 3
_falhas_seguidas = 0
BLOQUEADA = False


class MagaluFora(Exception):
    pass


def _pedir(sessao, url, **extra):
    global _falhas_seguidas, BLOQUEADA
    if BLOQUEADA:
        raise MagaluFora("Magalu desligada nesta rodada (falhas seguidas)")
    try:
        resposta = sessao.get(url, headers=CABECALHOS, timeout=TEMPO_RESPOSTA, **extra)
        if resposta.status_code in (403, 429) or resposta.status_code >= 500:
            resposta.raise_for_status()
    except Exception:
        _falhas_seguidas += 1
        if _falhas_seguidas >= FALHAS_PARA_DESISTIR and not BLOQUEADA:
            BLOQUEADA = True
            print(f"Aviso Magalu: {FALHAS_PARA_DESISTIR} falhas seguidas; parei de consultar a Magalu nesta rodada.")
        raise
    _falhas_seguidas = 0
    return resposta


def _num(valor):
    try:
        return float(valor)
    except (TypeError, ValueError):
        return None


def _produtos_da_pagina(html):
    achado = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
    if not achado:
        return []
    dados = json.loads(achado.group(1))
    try:
        return dados["props"]["pageProps"]["data"]["search"]["products"] or []
    except (KeyError, TypeError):
        return []


def converter(produto, categoria):
    """Produto do Magalu -> mesmo formato que o robô usa para a Shopee."""
    preco_info = produto.get("price") or {}
    de = _num(preco_info.get("price"))                       # preço "de"
    por = _num(preco_info.get("bestPrice")) or _num(preco_info.get("fullPrice"))
    if not por:
        return None
    desconto = round((1 - por / de) * 100) if de and de > por else None
    nota = (produto.get("rating") or {}).get("score")
    avaliacoes = (produto.get("rating") or {}).get("count")
    foto = (produto.get("image") or "").replace("{w}x{h}", "618x463")
    caminho = produto.get("path") or produto.get("url") or ""
    return {
        "itemId": produto.get("id"),
        "shopId": "magalu",
        "productName": produto.get("title") or "",
        "priceMin": por,
        "priceDiscountRate": desconto,
        "_precoAntigo": de if de and de > por else None,
        "_formaPreco": preco_info.get("paymentMethodDescription") or "",
        "ratingStar": nota,
        "sales": None,                       # o Magalu não informa unidades vendidas
        "_avaliacoes": avaliacoes,
        "commissionRate": None,              # comissão do Magalu depende da categoria (até 12%)
        "commission": None,
        "imageUrl": foto,
        "productLink": BASE + caminho,
        "offerLink": BASE + caminho,         # já é o link da loja do divulgador
        "shopName": "Magalu",
        "shopType": [],
        "_categoria": categoria,
        "_plataforma": "Magalu",
        "_disponivel": produto.get("available", True),
    }


def buscar(palavra, categoria, sessao=None):
    sessao = sessao or requests.Session()
    url = f"{BASE}/{config.MAGALU_LOJA}/busca/{requests.utils.quote(palavra)}/"
    resposta = _pedir(sessao, url)
    resposta.raise_for_status()
    nos = []
    for produto in _produtos_da_pagina(resposta.text):
        no = converter(produto, categoria)
        if no and no["_disponivel"]:
            nos.append(no)
    return nos


def coletar():
    sessao = requests.Session()
    nos, falhas = [], 0
    buscas = dict(config.PALAVRAS_CHAVE)
    if datetime.now().strftime("%Y-%m-%d") <= getattr(config, "NATAL_ATE", ""):
        for palavra, categoria in config.PALAVRAS_NATAL.items():
            buscas.setdefault(palavra, categoria)
    for palavra, categoria in buscas.items():
        if BLOQUEADA:
            falhas += 1
            continue
        try:
            achados = buscar(palavra, categoria, sessao)
            nos += achados
        except Exception as erro:  # uma palavra com problema não derruba a rodada
            falhas += 1
            print(f"Aviso Magalu: falha ao buscar '{palavra}': {erro}")
        time.sleep(config.MAGALU_PAUSA)
    print(f"Magalu: {len(nos)} produtos lidos em {len(buscas)} buscas ({falhas} falhas).")
    return nos


def disponivel(link, sessao=None):
    """Confere se o produto do Magalu ainda está à venda: False (saiu), True (à venda) ou None (não deu para saber)."""
    sessao = sessao or requests.Session()
    try:
        resposta = _pedir(sessao, link, allow_redirects=True)
    except Exception:
        return None
    if resposta.status_code in (404, 410):
        return False
    if resposta.status_code != 200:
        return None
    achado = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', resposta.text, re.S)
    if not achado:
        return None
    try:
        dados = json.loads(achado.group(1))["props"]["pageProps"]["data"]
        produto = dados.get("product") or {}
    except (KeyError, TypeError, ValueError):
        return None
    if not produto:
        return False if "/busca/" in resposta.url or resposta.url.rstrip("/").endswith(config.MAGALU_LOJA) else None
    if produto.get("available") is False:
        return False
    return True


if __name__ == "__main__":
    # Teste rápido: python -m robo.magalu
    teste = buscar("garrafa termica", "Casa e cozinha")
    print(f"{len(teste)} produtos")
    for no in teste[:5]:
        print(no["productName"][:60], "|", no["priceMin"], "| de", no["_precoAntigo"], "|", no["ratingStar"],
              f"({no['_avaliacoes']})", "|", no["offerLink"])
