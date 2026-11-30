"""Grava as ofertas escolhidas no arquivo que o site da vitrine lê (docs/ofertas.json)."""

import json
import os
from datetime import datetime, timedelta, timezone

from robo import awin, config, curadoria, fotos, links, post, semelhanca

ARQUIVO = os.path.join(os.path.dirname(os.path.dirname(__file__)), "docs", "ofertas.json")
CAMPOS = ("chave", "preco", "preco_antigo", "desconto", "nota", "vendas", "avaliacoes", "forma_preco", "categoria", "loja",
          "foto", "link")


def _carregar(arquivo):
    if not os.path.exists(arquivo):
        return []
    with open(arquivo, encoding="utf-8") as f:
        return json.load(f)


def chaves_atuais(arquivo=ARQUIVO):
    """Chaves dos achados que já estão no site."""
    return {o.get("chave") for o in _carregar(arquivo)}


def _revisar_antiga(item):
    """Aplica as regras atuais aos achados que já estavam no site. Devolve None se não vale mais."""
    link = item.get("link") or ""
    if "shope.ee/an_redir" in link and "affiliate_id=" not in link:
        from robo import shopee_feed
        novo = shopee_feed.com_afiliado(link)
        if not novo:
            return None  # link da Shopee sem o ID de afiliado: sai do site
        item["link"] = novo
    if "awin1.com" in (item.get("link") or ""):
        if (item.get("desconto") or 0) > awin.DESCONTO_MAXIMO_AWIN:
            return None  # desconto inflado: sai do site
        item["categoria"] = curadoria.categoria_final(item.get("nome"), awin.categoria_de(item.get("nome")) or item.get("categoria"))
    else:
        item["categoria"] = curadoria.categoria_final(item.get("nome"), item.get("categoria"))
    return item


def atualizar(escolhidas, arquivo=ARQUIVO, agora=None):
    agora = agora or datetime.now(timezone.utc)
    novas = []
    for oferta in escolhidas:
        item = {campo: oferta.get(campo) for campo in CAMPOS}
        item["nome"] = post._limpar_nome(oferta["nome"], limite=80)
        item["plataforma"] = oferta.get("plataforma") or "Shopee"
        item["data"] = agora.isoformat()
        item["post"] = post.texto_canal(oferta)  # texto pronto para o Canal do WhatsApp
        novas.append(item)

    chaves_novas = {o["chave"] for o in novas}
    limite = (agora - timedelta(days=config.VITRINE_DIAS)).isoformat()
    atuais = _carregar(arquivo)
    # Quem já estava no site guarda a data em que entrou: o preço atualiza, mas não vira "Novo" de novo
    # e sai depois de VITRINE_DIAS, abrindo vaga para achados novos.
    entrada = {o.get("chave"): o.get("data") for o in atuais}
    for item in novas:
        if entrada.get(item["chave"]):
            item["data"] = entrada[item["chave"]]
    novas = [o for o in novas if o.get("data", "") >= limite]
    antigas = [o for o in atuais if o.get("chave") not in chaves_novas and o.get("data", "") >= limite]
    antigas = [o for o in map(_revisar_antiga, antigas) if o]
    todas = sorted(novas + antigas, key=lambda o: o.get("data", ""), reverse=True)
    lista = semelhanca.sem_repetidos(todas)[: config.VITRINE_MAXIMO]

    # Central de Postagem: cada oferta com o post pronto e uma foto que o celular consegue baixar.
    for item in lista:
        item["post"] = post.texto_canal(item)  # sempre no modelo atual, inclusive os achados antigos
        item["curto"] = links.codigo(item["chave"])  # /o/<código> no site
        if not item.get("foto_post"):
            item["foto_post"] = fotos.garantir(item["chave"], item.get("foto"))
    fotos.limpar(o["chave"] for o in lista)
    links.gerar(lista)  # códigos dos links curtos opapaiachou.com.br/o/... (dados/links_curtos.json)

    os.makedirs(os.path.dirname(arquivo), exist_ok=True)
    with open(arquivo, "w", encoding="utf-8") as f:
        json.dump(lista, f, ensure_ascii=False, indent=1)
    return lista
