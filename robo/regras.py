"""Regras de conteúdo do Papai Achou: o que nunca entra e o que precisa de cuidado no texto.

Base: CONAR (publicidade identificada e sem promessa enganosa), Anvisa (suplemento não é
remédio e não pode prometer cura, emagrecimento ou efeito no corpo) e combate à falsificação.
"""

import re
import unicodedata


def _sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn")


# Produto reprovado na hora se o nome tiver qualquer um destes termos.
BLOQUEADOS = {
    "falsificação": [r"\breplica\b", r"\bprimeira linha\b", r"\b1a linha\b", r"\bcontratipo\b",
                     r"\binspirad[oa] n[oa]\b", r"\bimportado ab\b", r"\bpremium aaa\b", r"\bnao original\b"],
    "promessa de saúde": [r"\bemagrec", r"\bqueima gordura\b", r"\bseca barriga\b", r"\bperca \d+ ?kg\b",
                          r"\bperde \d+ ?kg\b", r"\bcura\b", r"\bmilagros", r"\bremedio\b",
                          r"\banabolizante", r"\bhormonio", r"\bsibutramina\b", r"\bbomba\b(?! de)",
                          r"\binibidor de apetite\b", r"\btira fome\b"],
    "produto proibido": [r"\bmedicamento\b", r"\bcigarro eletronico\b", r"\bvape\b", r"\bpod descartavel\b",
                         r"\bsoco ingles\b", r"\bsimulacro\b"],
    "conteúdo adulto (canal para a família toda)": [r"\bvibrador", r"\blubrificante\b.*\bintimo\b", r"\bgel intimo\b",
                         r"\bsex ?shop\b", r"\berotic", r"\bsexy\b", r"\bponto g\b", r"\bhot ice\b"],
    "tema impróprio (canal para a família toda)": [r"\blascivia\b", r"\bprostitui", r"\bestupro", r"\bpedofil",
                         r"\babuso sexual\b", r"\bexploracao sexual\b", r"\bcrimes? sexua", r"\bart\. ?\d+.*\bcp\b"],
    "não é presente (curso/apostila jurídica)": [r"\bpara concursos?\b", r"\bapostila", r"\bexame da oab\b",
                         r"\bcodigo penal\b", r"\blegislacao\b", r"\bdireito (penal|civil|constitucional|administrativo|processual)\b",
                         r"\bescrevente tecnico\b"],
}

# Exageros que saem do nome do produto antes de ir para o post.
EXAGEROS = [r"\bresultado garantido\b", r"\bgarantido\b", r"\b100% eficaz\b", r"\bo melhor do mundo\b",
            r"\bhipertrofia rapida\b", r"\bmassa rapido\b", r"\bdefinicao rapida\b", r"\btermogenico\b"]

# Buscas/termos que indicam suplemento (ganha o aviso obrigatório no texto).
SUPLEMENTOS = [r"\bwhey\b", r"\bcreatina\b", r"\bpre[- ]?treino\b", r"\bproteina\b", r"\bcolageno\b",
               r"\bbcaa\b", r"\bglutamina\b", r"\bmultivitaminico\b", r"\bomega ?3\b",
               r"\bsuplemento\b", r"\bhipercalorico\b"]

# Bebida alcoólica e lingerie: LIBERADAS no site e nos posts orgânicos das contas @opapaiachou
# (decisão do Bruno em 13/12/2026), com cuidados:
# - bebida alcoólica: nunca em anúncio pago (restrição de público) e sempre com o aviso de maiores de 18;
# - lingerie: produto normal de moda; nada de capa, Story ou vídeo com foto apelativa (moderação do IG/TikTok).
# O bloqueio de conteúdo sexual ("conteúdo adulto" e "tema impróprio" acima), réplica, promessa de
# saúde e produto sem foto continua valendo.
BEBIDAS_ALCOOLICAS = [r"\bcerveja", r"\bvinhos?\b", r"\bespumante", r"\bchampanhe", r"\bprosecco\b", r"\bwhisk(e)?y\b",
                      r"\bvodka\b", r"\bgin\b", r"\bcachaca\b", r"\brum\b", r"\btequila\b", r"\blicor\b",
                      r"\bsake\b", r"\bcidra\b", r"\bdrinks? prontos?\b", r"\bbebida alcoolica\b"]
# Acessórios (taça, abridor, copo, adega, kit de taças...) não são bebida: não levam o aviso nem a trava de anúncio.
ACESSORIOS_BEBIDA = [r"\btaca", r"\babridor", r"\bsaca[- ]?rolha", r"\bcopo", r"\bcaneca", r"\badega\b", r"\bbalde\b",
                     r"\bdecanter\b", r"\bcooler\b", r"\bchopeira\b", r"\bkit para\b", r"\bsuporte\b", r"\bgarrafa termica\b",
                     r"\bcerveja zero\b", r"\bsem alcool\b", r"\b0,0%"]
LINGERIE = [r"\blingerie", r"\bsutia", r"\bcalcinha", r"\bbody rendad", r"\bcamisola\b", r"\bbaby ?doll\b",
            r"\bcorselet", r"\bcinta[- ]liga\b", r"\bconjunto (de )?renda\b"]

AVISO_BEBIDA = "🔞 Venda proibida para menores de 18 anos. Aprecie com moderação."
AVISO_SUPLEMENTO = "💊 Suplemento não é remédio. Siga a dose do rótulo e, na dúvida, fale com nutricionista ou médico."
AVISO_AFILIADO = "🔗 Link de afiliado: você não paga nada a mais."


# Produtos retirados à mão: não voltam ao site nas próximas rodadas.
CHAVES_BLOQUEADAS = {
    "shopee-58274436680",  # cuba inox: a foto da loja avisa "produto com arranhões e amassados" (Bruno, 30/12)
}


def motivo_bloqueio(nome):
    """Devolve o motivo se o produto não pode ser divulgado, ou None se está liberado."""
    texto = _sem_acento(nome)
    for motivo, padroes in BLOQUEADOS.items():
        if any(re.search(p, texto) for p in padroes):
            return motivo
    return None


def eh_suplemento(nome):
    texto = _sem_acento(nome)
    return any(re.search(p, texto) for p in SUPLEMENTOS)


def eh_bebida_alcoolica(nome):
    """Bebida alcoólica (não acessório). Pode ir ao site e aos posts orgânicos, com AVISO_BEBIDA; nunca em anúncio pago."""
    texto = _sem_acento(nome)
    if any(re.search(p, texto) for p in ACESSORIOS_BEBIDA):
        return False
    return any(re.search(p, texto) for p in BEBIDAS_ALCOOLICAS)


def eh_lingerie(nome):
    """Lingerie: produto normal de moda. Pode ir ao site e aos posts; não usar em capa, Story ou vídeo com foto apelativa."""
    texto = _sem_acento(nome)
    return any(re.search(p, texto) for p in LINGERIE)


def pode_anuncio_pago(nome):
    """Produto que pode aparecer em anúncio pago (Google Ads, Meta, TikTok): nada de bebida alcoólica nem lingerie."""
    return not motivo_bloqueio(nome) and not eh_bebida_alcoolica(nome) and not eh_lingerie(nome)


def tirar_exageros(nome):
    """Remove promessas exageradas do nome, mantendo o resto como está."""
    for padrao in EXAGEROS:
        # procura no texto sem acento, mas corta no original pela mesma posição
        while True:
            achado = re.search(padrao, _sem_acento(nome))
            if not achado:
                break
            nome = nome[: achado.start()] + nome[achado.end():]
    return re.sub(r"\s+", " ", nome).strip(" -|,")
