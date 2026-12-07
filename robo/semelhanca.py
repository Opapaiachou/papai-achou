"""Reconhece o mesmo produto anunciado por lojas diferentes, mesmo com nomes escritos de outro jeito."""

import re
import unicodedata

# Palavras que não ajudam a dizer qual é o produto.
VAZIAS = {
    "de", "da", "do", "das", "dos", "com", "sem", "em", "para", "pra", "e", "o", "a", "os", "as", "um", "uma",
    "kit", "novo", "nova", "original", "premium", "promocao", "oferta", "envio", "imediato", "pronta", "entrega",
    "qualidade", "alta", "moderno", "moderna", "lancamento", "top", "super", "mega", "frete", "gratis",
}
# Palavras de tipo, público, cor e marca: em catálogo de marca (Nike, adidas, Dafiti...) quase todo nome tem
# "tênis", "camiseta", "masculino", "preto" e o nome da marca. Contar essas palavras fazia modelos diferentes
# (Nike Revolution x Nike Downshifter) parecerem o mesmo produto e as marcas sumiam do site e do Telegram.
GENERICAS = {
    "tenis", "sapatenis", "camiseta", "camisa", "regata", "blusa", "bermuda", "short", "shorts", "calca", "jaqueta",
    "moletom", "casaco", "vestido", "saia", "meia", "meias", "bone", "chinelo", "sandalia", "bota", "sapato",
    "masculino", "masculina", "feminino", "feminina", "infantil", "juvenil", "unissex", "adulto", "kids", "baby",
    "menino", "menina", "preto", "preta", "branco", "branca", "azul", "rosa", "cinza", "vermelho", "vermelha",
    "verde", "bege", "marrom", "amarelo", "amarela", "roxo", "roxa", "lilas", "laranja", "dourado", "dourada",
    "prata", "colorido", "colorida", "marinho", "claro", "clara", "escuro", "escura", "tamanho", "unico",
    "nike", "adidas", "mizuno", "olympikus", "lego", "kabum", "dafiti", "arno", "puma", "fila", "asics",
    "chuteira", "mochila", "luva", "dri", "fit", "club", "futsal", "campo", "society", "corrida", "treino", "pro",
}
# Tipo de produto: camiseta e shorts da mesma linha (Nike Dri-FIT) não são o mesmo produto.
TIPOS = {
    "tenis": "tenis", "sapatenis": "tenis", "camiseta": "camiseta", "camisa": "camisa", "regata": "regata",
    "blusa": "blusa", "bermuda": "shorts", "short": "shorts", "shorts": "shorts", "calca": "calca",
    "jaqueta": "jaqueta", "moletom": "moletom", "casaco": "jaqueta", "vestido": "vestido", "saia": "saia",
    "meia": "meia", "meias": "meia", "bone": "bone", "chinelo": "chinelo", "sandalia": "sandalia", "bota": "bota",
    "sapato": "sapato", "chuteira": "chuteira", "mochila": "mochila", "luva": "luva",
}
SIMILARIDADE_MINIMA = 0.5


def _sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def assinatura(nome):
    """Conjunto de radicais (4 primeiras letras) das palavras que descrevem o produto."""
    palavras = re.findall(r"[a-z]+", _sem_acento(nome.lower()))
    return {p[:4] for p in palavras if len(p) > 2 and p not in VAZIAS and p not in GENERICAS}


def _tipo(nome):
    for p in re.findall(r"[a-z]+", _sem_acento(nome.lower())):
        if p in TIPOS:
            return TIPOS[p]
    return None


def _codigos(nome):
    """Números de modelo/código (4+ dígitos, ex.: LEGO 75301, Galaxy A15 5G não entra)."""
    return set(re.findall(r"\d{4,}", nome))


def parecidos(nome_a, nome_b, minimo=SIMILARIDADE_MINIMA):
    ca, cb = _codigos(nome_a), _codigos(nome_b)
    if ca and cb and not (ca & cb):
        return False  # códigos de modelo diferentes: produtos diferentes
    ta, tb = _tipo(nome_a), _tipo(nome_b)
    if ta and tb and ta != tb:
        return False  # tipos diferentes (camiseta x shorts)
    a, b = assinatura(nome_a), assinatura(nome_b)
    if not a or not b:
        return False
    comuns = len(a & b)
    # Compara com o nome mais curto: anúncios longos enchem o título de palavras extras.
    if min(len(a), len(b)) >= 3 and comuns / min(len(a), len(b)) >= 0.7:
        return True
    return comuns / len(a | b) >= minimo


def sem_repetidos(ofertas, ja_vistos=(), limite=None):
    """Mantém a primeira de cada grupo de produtos parecidos (a lista já deve vir da melhor para a pior).
    limite: para assim que tiver essa quantidade (a comparação é de todos contra todos, então em listas
    de milhares de produtos, como o catálogo de uma marca, pedir só os primeiros evita minutos de rodada)."""
    escolhidas, nomes = [], list(ja_vistos)
    for oferta in ofertas:
        if limite is not None and len(escolhidas) >= limite:
            break
        if any(parecidos(oferta["nome"], outro) for outro in nomes):
            continue
        escolhidas.append(oferta)
        nomes.append(oferta["nome"])
    return escolhidas
