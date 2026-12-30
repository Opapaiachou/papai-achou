"""Grava as ofertas escolhidas no arquivo que o site da vitrine lê (docs/ofertas.json)."""

import json
import os
import time
from datetime import datetime, timedelta, timezone

from robo import cartao, awin, config, curadoria, fotos, links, post, regras, semelhanca

TEMPO_CARTOES = 5 * 60  # segundos por rodada fazendo os cartões que faltam

ARQUIVO = os.path.join(os.path.dirname(os.path.dirname(__file__)), "docs", "ofertas.json")
# Vagas guardadas para as marcas da Awin (Nike, adidas, Mizuno, LEGO...): sem isso, as 80 novas de
# Shopee/Magalu por rodada empurravam as marcas para fora do site em menos de um dia.
# 08/12: metade da vitrine é das marcas, repartida em rodízio (uma marca não ocupa as vagas das outras),
# para a página inicial mostrar variedade de lojas e marcas, não só Shopee e Magalu.
MARCAS_MAXIMO = 150
CAMPOS = ("chave", "preco", "preco_antigo", "desconto", "preco_mercado", "loja_mercado", "nota", "vendas", "avaliacoes", "forma_preco", "categoria", "loja",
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


def conferir(antigas, vivos, limite_magalu=None):
    """Tira do site o que saiu do ar ou deixou de ser oferta.
    vivos: {chave: preço de hoje} de tudo que as lojas mostraram nesta rodada."""
    from robo import magalu
    limite_magalu = config.CONFERIR_MAGALU_POR_RODADA if limite_magalu is None else limite_magalu
    ficam, motivos, checados = [], {}, 0
    # Os mais antigos primeiro na fila do Magalu (são os que mais chance têm de ter acabado).
    for item in sorted(antigas, key=lambda o: o.get("data", "")):
        chave, preco = item.get("chave") or "", item.get("preco") or 0
        hoje = vivos.get(chave)
        if chave.startswith("awin-") and chave in awin.CONFERIR:
            hoje = awin.ENCONTRADOS.get(chave)
            merchant = chave.split("-")[1]
            if hoje is None and merchant in awin.MARCAS_LIDAS:
                motivos["saiu do feed da marca"] = motivos.get("saiu do feed da marca", 0) + 1
                continue
        if hoje:
            if preco and hoje > preco * 1.10:
                motivos["preço subiu"] = motivos.get("preço subiu", 0) + 1
                continue
            if hoje < preco:
                item["preco"] = hoje
        elif chave.startswith("magalu-") and checados < limite_magalu:
            checados += 1
            if magalu.disponivel(item.get("link") or "") is False:
                motivos["indisponível no Magalu"] = motivos.get("indisponível no Magalu", 0) + 1
                continue
        ficam.append(item)
    if motivos:
        print("Conferência da vitrine: saíram " + ", ".join(f"{v} por {k}" for k, v in motivos.items())
              + f" ({checados} páginas do Magalu checadas).")
    return ficam


def _rodizio(itens, limite):
    """Até `limite` itens, um de cada marca por vez (cada marca na ordem em que veio: os mais novos primeiro)."""
    filas = {}
    for o in itens:
        filas.setdefault(o.get("plataforma") or "", []).append(o)
    filas, saida = list(filas.values()), []
    while len(saida) < limite and any(filas):
        for f in filas:
            if f and len(saida) < limite:
                saida.append(f.pop(0))
    return saida


def atualizar(escolhidas, arquivo=ARQUIVO, agora=None, vivos=None):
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
    if vivos is not None:
        antigas = conferir(antigas, vivos)
    todas = [o for o in novas + antigas if o.get("chave") not in regras.CHAVES_BLOQUEADAS]
    todas = sorted(todas, key=lambda o: o.get("data", ""), reverse=True)
    unicas = semelhanca.sem_repetidos(todas)
    # Marcas (Awin) têm vaga garantida até MARCAS_MAXIMO; o resto do limite vai para os mais novos.
    marcas = _rodizio([o for o in unicas if str(o.get("chave", "")).startswith("awin-")], MARCAS_MAXIMO)
    guardadas = {o.get("chave") for o in marcas}
    demais = [o for o in unicas if o.get("chave") not in guardadas][: config.VITRINE_MAXIMO - len(marcas)]
    lista = sorted(marcas + demais, key=lambda o: o.get("data", ""), reverse=True)

    # Central de Postagem: cada oferta com o post pronto e o CARTÃO do Papai Achou (padrão de tudo que é
    # compartilhado). Os cartões que faltam são feitos aqui, com limite de tempo; o resto fica para a próxima rodada.
    inicio = time.monotonic()
    for item in lista:
        item["post"] = post.texto_canal(item)  # sempre no modelo atual, inclusive os achados antigos
        item["curto"] = links.codigo(item["chave"])  # /o/<código> no site
        if not item.get("foto_post"):
            item["foto_post"] = fotos.garantir(item["chave"], item.get("foto"))
        card = os.path.join(cartao.PASTA, cartao.nome_arquivo(item))
        if not os.path.exists(card) and item.get("foto_post") and time.monotonic() - inicio < TEMPO_CARTOES:
            cartao.garantir(item)
        if os.path.exists(card):
            item["foto_card"] = cartao.URL_PUBLICA.format(arquivo=os.path.basename(card))
        else:
            item.pop("foto_card", None)
    com = sum(1 for o in lista if o.get("foto_card"))
    print(f"Cartões da vitrine: {com} de {len(lista)} achados com cartão ({len(lista) - com} sem foto: não vão para a Central).")
    fotos.limpar(o["chave"] for o in lista)
    links.gerar(lista)  # códigos dos links curtos opapaiachou.com.br/o/... (dados/links_curtos.json)

    os.makedirs(os.path.dirname(arquivo), exist_ok=True)
    with open(arquivo, "w", encoding="utf-8") as f:
        json.dump(lista, f, ensure_ascii=False, indent=1)
    return lista


# ---------- Páginas de marca ----------
# O catálogo completo de cada marca vai para o ramo "catalogo" (robo/catalogo.py), lido só pela página marca.html.
# dados/marcas-lista.json: só os nomes das marcas, para o menu "Marca" da vitrine (arquivo leve).
PASTA_DADOS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "dados")
ARQUIVO_LISTA_MARCAS = os.path.join(PASTA_DADOS, "marcas-lista.json")


def salvar_marcas(catalogo_awin, arquivo_lista=ARQUIVO_LISTA_MARCAS, ofertas=ARQUIVO):
    """Publica o catálogo das marcas e atualiza a lista de nomes do menu."""
    from robo import catalogo
    indice = catalogo.publicar({marca: awin.catalogo_da_marca(marca) for marca in (catalogo_awin or {})})
    nomes = set((indice or {}).get("marcas", {})) | set(_carregar(arquivo_lista))
    nomes |= {o.get("plataforma") for o in _carregar(ofertas) if o.get("plataforma")}
    with open(arquivo_lista, "w", encoding="utf-8") as f:
        json.dump(sorted(nomes, key=lambda n: semelhanca._sem_acento(n.lower())), f, ensure_ascii=False)
    return indice
