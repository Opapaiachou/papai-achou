"""Guarda uma cópia leve da foto de cada oferta no repositório.

Para o botão "Postar no Canal" mandar foto + texto juntos, o celular precisa baixar a foto.
Algumas lojas (Magalu) não deixam outro site baixar a imagem, então o robô baixa aqui,
diminui (até 800 px, JPEG) e salva em dados/fotos. A Central de Postagem lê pelo
raw.githubusercontent.com, que libera o download para qualquer site.
"""

import hashlib
import io
import os
import time
from urllib.parse import urlparse

import requests

PASTA = os.path.join(os.path.dirname(os.path.dirname(__file__)), "dados", "fotos")
URL_PUBLICA = "https://raw.githubusercontent.com/Opapaiachou/papai-achou/main/dados/fotos/{arquivo}"
LADO_MAXIMO = 800
CABECALHOS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/131.0 Safari/537.36",
    "Referer": "https://www.magazinevoce.com.br/",
}


# Proteção da rodada: se um site de imagens começa a recusar tudo (a Magalu passou a responder 403
# para o GitHub em 07/12), o robô para de insistir nele até a próxima rodada. Sem isso, 3 tentativas
# com pausa para centenas de fotos estouravam o limite de 20 minutos do workflow.
FALHAS_PARA_DESISTIR = 4          # falhas seguidas no mesmo site
TEMPO_MAXIMO_FOTOS = 240          # segundos por rodada baixando fotos novas
_falhas_seguidas = {}
_bloqueados = set()
_inicio = None
REFERERS = ("https://www.magazinevoce.com.br/", "https://www.magazineluiza.com.br/", None)


def _site(url):
    return urlparse(url).netloc.lower()


def nome_arquivo(chave):
    return hashlib.sha1(str(chave).encode("utf-8")).hexdigest()[:16] + ".jpg"


def garantir(chave, url):
    """Baixa e salva a foto se ainda não existir. Devolve o endereço público ou None se falhar."""
    if not url or not url.startswith("http"):
        return None
    arquivo = nome_arquivo(chave)
    caminho = os.path.join(PASTA, arquivo)
    if not os.path.exists(caminho):
        from PIL import Image
        global _inicio
        site = _site(url)
        if site in _bloqueados:
            return None
        if _inicio is None:
            _inicio = time.monotonic()
        if time.monotonic() - _inicio > TEMPO_MAXIMO_FOTOS:
            return None
        ultimo_erro = None
        for tentativa, referer in enumerate(REFERERS):
            try:
                time.sleep(0.2 + tentativa * 0.8)
                cabecalhos = dict(CABECALHOS)
                if referer:
                    cabecalhos["Referer"] = referer
                else:
                    cabecalhos.pop("Referer", None)
                resposta = requests.get(url, headers=cabecalhos, timeout=12)
                resposta.raise_for_status()
                imagem = Image.open(io.BytesIO(resposta.content)).convert("RGB")
                imagem.thumbnail((LADO_MAXIMO, LADO_MAXIMO))
                os.makedirs(PASTA, exist_ok=True)
                imagem.save(caminho, "JPEG", quality=85, optimize=True)
                ultimo_erro = None
                break
            except Exception as erro:  # foto com problema não derruba a rodada
                ultimo_erro = erro
        if ultimo_erro is not None:
            _falhas_seguidas[site] = _falhas_seguidas.get(site, 0) + 1
            if _falhas_seguidas[site] >= FALHAS_PARA_DESISTIR:
                _bloqueados.add(site)
                print(f"Aviso: {site} recusou {FALHAS_PARA_DESISTIR} fotos seguidas ({ultimo_erro}); "
                      f"parei de baixar fotos desse site nesta rodada.")
            else:
                print(f"Aviso: não consegui guardar a foto de {chave}: {ultimo_erro}")
            return None
        _falhas_seguidas[site] = 0
    return URL_PUBLICA.format(arquivo=arquivo)


def limpar(chaves_ativas):
    """Apaga as fotos de ofertas que já saíram da vitrine (o repositório não cresce sem fim)."""
    if not os.path.isdir(PASTA):
        return
    manter = {nome_arquivo(c) for c in chaves_ativas}
    for arquivo in os.listdir(PASTA):
        if arquivo.endswith(".jpg") and arquivo not in manter:
            os.remove(os.path.join(PASTA, arquivo))
