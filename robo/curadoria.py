"""Filtra e pontua as ofertas segundo o checklist do playbook do Papai Achou."""

import math
import re
from datetime import datetime, timedelta

from robo import semelhanca, config, historico, regras

# Produto gamer vai para a categoria Gamer, venha de qualquer loja (Kabum, Magalu, Mercado Livre...).
GAMER = re.compile(
    r"\b(gamer|gaming|headset|xbox|playstation|ps4|ps5|nintendo|dualsense|joystick|console|controle sem fio|"
    r"placa de v[ií]deo|rtx|radeon|geforce|ddr4|ddr5|mem[oó]ria ram|ssd|nvme|water ?cooler|mousepad|"
    r"teclado mec[aâ]nico|cadeira gamer|hyperx|redragon|razer)\b",
    re.IGNORECASE,
)


# Correções pelo nome, valendo para todas as lojas (o feed às vezes classifica errado).
# A primeira que bater vale; Gamer continua tendo prioridade.
CORRECOES_CATEGORIA = [
    (re.compile(r"\blego\b|pok[eé]mon", re.IGNORECASE), "Crianças"),
    (re.compile(r"\b(motocicleta|moto|bicicleta)\b.*\b(suporte|celular|telefone)\b|"
                r"\b(suporte|celular|telefone)\b.*\b(motocicleta|moto)\b", re.IGNORECASE), "Tecnologia útil"),
    (re.compile(r"\b(automotiv[oa]s?|pl[aá]sticos)\b", re.IGNORECASE), "Presentes"),
    (re.compile(r"\b(comedouro|bebedouro|ra[cç][aã]o|pets?|para c[aã]es|c[aã]es e gatos|para (cachorros?|gatos?))\b", re.IGNORECASE), "Casa e cozinha"),
    (re.compile(r"\bferro\s+(a|de)\s+(vapor|seco|passar)\b", re.IGNORECASE), "Casa e cozinha"),
    (re.compile(r"\b(touca|gorro|cachecol)\b", re.IGNORECASE), "Moda"),
]


def categoria_final(nome, categoria):
    if GAMER.search(nome or ""):
        return "Gamer"
    for padrao, certa in CORRECOES_CATEGORIA:
        if padrao.search(nome or ""):
            return certa
    return categoria or "Presentes"


def _num(valor, padrao=0.0):
    try:
        return float(valor)
    except (TypeError, ValueError):
        return padrao


def _opcional(valor):
    """Número ou None quando a informação não veio (ex.: planilha sem a coluna de nota)."""
    if valor is None or valor == "":
        return None
    return _num(valor, None)


def _loja_oficial(tipo):
    """shopType vem como lista de códigos; 1 = loja oficial (Shopee Mall)."""
    tipos = tipo if isinstance(tipo, list) else [tipo]
    return any(str(t) == "1" for t in tipos)


def normalizar(no):
    """Converte o produto (Shopee, Magalu ou Mercado Livre) para um formato simples, com números de verdade."""
    preco = _num(no.get("priceMin"))
    desconto = _opcional(no.get("priceDiscountRate"))
    preco_antigo = _opcional(no.get("_precoAntigo"))  # a planilha às vezes traz o preço original
    if not preco_antigo or preco_antigo <= preco:
        preco_antigo = round(preco / (1 - desconto / 100), 2) if desconto and 0 < desconto < 100 else None
    plataforma = no.get("_plataforma") or "Shopee"
    prefixo = "" if plataforma == "Shopee" else plataforma.lower().replace(" ", "") + "-"
    # Na Awin cada oferta é de uma marca (Mizuno, Natura...): o nome da marca aparece no lugar da loja.
    exibir = (no.get("shopName") or "Awin") if plataforma == "Awin" else plataforma
    return {
        "chave": f"{prefixo}{no.get('shopId')}-{no.get('itemId')}",
        "plataforma": exibir,
        "forma_preco": no.get("_formaPreco") or "",
        "avaliacoes": None if _opcional(no.get("_avaliacoes")) is None else int(_num(no.get("_avaliacoes"))),
        "nome": (no.get("productName") or "").strip(),
        "preco": preco,
        "preco_antigo": preco_antigo,
        "preco_mercado": _opcional(no.get("_precoMercado")),
        "loja_mercado": no.get("_lojaMercado"),
        "desconto": desconto,
        "nota": _opcional(no.get("ratingStar")),
        "vendas": None if _opcional(no.get("sales")) is None else int(_num(no.get("sales"))),
        "comissao_taxa": _opcional(no.get("commissionRate")),
        "comissao_valor": _num(no.get("commission")),
        "foto": no.get("imageUrl"),
        "link": no.get("offerLink") or no.get("productLink"),
        "loja": no.get("shopName") or "",
        "loja_oficial": _loja_oficial(no.get("shopType")),
        "categoria": categoria_final(no.get("productName"), no.get("_categoria")),
    }


def motivo_reprovacao(oferta):
    bloqueio = regras.motivo_bloqueio(oferta["nome"])
    if bloqueio:
        return bloqueio
    # Informação que não veio (None) não reprova: a planilha da Shopee nem sempre traz tudo.
    if oferta["nota"] is not None and oferta["nota"] < config.NOTA_MINIMA:
        return "nota baixa"
    if oferta["vendas"] is not None and oferta["vendas"] < config.VENDAS_MINIMAS:
        return "poucas vendas"
    if oferta.get("avaliacoes") is not None and oferta["avaliacoes"] < config.AVALIACOES_MINIMAS:
        return "poucas avaliações"
    if oferta["desconto"] is not None and oferta["desconto"] < config.DESCONTO_MINIMO:
        return "desconto pequeno"
    if oferta["comissao_taxa"] is not None and oferta["comissao_taxa"] < config.COMISSAO_MINIMA:
        return "comissão baixa"
    if not config.PRECO_MINIMO <= oferta["preco"] <= config.PRECO_MAXIMO:
        return "fora da faixa de preço"
    if not oferta["link"]:
        return "sem link"
    return None


def _economia_mercado(oferta):
    """% mais barato que o menor preço achado em outra loja (produtos "preço bom", sem desconto)."""
    m = oferta.get("preco_mercado")
    return max(0, (1 - oferta["preco"] / m) * 100) if m and not oferta.get("desconto") else 0


def pontuar(oferta):
    """Nota de 0 a ~100: vendas e desconto pesam mais, depois avaliação e comissão."""
    return round(
        (oferta["desconto"] or 0) * 0.8
        + (_economia_mercado(oferta) * 0.8)
        + ((oferta["nota"] or 4.5) - 4.0) * 20
        + math.log10(max(oferta["vendas"] or (oferta.get("avaliacoes") or 0) * 10 or 1, 1)) * 8
        + (oferta["comissao_taxa"] or 0) * 100 * 0.5
        + (5 if oferta["loja_oficial"] else 0),
        1,
    )


def misturar_categorias(ofertas):
    """Intercala as categorias (a melhor de cada, depois a segunda de cada...) para a vitrine não ficar só com um nicho."""
    por_categoria = {}
    for oferta in ofertas:
        por_categoria.setdefault(oferta["categoria"], []).append(oferta)
    filas = list(por_categoria.values())
    mistura = []
    while any(filas):
        for fila in filas:
            if fila:
                mistura.append(fila.pop(0))
    return mistura


def equilibrar_lojas(ofertas, limite):
    """Escolhe as ofertas da vitrine alternando as lojas, para uma loja grande não tomar todas as vagas.
    Dentro de cada loja, as categorias continuam misturadas."""
    por_loja = {}
    for oferta in ofertas:
        por_loja.setdefault(oferta["plataforma"], []).append(oferta)
    filas = [misturar_categorias(lista) for lista in por_loja.values()]
    escolhidas = []
    while any(filas) and len(escolhidas) < limite:
        for fila in filas:
            if fila and len(escolhidas) < limite:
                escolhidas.append(fila.pop(0))
    return escolhidas


def escolher(nos, hist):
    """Recebe os produtos crus das lojas e devolve todas as ofertas aprovadas, da melhor para a pior, já registrando os preços."""
    vistos = {}
    nomes = set()
    for no in nos:
        oferta = normalizar(no)
        parecido = " ".join(oferta["nome"].lower().split()[:5])  # o mesmo produto em lojas diferentes
        if oferta["chave"] in vistos or parecido in nomes or not oferta["preco"]:
            continue
        vistos[oferta["chave"]] = oferta
        nomes.add(parecido)

    aprovadas = []
    for oferta in vistos.values():
        item = historico.registrar_preco(hist, oferta["chave"], oferta["nome"], oferta["preco"])
        if motivo_reprovacao(oferta):
            continue
        if historico.enviado_recentemente(item, config.DIAS_SEM_REPETIR):
            continue
        janela = config.DIAS_MENOR_PRECO_AWIN if oferta["chave"].startswith("awin-") else None
        menor = historico.menor_preco(item, janela)
        oferta["menor_preco_visto"] = menor
        oferta["preco_conferido"] = menor is not None
        if menor is not None and oferta["preco"] > menor * config.TOLERANCIA_MENOR_PRECO:
            continue  # já esteve mais barato: o desconto não é real agora
        oferta["pontos"] = pontuar(oferta)
        aprovadas.append(oferta)

    aprovadas.sort(key=lambda o: o["pontos"], reverse=True)
    # O mesmo produto em lojas diferentes aparece uma vez só: fica o de mais pontos.
    # (O "já mandado nos últimos dias" é tratado só na escolha do Telegram: antes ele tirava do SITE os
    # produtos parecidos com algo já enviado, e as marcas sumiam da vitrine.)
    return semelhanca.sem_repetidos(aprovadas)


def _loja_da_chave(chave, plataformas, marcas_awin):
    """Loja de um produto pela chave (shopee-..., magalu-..., awin-<id da marca>-...)."""
    if chave in plataformas:
        return plataformas[chave]
    partes = (chave or "").split("-")
    if partes[0] == "awin" and len(partes) > 1:
        return marcas_awin.get(partes[1], "awin-" + partes[1])
    return {"shopee": "Shopee", "magalu": "Magalu"}.get(partes[0], partes[0])


def escolher_telegram(aprovadas, hist, limite, plataformas=None, horas=24):
    """Rodízio de lojas para o Telegram: cada vaga vai para a loja que MENOS apareceu nas últimas `horas`
    (Nike, adidas, Mizuno, Lego, Arno, C&A, Dafiti, Kabum, Magalu, Shopee...), sem repetir loja na rodada.
    Dentro da loja, vai a oferta de mais pontos. Nada parecido com o que foi mandado nos últimos dias."""
    plataformas = dict(plataformas or {})
    for o in aprovadas:
        plataformas[o["chave"]] = o["plataforma"]
    marcas_awin = {c.split("-")[1]: p for c, p in plataformas.items() if c.startswith("awin-") and c.count("-") >= 2}
    corte = historico.agora() - timedelta(hours=horas)
    recentes = {}
    for chave, item in hist.items():
        quando = item.get("enviado_em")
        if quando and datetime.fromisoformat(quando) > corte:
            loja = _loja_da_chave(chave, plataformas, marcas_awin)
            recentes[loja] = recentes.get(loja, 0) + 1
    enviados = historico.nomes_enviados(hist, config.DIAS_SEM_REPETIR)
    candidatas = semelhanca.sem_repetidos(aprovadas, enviados)
    por_loja = {}
    for o in candidatas:  # já vem da melhor para a pior
        por_loja.setdefault(o["plataforma"], []).append(o)
    escolhidas, usadas = [], {}
    while por_loja and len(escolhidas) < limite:
        # 1º lojas que ainda não entraram nesta rodada; entre elas, a que menos apareceu nas últimas horas.
        loja = min(por_loja, key=lambda l: (usadas.get(l, 0), recentes.get(l, 0), -por_loja[l][0]["pontos"]))
        escolhidas.append(por_loja[loja].pop(0))
        usadas[loja] = usadas.get(loja, 0) + 1
        if not por_loja[loja]:
            del por_loja[loja]
    print("Telegram (rodízio de lojas, envios nas últimas 24 h): "
          + ", ".join(f"{o['plataforma']} ({recentes.get(o['plataforma'], 0)})" for o in escolhidas))
    return escolhidas
