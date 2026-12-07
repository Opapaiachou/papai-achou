"""Preço bom sem desconto alto: compara o produto com a mesma busca em outra loja (Magalu).

Usado para produtos de marca da Awin que não estão em promoção. Se o nosso preço for o menor
entre os anúncios parecidos encontrados na outra loja, o produto entra no site como "preço bom",
mostrando quanto custa lá ("Na Magalu: R$ X"). Nada é inventado: o preço de comparação é o
menor preço encontrado na busca, conferido na rodada.
"""
import json
import os
import random
import re
import statistics
import time
import unicodedata
from datetime import date

import requests

from robo import magalu, semelhanca

ARQUIVO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dados", "mercado.json")
CHECAGENS_POR_RODADA = 45     # buscas na Magalu por rodada (cada uma ~1 s)
TEMPO_MAXIMO = 120            # segundos por rodada nesta etapa (a rodada tem limite de 20 min)
VALIDADE_DIAS = 3              # depois disso o preço da outra loja é buscado de novo
FOLGA = 0.97                   # nosso preço precisa ser pelo menos 3% menor que o menor preço da outra loja
MINIMO_ANUNCIOS = 2            # anúncios parecidos necessários na outra loja
CANDIDATOS_POR_MARCA = 12      # sorteio por marca a cada rodada (o feed tem milhares)
VAZIAS = {"de", "da", "do", "com", "para", "e", "em", "a", "o", "kit", "original", "novo", "nova", "masculino", "feminino",
          "unissex", "infantil", "adulto", "tamanho", "tam", "cor"}


def _sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def termo_busca(nome):
    """Primeiras palavras que identificam o produto (marca + modelo), sem tamanho/cor no fim."""
    palavras = [p for p in re.findall(r"[\wÀ-ú.]+", nome) if _sem_acento(p.lower()) not in VAZIAS]
    while palavras and re.fullmatch(r"\d{2}", palavras[-1]) and 30 <= int(palavras[-1]) <= 48:
        palavras.pop()  # numeração de calçado no fim do nome
    return " ".join(palavras[:6])


def _carregar():
    try:
        with open(ARQUIVO, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def _salvar(dados):
    hoje = date.today()
    dados = {k: v for k, v in dados.items() if (hoje - date.fromisoformat(v["em"])).days <= 10}
    os.makedirs(os.path.dirname(ARQUIVO), exist_ok=True)
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False)


def _marca(nome):
    return _sem_acento(nome.split()[0].lower()) if nome else ""


def referencia(nome, sessao):
    """Menor preço de anúncios parecidos na Magalu (ou None se não achou o suficiente)."""
    termo = termo_busca(nome)
    if len(termo.split()) < 2:
        return None
    try:
        achados = magalu.buscar(termo, "", sessao)
    except Exception as erro:
        print(f"Mercado: busca falhou ({termo}): {erro}")
        return None
    marcas = {_sem_acento(w.lower()) for w in nome.split()[:4]}
    precos = []
    for no in achados[:24]:
        titulo = no.get("productName") or ""
        if not semelhanca.parecidos(nome, titulo, 0.6):
            continue
        if not marcas & {_sem_acento(w.lower()) for w in titulo.split()}:
            continue
        try:
            p = float(no.get("priceMin") or 0)
        except (TypeError, ValueError):
            continue
        if p > 0:
            precos.append((p, titulo))
    if len(precos) < MINIMO_ANUNCIOS:
        return None
    precos.sort()
    return {"minimo": round(precos[0][0], 2), "mediana": round(statistics.median(p for p, _ in precos), 2),
            "n": len(precos), "titulo": precos[0][1][:80], "loja": "Magalu"}


def aprovar(candidatos):
    """candidatos: nós da Awin sem promoção. Devolve os que estão mais baratos que na Magalu, já marcados."""
    if not candidatos:
        return []
    cache = _carregar()
    hoje = date.today()
    por_marca = {}
    for no in candidatos:
        por_marca.setdefault(no.get("shopName") or "?", []).append(no)
    escolhidos = []
    rnd = random.Random(hoje.toordinal())
    for marca, lista in por_marca.items():
        rnd.shuffle(lista)
        escolhidos += lista[:CANDIDATOS_POR_MARCA]
    sessao = requests.Session()
    aprovados, buscas = [], 0
    inicio = time.monotonic()
    for no in escolhidos:
        chave = f"awin-{no['shopId']}-{no['itemId']}"
        item = cache.get(chave)
        if not item or (hoje - date.fromisoformat(item["em"])).days > VALIDADE_DIAS:
            if buscas >= CHECAGENS_POR_RODADA or magalu.BLOQUEADA or time.monotonic() - inicio > TEMPO_MAXIMO:
                continue
            buscas += 1
            item = {"em": hoje.isoformat(), "ref": referencia(no["productName"], sessao)}
            cache[chave] = item
        ref = item.get("ref")
        if ref and float(no["priceMin"]) <= ref["minimo"] * FOLGA:
            no["_precoMercado"] = ref["minimo"]
            no["_lojaMercado"] = ref["loja"]
            no["priceDiscountRate"] = None
            no["_precoAntigo"] = None
            aprovados.append(no)
    _salvar(cache)
    print(f"Mercado: {buscas} buscas na Magalu, {len(aprovados)} produtos de marca com preço melhor que lá.")
    return aprovados
