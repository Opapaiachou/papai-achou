"""Fila do grupo do WhatsApp: o que postar em cada horário do dia.

Escala combinada (horário de Brasília): 3 horários, decisão do Bruno de 11/12 confirmada em 13/12.
Todo post sai com o CARTÃO do Papai Achou (robo/cartao.py) + o texto padrão:
  8h  manhã        🔥 Maiores descontos   3 posts
  12h almoço       ⭐ Melhores produtos    3 posts (nota, vendas, marcas, "preço bom") · 1 deles original de marca (preço cheio)
  18h fim de tarde 🔥 Maiores descontos   3 posts
  (o bloco das 21h "Achados da faixa" foi desligado em 13/12; a lista só de texto já tinha saído em 07/12)
Esta fila (dados/grupo.json) é a ÚNICA seleção de ofertas do grupo: o agente "Textos e envios do grupo"
lê daqui os achados de cada horário e não escolhe outros por conta própria.
Preço cheio: produtos das marcas da Awin sem desconto (dados/preco_cheio.json, montado pelo robô), para variar.

A fila sai dos achados que estão no site (docs/ofertas.json) e fica em dados/grupo.json, que a
Central de Postagem (docs/postar.html) lê. Produto que entrou na fila não volta por DIAS_SEM_REPETIR dias.
O workflow "grupo.yml" roda perto de cada horário: atualiza a fila (troca o que saiu do site) e
avisa no Telegram com o botão que abre o bloco na Central. O envio no grupo é você quem faz, em 1 toque
por post, pela tela de compartilhar do celular (caminho oficial, sem automação no WhatsApp).

Uso:
  python -m robo.grupo                 monta/atualiza a fila de hoje
  python -m robo.grupo --avisar        idem e avisa no Telegram o bloco da vez (se ainda não avisou)
  python -m robo.grupo --avisar 12h    idem para um bloco específico
  python -m robo.grupo --mostrar       mostra a fila na tela
"""

import json
import math
import os
import sys
from datetime import datetime, timedelta, timezone

import hashlib

from robo import cartao, fotos, links, post, regras, semelhanca

RAIZ = os.path.dirname(os.path.dirname(__file__))
OFERTAS = os.path.join(RAIZ, "docs", "ofertas.json")
FILA = os.path.join(RAIZ, "dados", "grupo.json")
ENVIADOS = os.path.join(RAIZ, "dados", "grupo_enviados.json")
PRECO_CHEIO = os.path.join(RAIZ, "dados", "preco_cheio.json")
CHEIO_POR_MARCA = 10
BRASILIA = timezone(timedelta(hours=-3))
SITE = "https://opapaiachou.com.br"
CENTRAL = SITE + "/postar.html"
DIAS_SEM_REPETIR = 7
ITENS_LISTA = 10
MINIMO_LISTA = 6
# Acima disso o "preço de" costuma ser inflado: conta como no máximo este desconto na escolha.
DESCONTO_TETO = 64
MARCAS = {"Nike", "adidas", "Mizuno", "Olympikus", "Lego", "Arno", "Kabum", "Dafiti", "C&A"}

BLOCOS = [
    {"id": "8h", "hora": "08:00", "tipo": "descontos", "titulo": "🔥 Maiores descontos", "qtd": 3},
    {"id": "12h", "hora": "12:00", "tipo": "melhores", "titulo": "⭐ Melhores produtos", "qtd": 3},
    {"id": "18h", "hora": "18:00", "tipo": "descontos", "titulo": "🔥 Maiores descontos", "qtd": 3},
]

# Escala de valor: uma faixa por dia, em rodízio. "atalho" é a página curta do site já filtrada.
FAIXAS = [
    {"de": 0, "ate": 30, "rotulo": "até R$ 30", "atalho": "ate30"},
    {"de": 30, "ate": 60, "rotulo": "de R$ 30 a R$ 60", "atalho": "30a60"},
    {"de": 60, "ate": 100, "rotulo": "de R$ 60 a R$ 100", "atalho": "60a100"},
    {"de": 100, "ate": 200, "rotulo": "de R$ 100 a R$ 200", "atalho": "100a200"},
    {"de": 200, "ate": None, "rotulo": "acima de R$ 200", "atalho": "acima200"},
]
NUMEROS = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
CAMPOS = ("chave", "nome", "preco", "preco_antigo", "desconto", "preco_mercado", "loja_mercado", "forma_preco",
          "categoria", "plataforma", "foto", "foto_post", "foto_card", "curto", "link", "nota", "avaliacoes", "vendas",
          "preco_cheio")


# ---------- leitura e gravação ----------

def _ler(arquivo, padrao):
    try:
        with open(arquivo, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return padrao


def _gravar(arquivo, dados):
    os.makedirs(os.path.dirname(arquivo), exist_ok=True)
    with open(arquivo, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)


def agora_brasilia():
    return datetime.now(BRASILIA)


# ---------- notas para escolher ----------

def _desconto(o):
    return min(o.get("desconto") or 0, DESCONTO_TETO)


def _confianca(o):
    """Nota e volume de avaliações/vendas (0 a ~30)."""
    nota = o.get("nota") or 4.5
    volume = o.get("vendas") or (o.get("avaliacoes") or 0) * 10 or 1
    return (nota - 4.0) * 20 + math.log10(max(volume, 1)) * 4


def nota_desconto(o):
    if not o.get("preco_antigo"):
        return -1
    return _desconto(o) * 1.2 + _confianca(o) * 0.5


def nota_melhor(o):
    economia = 0
    if o.get("preco_mercado") and not o.get("desconto"):
        economia = max(0, (1 - o["preco"] / o["preco_mercado"]) * 100)
    marca = 12 if (o.get("plataforma") in MARCAS) else 0
    return _confianca(o) * 1.5 + _desconto(o) * 0.4 + economia * 1.5 + marca


def nota_lista(o):
    return _desconto(o) * 0.8 + _confianca(o) + (8 if o.get("plataforma") in MARCAS else 0)


def _misturar(candidatas, qtd, nota):
    """Melhores primeiro, sem repetir loja nem categoria seguidas, sem produto parecido."""
    fila = semelhanca.sem_repetidos(sorted(candidatas, key=nota, reverse=True))
    escolhidas = []
    while fila and len(escolhidas) < qtd:
        lojas = {o.get("plataforma") for o in escolhidas[-2:]}
        cats = {o.get("categoria") for o in escolhidas[-2:]}
        pega = next((o for o in fila if o.get("plataforma") not in lojas and o.get("categoria") not in cats), None)
        pega = pega or next((o for o in fila if o.get("plataforma") not in lojas), None) or fila[0]
        fila.remove(pega)
        escolhidas.append(pega)
    # Variedade: pelo menos 1 produto de MARCA a cada 3 (Nike, adidas, Mizuno, Lego, Arno, C&A, Dafiti, Kabum),
    # quando houver no site. Troca os últimos itens de Shopee/Magalu pelas melhores marcas que sobraram.
    minimo = -(-len(escolhidas) // 3)
    marcas_fila = [o for o in fila if o.get("plataforma") in MARCAS]
    ja_tem = {o.get("plataforma") for o in escolhidas if o.get("plataforma") in MARCAS}
    marcas_fila.sort(key=lambda o: o.get("plataforma") in ja_tem)  # marca diferente primeiro
    i = len(escolhidas) - 1
    while sum(o.get("plataforma") in MARCAS for o in escolhidas) < minimo and marcas_fila and i >= 0:
        if escolhidas[i].get("plataforma") not in MARCAS:
            escolhidas[i] = marcas_fila.pop(0)
        i -= 1
    return escolhidas


def _na_faixa(o, faixa):
    p = o.get("preco") or 0
    return p > faixa["de"] and (faixa["ate"] is None or p <= faixa["ate"])


# ---------- textos ----------

def _url_curta(o, bloco):
    return f"{links.url(o)}?z={bloco}"


def texto_post(o, bloco):
    """Post individual no padrão aprovado, com o link curto marcado com o horário (?z=8h)."""
    texto = post.texto_canal(o).replace(links.url(o), _url_curta(o, bloco), 1)
    return texto.replace("opapaiachou.com.br/zap?b=canal", f"opapaiachou.com.br/zap?b={bloco}")  # site com UTM do horário


def texto_lista(itens, faixa, bloco="21h"):
    linhas = [f"💰 *Achados {faixa['rotulo']}*", "_A seleção do Papai de hoje, conferida e com preço baixo_", ""]
    for i, o in enumerate(itens):
        preco = f"*{post._moeda_curta(o['preco'])}*"
        if o.get("preco_antigo"):
            preco = f"~{post._moeda_curta(o['preco_antigo'])}~ por {preco}"
        loja = o.get("plataforma") or "Shopee"
        linhas += [f"{NUMEROS[i]} *{post._nome_curto(o['nome'], 55)}*", f"{preco} · {'LEGO' if loja == 'Lego' else loja}",
                   f"👉 {_url_curta(o, bloco)}", ""]
    linhas += [f"🔎 Ver todos os achados {faixa['rotulo']}:", f"www.opapaiachou.com.br/{faixa['atalho']}?b={bloco}", "",
               "_🔗 Links de afiliado · o preço pode mudar a qualquer momento_"]
    return "\n".join(linhas)


def _item(o, bloco):
    """Item da fila com o cartão do Papai Achou. Sem cartão (sem foto) devolve None: não vai para o grupo."""
    o = dict(o)
    if not o.get("foto_post") and o.get("foto"):
        o["foto_post"] = fotos.garantir(o["chave"], o["foto"])
    o["foto_card"] = cartao.garantir(o)
    if not o["foto_card"]:
        return None
    item = {c: o.get(c) for c in CAMPOS if o.get(c) not in (None, "")}
    item["curto"] = links.codigo(o["chave"])
    item["post"] = texto_post(o, bloco)
    return item


# ---------- preço cheio (produtos originais de marca, sem desconto) ----------

def salvar_preco_cheio(catalogo, chaves_site=(), arquivo=PRECO_CHEIO, agora=None):
    """Separa, de cada marca da Awin, até CHEIO_POR_MARCA produtos de preço cheio (rodízio diário),
    em faixa de preço de presente e fora do que já está no site com desconto."""
    agora = agora or agora_brasilia()
    dia = agora.date().isoformat()
    site = set(chaves_site or ())
    saida = []
    for marca, cat in (catalogo or {}).items():
        candidatos = []
        for o in cat.get("sem", []):
            if o["chave"] in site or not o.get("foto") or not o.get("link"):
                continue
            if not 30 <= (o.get("preco") or 0) <= 600 or (o.get("categoria") or "Outros") == "Outros":
                continue
            if regras.motivo_bloqueio(o["nome"]):
                continue
            candidatos.append(o)
        candidatos.sort(key=lambda o: hashlib.sha1(f"{dia}|{o['chave']}".encode()).hexdigest())  # muda todo dia
        for o in semelhanca.sem_repetidos(candidatos, limite=CHEIO_POR_MARCA):
            saida.append(dict(o, preco_antigo=None, desconto=0, preco_cheio=True, data=agora.isoformat()))
    if not saida:
        print("Preço cheio: catálogo vazio nesta rodada; mantive a lista anterior.")
        return _ler(arquivo, [])
    _gravar(arquivo, saida)
    print(f"Preço cheio: {len(saida)} produtos de {len({o['plataforma'] for o in saida})} marcas.")
    return saida


# ---------- montagem da fila ----------

def faixa_do_dia(dia, disponiveis):
    """Rodízio de faixas; se a faixa do dia tiver poucos produtos, passa para a seguinte."""
    inicio = dia.toordinal() % len(FAIXAS)
    for passo in range(len(FAIXAS)):
        faixa = FAIXAS[(inicio + passo) % len(FAIXAS)]
        if sum(1 for o in disponiveis if _na_faixa(o, faixa)) >= MINIMO_LISTA:
            return faixa
    return FAIXAS[inicio]


def _com_cheio(escolhidas, cheios, qtd):
    """Põe 1 produto original de marca (preço cheio) na última vaga do bloco (posição qtd); o resto vira reserva."""
    if not cheios or any(o.get("preco_cheio") for o in escolhidas[:qtd]):
        return escolhidas
    usadas = {o.get("plataforma") for o in escolhidas[: qtd - 1]}
    cheio = next((o for o in cheios if o.get("plataforma") not in usadas), cheios[0])
    pos = min(qtd - 1, len(escolhidas))
    return escolhidas[:pos] + [cheio] + escolhidas[pos:]


def _escolher(bloco, livres, qtd, faixa=None, cheios=(), reserva=1):
    """Escolhe qtd produtos (+ reserva: qtd * reserva no total, para trocar quem ficar sem cartão)."""
    total = qtd * reserva
    if bloco["tipo"] == "descontos":
        return _misturar([o for o in livres if (o.get("desconto") or 0) >= 15 and o.get("preco_antigo")], total, nota_desconto)
    if bloco["tipo"] == "melhores":
        return _com_cheio(_misturar(livres, total, nota_melhor), list(cheios), qtd)
    na_faixa = [o for o in livres if _na_faixa(o, faixa)]
    if bloco["tipo"] == "faixa":
        return _com_cheio(_misturar(na_faixa, total, nota_lista), [o for o in cheios if _na_faixa(o, faixa)], qtd)
    return _misturar(na_faixa, total, nota_lista)


def atualizar(ofertas=None, agora=None):
    """Monta a fila de hoje (se ainda não existe) e troca, nos blocos que ainda não passaram,
    os produtos que saíram do site. Preços e textos são refeitos com os dados mais novos."""
    agora = agora or agora_brasilia()
    hoje = agora.date().isoformat()
    ofertas = ofertas if ofertas is not None else _ler(OFERTAS, [])
    no_site = {o["chave"]: o for o in ofertas if o.get("chave") and o.get("preco")}
    cheios_todos = {o["chave"]: o for o in _ler(PRECO_CHEIO, []) if o.get("chave") and o.get("preco")}
    disponiveis = {**cheios_todos, **no_site}  # o que pode ficar na fila (oferta do site ou preço cheio)
    enviados = _ler(ENVIADOS, {})
    limite = (agora.date() - timedelta(days=DIAS_SEM_REPETIR)).isoformat()
    enviados = {c: d for c, d in enviados.items() if d >= limite}

    fila = _ler(FILA, {})
    nova = fila.get("data") != hoje
    if nova:
        fila = {"data": hoje, "blocos": [dict(b, itens=[], avisado=False) for b in BLOCOS]}
    else:  # fila de hoje feita no modelo antigo (ex.: lista de texto das 21h): troca nos blocos que não passaram
        modelos = {b["id"]: b for b in BLOCOS}
        # Bloco que saiu da escala (ex.: 21h, desligado em 13/12) e ainda não foi avisado: sai da fila de hoje.
        fila["blocos"] = [b for b in fila["blocos"] if b["id"] in modelos or b.get("avisado")]
        for i, b in enumerate(fila["blocos"]):
            m = modelos.get(b["id"])
            hora = datetime.fromisoformat(f"{hoje}T{b['hora']}:00").replace(tzinfo=BRASILIA)
            if m and b.get("tipo") != m["tipo"] and agora < hora and not b.get("avisado"):
                fila["blocos"][i] = dict(m, itens=b["itens"][: m["qtd"] - 1], avisado=False)  # 1 vaga para o preço cheio

    usados = {i["chave"] for b in fila["blocos"] for i in b["itens"]}
    livres_base = [o for c, o in no_site.items() if c not in enviados and c not in usados]
    if "faixa" not in fila:
        fila["faixa"] = faixa_do_dia(agora.date(), livres_base + [no_site[c] for c in usados if c in no_site])

    trocas = 0
    for bloco in fila["blocos"]:
        hora = datetime.fromisoformat(f"{hoje}T{bloco['hora']}:00").replace(tzinfo=BRASILIA)
        passou = agora >= hora + timedelta(minutes=90) or bloco.get("avisado") and agora >= hora
        ficam = []
        for item in bloco["itens"]:
            atual = disponiveis.get(item["chave"])
            novo = _item(atual, bloco["id"]) if atual else None
            if novo:
                ficam.append(novo)
            elif passou:
                ficam.append(item)  # bloco já postado: guarda como foi
            else:
                trocas += 1
        if not passou and len(ficam) < bloco["qtd"]:
            usados = {i["chave"] for b in fila["blocos"] for i in b["itens"]} | {i["chave"] for i in ficam}
            livres = [o for c, o in no_site.items() if c not in enviados and c not in usados]
            cheios = [o for c, o in cheios_todos.items() if c not in enviados and c not in usados]
            ja = [disponiveis[i["chave"]] for i in ficam if i["chave"] in disponiveis]
            # Reserva (x3): quem não ganhar cartão (foto bloqueada pela loja) dá lugar ao seguinte.
            extras = _escolher(bloco, livres, bloco["qtd"], fila["faixa"], cheios, reserva=3)
            extras = [o for o in semelhanca.sem_repetidos(ja + extras)[len(ja):]]
            for o in extras:
                if len(ficam) >= bloco["qtd"]:
                    break
                novo = _item(o, bloco["id"])
                if novo:
                    ficam.append(novo)
                    enviados[o["chave"]] = hoje
        bloco["itens"] = ficam
        if bloco["tipo"] == "faixa":
            bloco["faixa"] = fila["faixa"]
            bloco["titulo"] = f"💰 Achados {fila['faixa']['rotulo']}"
        if bloco["tipo"] == "lista":
            bloco["faixa"] = fila["faixa"]
            bloco["titulo"] = f"💰 Escala de valor · {fila['faixa']['rotulo']}"
            bloco["texto"] = texto_lista([no_site.get(i["chave"], i) for i in ficam], fila["faixa"], bloco["id"])

    fila["atualizado"] = agora.isoformat(timespec="minutes")
    _gravar(FILA, fila)
    _gravar(ENVIADOS, dict(sorted(enviados.items())))
    # Link curto de cada item guardado por 30 dias, mesmo depois de o produto sair do site.
    links.gerar([disponiveis[i["chave"]] for b in fila["blocos"] for i in b["itens"] if i["chave"] in disponiveis])
    print(f"Fila do grupo {hoje}: " + ", ".join(f"{b['id']} {len(b['itens'])}" for b in fila["blocos"])
          + f" · faixa {fila['faixa']['rotulo']}" + (f" · {trocas} trocados (saíram do site)" if trocas else ""))
    return fila


# ---------- aviso no Telegram ----------

def bloco_da_vez(fila, agora=None):
    """O bloco cujo horário está a até 30 min à frente ou passou há menos de 90 min e ainda não foi avisado."""
    agora = agora or agora_brasilia()
    for bloco in fila["blocos"]:
        hora = datetime.fromisoformat(f"{fila['data']}T{bloco['hora']}:00").replace(tzinfo=BRASILIA)
        if hora - timedelta(minutes=30) <= agora <= hora + timedelta(minutes=90) and not bloco.get("avisado"):
            return bloco
    return None


def avisar(fila, bloco_id=None, agora=None):
    from robo import telegram
    token, chat_id = os.environ.get("TELEGRAM_TOKEN", "").strip(), os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    bloco = next((b for b in fila["blocos"] if b["id"] == bloco_id), None) if bloco_id else bloco_da_vez(fila, agora)
    if not bloco:
        print("Nenhum bloco para avisar agora.")
        return None
    if not (token and chat_id):
        print("Sem TELEGRAM_TOKEN/TELEGRAM_CHAT_ID: aviso não enviado.")
        return None
    if not bloco["itens"]:
        telegram.enviar_texto(token, chat_id, f"⏰ <b>Grupo · {bloco['id']}</b>\nSem produtos novos para este bloco hoje. Pode pular.")
    else:
        if bloco["tipo"] == "lista":
            corpo = f"Lista com {len(bloco['itens'])} produtos {bloco['faixa']['rotulo']}. O texto pronto vai logo abaixo."
        else:
            corpo = f"{len(bloco['itens'])} posts com foto:\n" + "\n".join(
                f"{i}. {post._nome_curto(o['nome'], 45)} · {post._moeda_curta(o['preco'])} ({o.get('plataforma', '')})"
                for i, o in enumerate(bloco["itens"], 1))
        texto = (f"⏰ <b>Hora de postar no grupo · {bloco['id']}</b>\n{bloco['titulo']}\n\n{corpo}\n\n"
                 "Abra o bloco e toque em <b>📲 Postar no grupo</b> em cada post.")
        botoes = [[{"text": f"📲 Abrir o bloco das {bloco['id']}", "url": f"{CENTRAL}?bloco={bloco['id']}"}]]
        telegram.enviar_post(token, chat_id, None, texto.replace("<b>", "").replace("</b>", ""), botoes=botoes)
        if bloco["tipo"] == "lista":
            telegram.enviar_post(token, chat_id, None, bloco["texto"])
    bloco["avisado"] = True
    _gravar(FILA, fila)
    print(f"Aviso do bloco {bloco['id']} enviado.")
    return bloco


if __name__ == "__main__":
    cartao.sincronizar()  # cartões já publicados no ramo "cartoes"
    fila = atualizar()
    if "--avisar" in sys.argv:
        pos = sys.argv.index("--avisar")
        alvo = sys.argv[pos + 1] if len(sys.argv) > pos + 1 else None
        avisar(fila, alvo)
    if "--mostrar" in sys.argv:
        for b in fila["blocos"]:
            print(f"\n===== {b['id']} · {b['titulo']} =====")
            if b["tipo"] == "lista":
                print(b["texto"])
            else:
                for i in b["itens"]:
                    print("\n" + i["post"])
    cartao.publicar()  # cartões novos da fila -> ramo "cartoes" (fora do histórico do main)
