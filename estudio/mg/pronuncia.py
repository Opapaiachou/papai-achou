"""Pronúncia certa de marcas e termos em inglês na voz padrão (Kokoro pm_santa, pt-br).

O Kokoro lê tudo como português: "Nike" vira "níque". Antes de gerar a fala, cada termo da tabela
é trocado por uma grafia que ele lê do jeito que o brasileiro fala ("Náiqui").
Só a FALA muda: o texto na tela continua com a grafia oficial da marca.

Como testar uma grafia nova (mostra os fonemas que o Kokoro vai falar):
    python -c "from kokoro_onnx.tokenizer import Tokenizer; print(Tokenizer().phonemize('Náiqui', lang='pt-br'))"
Achou outra marca falada errado? Acrescente uma linha em PRONUNCIA (a chave é a grafia oficial,
sem diferenciar maiúsculas) e confira os fonemas antes do commit.
"""
import re

# grafia oficial -> como o Kokoro precisa ler (conferido com Tokenizer().phonemize em 08/12/2026)
PRONUNCIA = {
    # marcas
    "Nike": "Náiqui",
    "Nike Pro": "Náiqui Pró",
    "Air Max": "Ér Méqs",
    "Air Force": "Ér Fórs",
    "Jordan": "Jórdan",
    "Dri-FIT": "Drái fit",
    "Dri FIT": "Drái fit",
    "dry fit": "drái fit",
    "KaBuM!": "Cabúm",
    "KaBuM": "Cabúm",
    "Kabum": "Cabúm",
    "Shopee": "Xópi",
    "Olympikus": "Olímpicus",
    "Under Armour": "Ândêr Ármor",
    "New Balance": "Niu Bélans",
    "Asics": "Ásics",
    "Predator": "Prédator",      # 17/12: sem a tabela sai "predatôr" (prˌedatˈor) -> prˈɛdætor
    "Lite Flow": "Láit Flôu",    # 17/12: sem a tabela sai "líti flou" -> lˈaitʃ flˈou
    "Crocs": "Cróqs",
    "Vans": "Vêns",
    "Stanley": "Istênlei",
    "Oster": "Óster",
    "Philips": "Fílips",
    "Black+Decker": "Bléqui Déquer",
    "Black & Decker": "Bléqui Déquer",
    "Black Decker": "Bléqui Déquer",
    "Calzedonia": "Caltsedônia",
    "Legale Lover": "Legále Lâver",
    "Real Techniques": "Rial Tékniks",
    "GA.MA": "Gama",
    "Willibags": "Uílibégs",
    "Octoo": "Óctu",
    "Redragon": "Ridrégon",
    "Havit": "Révit",
    "Logitech": "Lójitéqui",
    "Corsair": "Córsser",
    "Xiaomi": "Xiaômi",
    "iPhone": "Ai fóne",
    "Xbox": "Équis bóqs",
    "PlayStation": "Pleistêichon",
    "Minecraft": "Máinicréfti",  # 19/12 (roteiro R27)
    "body splash": "bódi isplésh",  # 19/12 (roteiro R27)
    "Play-Doh": "Plêi Dô",
    "Playdoh": "Plêi Dô",
    "Barbie": "Bárbi",
    "Hot Wheels": "Rót Uíls",
    "Nerf": "Nérfi",
    "Marvel": "Márvel",
    "Disney": "Dísnei",
    "Stitch": "Istítchi",
    "Fisher-Price": "Fíxer Prais",
    "Fisher Price": "Fíxer Prais",
    "Monster": "Mônster",
    # jogos e títulos
    "Star Wars": "Istár Uórs",
    "God of War": "Gódi ófi Uór",
    "Ragnarök": "Ragnarók",
    "Horizon": "Horáizon",
    "Forbidden West": "Forbíden Uést",
    "Sackboy": "Séqui bói",
    "Essentials": "Issênxals",
    "Sportswear": "Ispórtsuér",
    # termos em inglês comuns nos achados
    "Wi-Fi": "Uai fai",
    "WiFi": "Uai fai",
    "Bluetooth": "Blutúf",
    "headset": "rédi séti",
    "gamer": "guêimer",
    "air fryer": "ér fráier",
    "airfryer": "ér fráier",
    "LED": "lédi",
    "kids": "quids",
    "smartwatch": "ismártuóti",
    "cooler": "cúler",
    "LEGO": "Légo",
    "power bank": "páuer bênqui",
}

# chaves mais longas primeiro ("Nike Pro" antes de "Nike")
_ORDEM = sorted(PRONUNCIA, key=len, reverse=True)
_RE = re.compile("|".join(r"(?<![\wÀ-ÿ])" + re.escape(k) + r"(?![\wÀ-ÿ])" for k in _ORDEM), re.IGNORECASE)
_MAPA = {k.lower(): v for k, v in PRONUNCIA.items()}


def falar(texto):
    """Texto pronto para o Kokoro: marcas e termos em inglês na grafia que ele pronuncia certo."""
    return _RE.sub(lambda m: _MAPA[m.group(0).lower()], texto)


if __name__ == "__main__":
    import sys
    from kokoro_onnx.tokenizer import Tokenizer
    tk = Tokenizer()
    frases = sys.argv[1:] or ["Sacola Nike por noventa e nove reais.", "Horizon Forbidden West no KaBuM!",
                              "Headset gamer com Bluetooth e LED.", "Camiseta Nike Pro Dri-FIT."]
    for f in frases:
        print(f, "->", falar(f), "->", tk.phonemize(falar(f), lang="pt-br"))
