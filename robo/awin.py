"""Ofertas das marcas da Awin (feed oficial de produtos).

Como funciona:
- Na Awin, cada marca aprovada pode liberar um "feed de produtos" (lista com preço, preço antigo,
  foto, estoque e o link de afiliado já pronto, o campo aw_deep_link).
- Em Ferramentas > Crie um Feed, no topo, fica o link "Download da Lista de Feed" (feedList).
  Esse link tem a sua chave, então ele fica guardado como segredo AWIN_FEED_URL no GitHub
  (o repositório é público). Com ele o robô descobre sozinho as marcas aprovadas no Brasil:
  cada marca nova aprovada entra na rodada seguinte, sem mexer em nada.
- Feed parado há mais de DIAS_FEED_MAXIMO dias fica de fora (preço velho não vai para o site).
- O robô baixa o feed, fica só com o que tem desconto de verdade, está em estoque e cabe no
  nosso nicho, e entrega no mesmo formato das outras lojas.
"""

import csv
import gzip
import html
import io
import os
import re
import unicodedata
from datetime import datetime, timedelta

import requests

from robo import config, mercado, monitor

# Até quantos produtos de cada marca entram por rodada (para a vitrine não virar uma loja só).
POR_MARCA = 20
# Marcas cujo feed muitas vezes traz o "preço de" igual ao preço atual (ou não traz): nesses casos o robô
# anota o preço todo dia e o produto vira oferta quando cai de verdade frente ao nosso histórico.
# (C&A e Dafiti ficam de fora desse acompanhamento: são centenas de milhares de produtos.)
MARCAS_ACOMPANHADAS = ("nike", "adidas", "mizuno", "olympikus", "lego", "kabum")
# Conferência da vitrine: o main preenche CONFERIR com as chaves da Awin que estão no site; a leitura do
# feed devolve em ENCONTRADOS o preço de hoje de cada uma (em estoque) e em MARCAS_LIDAS as marcas lidas inteiras.
CONFERIR = set()
ENCONTRADOS = {}
MARCAS_LIDAS = set()
# Catálogo das páginas de marca: TODOS os produtos da marca em estoque, com ou sem desconto.
# Só aparece na página de cada marca (robo/catalogo.py publica no ramo "catalogo"); a vitrine de ofertas
# continua só com descontos reais. Marcas gigantes (Dafiti, C&A) têm centenas de milhares de produtos:
# acima de CATALOGO_MAXIMO por marca, ficam primeiro os com desconto (para a página abrir no celular).
CATALOGO = {}               # marca -> {"com": [...], "sem": [...], "vistos": set()}
CATALOGO_MAXIMO = 20000


def _guardar_no_catalogo(linha):
    """Guarda a linha no catálogo da marca (preço cheio ou com desconto), sem passar pelo filtro de oferta."""
    por, de = precos_da_linha(linha)
    if not por or por <= 0:
        return
    if str(linha.get("in_stock", "1")).strip().lower() in ("0", "false", "no", "nao", "não"):
        return
    if (linha.get("currency") or "BRL").upper() != "BRL" or not linha.get("aw_deep_link"):
        return
    nome = html.unescape(linha.get("product_name") or "").strip()
    marca = html.unescape(linha.get("merchant_name") or "").replace(" BR", "").strip()
    if not nome or not marca:
        return
    cat = CATALOGO.setdefault(marca, {"com": [], "sem": [], "vistos": set()})
    # Mesmo produto em vários tamanhos/cores aparece uma vez só (fica o primeiro).
    assinatura = re.sub(r"\b(PP|P|M|G|GG|XG|XGG|EG|EGG|\d{2})\b(\s+[A-ZÀ-Ú][a-zà-ú]+){0,2}\s*$", "", nome)
    assinatura = _sem_acento(assinatura).strip()
    if assinatura in cat["vistos"]:
        return
    desconto = round((1 - por / de) * 100) if de and de > por else 0
    if not 5 <= desconto <= DESCONTO_MAXIMO_AWIN:  # sem desconto (ou "preço de" inflado): mostra o preço cheio
        de, desconto = None, 0
    fila = cat["com"] if desconto else cat["sem"]
    if len(fila) >= CATALOGO_MAXIMO:
        return
    cat["vistos"].add(assinatura)
    categoria = categoria_de(nome, linha.get("merchant_category"), linha.get("category_name")) or "Outros"
    fila.append({
        "chave": f"awin-{linha.get('merchant_id') or 'awin'}-{linha.get('aw_product_id') or linha.get('merchant_product_id')}",
        "nome": nome,
        "preco": por,
        "preco_antigo": de,
        "desconto": desconto,
        "categoria": categoria,
        "foto": linha.get("merchant_image_url") or linha.get("aw_image_url") or "",
        "link": linha.get("aw_deep_link"),
        "plataforma": marca,
    })


def catalogo_da_marca(marca):
    """Lista final da marca: com desconto primeiro, até CATALOGO_MAXIMO."""
    cat = CATALOGO.get(marca) or {"com": [], "sem": []}
    return (cat["com"] + cat["sem"])[:CATALOGO_MAXIMO]


# Desconto mínimo para um produto da Awin entrar (as marcas não informam vendas nem nota).
DESCONTO_MINIMO_AWIN = 15
# Desconto acima disso na Awin quase sempre é "preço de" inflado pela loja (ex.: bolsa de R$ 1.599 por R$ 269).
DESCONTO_MAXIMO_AWIN = 70
# Feed que a marca não atualiza há mais que isso fica de fora (o preço pode estar velho).
DIAS_FEED_MAXIMO = 10
# Colunas pedidas à Awin para cada feed.
COLUNAS = ("aw_deep_link,product_name,aw_product_id,merchant_product_id,merchant_image_url,aw_image_url,"
           "merchant_category,category_name,search_price,store_price,rrp_price,product_price_old,in_stock,"
           "savings_percent,currency,merchant_name,merchant_id,merchant_deep_link,average_rating,reviews,"
           "base_price,display_price,saving,custom_1,custom_2,custom_3,custom_4,custom_5")
# Campos de preço que aparecem na amostra do log (para descobrir onde cada marca põe o preço promocional).
CAMPOS_PRECO = ("search_price", "store_price", "rrp_price", "product_price_old", "base_price", "display_price",
                "saving", "savings_percent", "custom_1", "custom_2", "custom_3", "custom_4", "custom_5")

# Palavra no nome/categoria do produto -> categoria da vitrine. A primeira que bater vale.
MAPA_CATEGORIAS = [
    (("gamer", "gaming", "headset", "xbox", "playstation", "ps5", "nintendo", "console", "mousepad",
      "placa de video", "rtx", "geforce", "radeon", "memoria ram", "ssd", "teclado mecanico", "redragon",
      "hyperx", "razer"), "Gamer"),
    (("legging", "fitness", "academia", "treino", "whey", "creatina", "corrida", "running", "yoga", "haltere",
      "suplemento", "proteina", "garrafa termica stanley", "squeeze", "dri-fit", "dri fit", "drifit", "aeroswift",
      "chuteira", "futsal", "society", "ciclista", "segunda pele", "compressao", "top esportivo", "bermuda esportiva",
      "short esportivo", "shorts esportivo", "training", "treinamento", "pro sculpt", "nike pro ", "techfit",
      "aeroready", "climacool", "wave rider", "wave prophecy", "tenis de corrida", "ziclo", "pilates", "musculacao"), "Fitness"),
    (("mochila escolar", "estojo", "lancheira", "caderno", "escolar"), "Escola"),
    (("infantil", "bebe", "kids", "brinquedo", "lego", "crianca", "menino", "menina"), "Crianças"),
    (("perfume", "maquiagem", "batom", "base ", "skincare", "hidratante", "shampoo", "condicionador",
      "creme", "serum", "colonia", "desodorante", "esmalte", "rimel", "mascara de cilios"), "Maquiagem e beleza"),
    (("fone", "carregador", "smartwatch", "relogio inteligente", "caixa de som", "bluetooth", "celular",
      "notebook", "tablet", "mouse", "teclado", "smart tv", "monitor", "camera"), "Tecnologia útil"),
    (("panela", "air fryer", "fritadeira", "liquidificador", "cafeteira", "aspirador", "jogo de cama",
      "toalha", "lencol", "travesseiro", "pote", "copo", "garrafa", "cozinha", "organizador", "edredom",
      "ventilador", "geladeira", "micro-ondas", "microondas", "fogao", "sofa", "colchao"), "Casa e cozinha"),
    (("tenis", "camiseta", "vestido", "calca", "bolsa", "relogio", "oculos", "sandalia", "chinelo", "jaqueta",
      "blusa", "bermuda", "short", "saia", "camisa", "sapato", "bota", "mala", "mochila"), "Moda"),
]


def _sem_acento(texto):
    texto = unicodedata.normalize("NFKD", str(texto or "").lower())
    return "".join(c for c in texto if not unicodedata.combining(c))


# Marcas cujo nome engana o mapa (ex.: "Lança Perfume" é roupa, não perfume): saem antes de comparar.
MARCAS_CONFUSAS = ("lanca perfume", "perfume de mulher")


def categoria_de(*textos):
    alvo = " " + " ".join(_sem_acento(t) for t in textos) + " "
    for marca in MARCAS_CONFUSAS:
        alvo = alvo.replace(marca, " ")
    for palavras, categoria in MAPA_CATEGORIAS:
        if any(p in alvo for p in palavras):
            return categoria
    return None  # fora do nicho: fica de fora


def _num(valor):
    if valor in (None, ""):
        return None
    texto = str(valor).strip().replace("R$", "").replace("BRL", "").strip()
    if "," in texto and "." in texto:
        texto = texto.replace(".", "").replace(",", ".")
    elif "," in texto:
        texto = texto.replace(",", ".")
    try:
        return float(texto)
    except ValueError:
        return None


def _preco_base(valor):
    """base_price vem em formatos diferentes por marca ("123.49 BRL", "R$ 219,99"); parcelas não valem."""
    texto = str(valor or "")
    if not texto or "install" in texto.lower() or "parcel" in texto.lower():
        return None
    achado = re.search(r"R\$\s*([\d.,]+)", texto) or re.match(r"\s*([\d.,]+)\s*(BRL)?\s*$", texto)
    return _num(achado.group(1)) if achado else None


def _acompanhada(linha):
    marca = _sem_acento(html.unescape(linha.get("merchant_name") or ""))
    return any(m in marca for m in MARCAS_ACOMPANHADAS)


def precos_da_linha(linha):
    """(por, de) da linha, olhando os campos que cada marca usa."""
    por = _num(linha.get("search_price")) or _num(linha.get("store_price"))
    de = _num(linha.get("product_price_old")) or _num(linha.get("rrp_price"))
    base = _preco_base(linha.get("base_price"))
    if por and base:
        if base < por * 0.98:      # Nike (2º feed): search_price é o preço cheio e base_price o promocional
            de, por = max(de or 0, por), base
        elif base > por * 1.02 and not (de and de > por):  # Mizuno: base_price é o "preço de"
            de = base
    economia = _num(linha.get("savings_percent"))
    if por and not de and economia and 0 < economia < 90:  # alguns feeds só trazem o % de desconto
        de = round(por / (1 - economia / 100), 2)
    return por, de


def converter(linha):
    """Linha do feed da Awin -> mesmo formato que o robô usa para as outras lojas."""
    por, de = precos_da_linha(linha)
    if por and de and de <= por and _acompanhada(linha):
        de = None  # "preço de" igual ao atual: acompanha o preço (vira oferta quando cair de verdade)
    sem_referencia = bool(por) and not de  # feed sem "preço de" (ex.: Kabum): vai para o acompanhamento
    if not por or (de and de <= por):
        return None
    if sem_referencia:
        desconto = None
        if not config.PRECO_MINIMO <= por <= config.PRECO_MAXIMO:
            return None
    else:
        desconto = round((1 - por / de) * 100)
        if desconto < DESCONTO_MINIMO_AWIN or desconto > DESCONTO_MAXIMO_AWIN:  # desconto absurdo: preço de inflado
            return None
    estoque = str(linha.get("in_stock", "1")).strip().lower()
    if estoque in ("0", "false", "no", "nao", "não"):
        return None
    if (linha.get("currency") or "BRL").upper() != "BRL":
        return None
    nome = (linha.get("product_name") or "").strip()
    categoria = categoria_de(nome, linha.get("merchant_category"), linha.get("category_name"))
    if not categoria or not linha.get("aw_deep_link"):
        return None
    marca = html.unescape(linha.get("merchant_name") or "").replace(" BR", "").strip()
    nota = _num(linha.get("average_rating"))
    avaliacoes = _num(linha.get("reviews"))
    return {
        "itemId": linha.get("aw_product_id") or linha.get("merchant_product_id"),
        "shopId": linha.get("merchant_id") or "awin",
        "productName": nome,
        "priceMin": por,
        "priceDiscountRate": desconto,
        "_precoAntigo": de,
        "_formaPreco": "",
        "ratingStar": nota if nota and 0 < nota <= 5 else None,
        "sales": None,
        "_avaliacoes": int(avaliacoes) if avaliacoes else None,
        "commissionRate": None,
        "commission": None,
        "imageUrl": linha.get("merchant_image_url") or linha.get("aw_image_url") or "",
        "productLink": linha.get("merchant_deep_link") or "",
        "offerLink": linha.get("aw_deep_link"),       # link de afiliado já rastreado pela Awin
        "shopName": marca,
        "shopType": [1],                              # marca oficial (loja da própria marca)
        "_categoria": categoria,
        "_plataforma": "Awin",
        "_semReferencia": sem_referencia,
    }


def _motivo(linha):
    """Por que a linha ficou de fora (só para o diagnóstico no log)."""
    por, de = precos_da_linha(linha)
    economia = _num(linha.get("savings_percent"))
    if not por:
        return "sem preço"
    if not de and not economia:
        return "sem preço antigo (fora do nicho ou da faixa de preço)"
    if de and de <= por:
        return "preço antigo igual ou menor"
    if not categoria_de(linha.get("product_name"), linha.get("merchant_category"), linha.get("category_name")):
        return "fora do nicho"
    return "desconto menor que o mínimo ou sem estoque"


def _ler_feed(conteudo):
    if conteudo[:2] == b"\x1f\x8b":
        conteudo = gzip.decompress(conteudo)
    texto = conteudo.decode("utf-8-sig", errors="replace")
    separador = "|" if texto.split("\n", 1)[0].count("|") > texto.split("\n", 1)[0].count(",") else ","
    return csv.DictReader(io.StringIO(texto), delimiter=separador)


def _feeds_ativos(url_lista):
    """Lê a lista de feeds e devolve os das marcas aprovadas no Brasil: (marca, url, atualizado_em)."""
    resposta = requests.get(url_lista, timeout=60)
    resposta.raise_for_status()
    feeds = []
    for linha in csv.DictReader(io.StringIO(resposta.content.decode("utf-8-sig", errors="replace"))):
        if (linha.get("Membership Status") or "").strip().lower() != "active":
            continue
        if (linha.get("Primary Region") or "").strip().upper() != "BR":
            continue
        url = (linha.get("URL") or "").strip()
        if "productdata.awin.com" not in url:
            print(f"Awin: feed de {linha.get('Advertiser Name')} em formato que o robô ainda não lê; ficou de fora.")
            continue
        url = re.sub(r"/columns/[^/]+/", "/columns/" + COLUNAS.replace(",", "%2C") + "/", url)
        try:
            atualizado = datetime.strptime((linha.get("Last Imported") or "").strip(), "%Y-%m-%d %H:%M:%S")
        except ValueError:
            atualizado = None
        feeds.append((html.unescape(linha.get("Advertiser Name") or "").replace(" BR", "").strip(), url, atualizado))
    return feeds


def _baixar(url):
    """Baixa o feed e devolve as linhas uma a uma (não guarda o feed inteiro na memória)."""
    resposta = requests.get(url, timeout=300)
    resposta.raise_for_status()
    return _ler_feed(resposta.content)


def coletar():
    url = os.environ.get("AWIN_FEED_URL", "").strip()
    if not url:
        print("Awin fora desta rodada: ainda sem o segredo AWIN_FEED_URL (lista de feeds).")
        return []
    CATALOGO.clear()
    if "feedList" in url:
        fontes, limite = [], datetime.now() - timedelta(days=DIAS_FEED_MAXIMO)
        for marca, url_feed, atualizado in _feeds_ativos(url):
            if atualizado and atualizado < limite:
                print(f"Awin: {marca} fora (feed sem atualização desde {atualizado:%d/%m/%Y}).")
                continue
            fontes.append((marca, url_feed))
    else:
        fontes = [("feed", url)]
    total = 0
    por_marca, motivos = {}, {}
    acompanhados, em_queda = 0, 0
    sem_promocao = []  # marcas acompanhadas fora de promoção: candidatas a "preço bom" (comparação com a Magalu)
    precos = monitor.carregar()
    for marca_feed, url_feed in fontes:
        try:
            lidas = 0
            merchants = set()
            for linha in _baixar(url_feed):
                lidas += 1
                if CONFERIR:
                    chave_site = f"awin-{linha.get('merchant_id') or 'awin'}-{linha.get('aw_product_id') or linha.get('merchant_product_id')}"
                    merchants.add(linha.get("merchant_id") or "awin")
                    if chave_site in CONFERIR:
                        estoque = str(linha.get("in_stock", "1")).strip().lower() not in ("0", "false", "no", "nao", "não")
                        if estoque:
                            ENCONTRADOS[chave_site] = precos_da_linha(linha)[0]
                if lidas <= 2:  # amostra dos campos de preço no log
                    amostra = {c: linha.get(c) for c in CAMPOS_PRECO if linha.get(c) not in (None, "")}
                    print(f"Awin amostra: {marca_feed} | {(linha.get('product_name') or '')[:40]} | {amostra}")
                try:
                    _guardar_no_catalogo(linha)
                except Exception:  # catálogo é bônus: uma linha estranha não atrapalha as ofertas
                    pass
                no = converter(linha)
                if no and no.get("_semReferencia"):
                    # Sem "preço de" no feed: anota o preço e só vira oferta se caiu frente ao nosso histórico.
                    acompanhados += 1
                    chave = f"awin-{no['shopId']}-{no['itemId']}"
                    tipico = monitor.registrar(precos, chave, no["productName"], no["priceMin"])
                    desconto = monitor.em_queda(no["priceMin"], tipico)
                    if not desconto:
                        sem_promocao.append(no)
                        continue
                    if desconto > DESCONTO_MAXIMO_AWIN:  # queda absurda: "preço típico" errado na loja
                        continue
                    em_queda += 1
                    no["_precoAntigo"] = round(tipico, 2)
                    no["priceDiscountRate"] = desconto
                if no:
                    por_marca.setdefault(no["shopName"], []).append(no)
                else:
                    marca = html.unescape(linha.get("merchant_name") or "?").replace(" BR", "").strip()
                    chave = (marca, _motivo(linha))
                    motivos[chave] = motivos.get(chave, 0) + 1
            total += lidas
            if lidas > 50:  # feed lido inteiro: o que não apareceu nele saiu do ar
                MARCAS_LIDAS.update(merchants)
            print(f"Awin: {marca_feed} com {lidas} produtos no feed.")
        except Exception as erro:  # uma marca com problema não derruba as outras
            print(f"Aviso Awin: falha no feed de {marca_feed}: {erro}")
    for (marca, motivo), qtd in sorted(motivos.items(), key=lambda x: -x[1])[:12]:
        print(f"Awin diagnóstico: {marca} - {qtd} fora por {motivo}")
    for marca, lista in por_marca.items():
        for no in lista[:3]:
            print(f"Awin exemplo: {marca} | {no['productName'][:50]} | R$ {no['priceMin']} de {no['_precoAntigo']} | {no['_categoria']}")
    nos = []
    for marca, lista in por_marca.items():
        lista.sort(key=lambda n: n["priceDiscountRate"] or 0, reverse=True)
        nos += lista[:POR_MARCA]
    monitor.salvar(precos)
    try:
        bons = mercado.aprovar(sem_promocao)
    except Exception as erro:  # comparação é bônus: falha não derruba a coleta
        print(f"Aviso mercado: {erro}")
        bons = []
    vistos = {(n["shopId"], n["itemId"]) for n in nos}
    nos += [n for n in bons if (n["shopId"], n["itemId"]) not in vistos]
    if acompanhados:
        print(f"Awin acompanhamento: {acompanhados} produtos sem 'preço de' com preço anotado, {em_queda} em queda real hoje.")
    print(f"Awin: {total} produtos lidos, {len(nos)} no nicho e com desconto, de {len(por_marca)} marcas.")
    return nos


if __name__ == "__main__":
    # Teste rápido com um arquivo baixado: python -m robo.awin caminho/feed.csv
    import sys
    with open(sys.argv[1], "rb") as f:
        linhas = list(_ler_feed(f.read()))
    convertidos = [n for n in (converter(l) for l in linhas) if n]
    print(f"{len(linhas)} linhas, {len(convertidos)} aproveitadas")
    for n in convertidos[:8]:
        print(n["shopName"], "|", n["productName"][:50], "|", n["priceMin"], "de", n["_precoAntigo"], "|", n["_categoria"])
