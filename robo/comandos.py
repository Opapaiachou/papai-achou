"""Comandos do robô: ofertas COM DESCONTO ou de PREÇO CHEIO na hora, com o cartão e o texto do Papai Achou.

No Telegram, mande para o @papaiachou_ofertas_bot:
  /descontos        5 ofertas com desconto (de/por)
  /descontos 8      8 ofertas (máximo 10)
  /precocheio       5 produtos originais de marca, sem desconto (também /cheio)
  /ajuda            lista dos comandos
O workflow "comandos.yml" confere os pedidos a cada 5 minutos (o GitHub às vezes atrasa um pouco).
Também dá para pedir pelo GitHub: Actions › Comandos do robô › Run workflow (tipo e quantidade).

De onde vêm os produtos:
- desconto: achados do site (docs/ofertas.json) + produtos com desconto das marcas (dados/compartilhar.json);
- preço cheio: dados/preco_cheio.json + produtos de preço cheio das marcas (dados/compartilhar.json).
Regras: rodízio de lojas, sem produto parecido, sem repetir o que um comando mandou nos últimos DIAS_SEM_REPETIR
dias, e produto sem foto/cartão não vai (regra do Bruno).

Uso: python -m robo.comandos                         lê os comandos novos do Telegram
     python -m robo.comandos --tipo descontos --qtd 5   manda direto (Run workflow)
     python -m robo.comandos --tipo cheio --mostrar     só mostra na tela o que mandaria
"""

import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone

from robo import cartao, links, post, regras, semelhanca, telegram

RAIZ = os.path.dirname(os.path.dirname(__file__))
OFERTAS = os.path.join(RAIZ, "docs", "ofertas.json")
COMPARTILHAR = os.path.join(RAIZ, "dados", "compartilhar.json")
PRECO_CHEIO = os.path.join(RAIZ, "dados", "preco_cheio.json")
ENVIADOS = os.path.join(RAIZ, "dados", "comandos_enviados.json")
OFFSET = os.path.join(RAIZ, "dados", "telegram_offset.json")
BRASILIA = timezone(timedelta(hours=-3))
PADRAO, MAXIMO = 5, 10
DIAS_SEM_REPETIR = 3
PEDIDO_VELHO = 6 * 60 * 60      # comando com mais de 6 horas é ignorado (o agendamento do GitHub às vezes atrasa bastante)
DESCONTO_MINIMO = 10
TIPOS = {"descontos": "desconto", "desconto": "desconto", "ofertas": "desconto",
         "precocheio": "cheio", "preco_cheio": "cheio", "cheio": "cheio", "originais": "cheio"}
TITULOS = {"desconto": "🔥 Ofertas com desconto", "cheio": "🏷️ Originais de marca (preço cheio)"}
COMANDOS_MENU = [
    {"command": "descontos", "description": "Ofertas com desconto (ex.: /descontos 8)"},
    {"command": "precocheio", "description": "Originais de marca, preço cheio (ex.: /precocheio 8)"},
    {"command": "ajuda", "description": "Como usar os comandos"},
]
AJUDA = ("🤖 <b>Comandos do Papai Achou</b>\n\n"
         "/descontos – 5 ofertas com desconto\n"
         "/precocheio – 5 originais de marca (preço cheio)\n\n"
         "Quer outra quantidade? Coloque o número: <code>/descontos 8</code> (até 10).\n"
         "Cada oferta chega com o cartão e o texto prontos para compartilhar.")


def _ler(caminho, padrao):
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return padrao


def _gravar(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1, sort_keys=True)


def agora():
    return datetime.now(BRASILIA)


# ---------- escolha ----------

def candidatos(tipo):
    """Todos os produtos possíveis para o tipo, sem chave repetida."""
    lista = []
    extras = _ler(COMPARTILHAR, [])
    if isinstance(extras, dict):
        extras = extras.get("ofertas") or extras.get("itens") or []
    if tipo == "desconto":
        lista += [o for o in _ler(OFERTAS, []) if not o.get("preco_cheio")]
        lista += [o for o in extras if not o.get("preco_cheio")]
        lista = [o for o in lista if o.get("preco_antigo") and (o.get("desconto") or 0) >= DESCONTO_MINIMO]
    else:
        # Primeiro os da Central de Postagem (lá o botão "Postar com foto" já acha o produto).
        lista += [o for o in extras if o.get("preco_cheio")]
        lista += [dict(o, preco_cheio=True) for o in _ler(PRECO_CHEIO, [])]
        lista = [dict(o, preco_antigo=None, desconto=0) for o in lista]
    vistos, saida = set(), []
    for o in lista:
        chave = o.get("chave")
        if not chave or chave in vistos or not o.get("preco") or not o.get("link") or not (o.get("foto") or o.get("foto_post")):
            continue
        if regras.motivo_bloqueio(o.get("nome") or ""):
            continue
        vistos.add(chave)
        saida.append(o)
    return saida


def _nota(o, tipo):
    if tipo == "desconto":
        return min(o.get("desconto") or 0, 64) + (6 if o.get("plataforma") not in ("Shopee", "Magalu") else 0)
    return 0


def escolher(tipo, qtd, enviados=None, momento=None):
    """Melhores primeiro (desconto) ou rodízio do dia (preço cheio), alternando as lojas."""
    momento = momento or agora()
    enviados = enviados if enviados is not None else _ler(ENVIADOS, {})
    limite = (momento - timedelta(days=DIAS_SEM_REPETIR)).isoformat()
    recentes = {c for c, d in enviados.items() if d >= limite}
    lista = [o for o in candidatos(tipo) if o["chave"] not in recentes]
    if tipo == "desconto":
        lista.sort(key=lambda o: _nota(o, tipo), reverse=True)
    else:  # muda a cada pedido: hora + chave
        semente = momento.strftime("%Y%m%d%H%M")
        lista.sort(key=lambda o: hash((semente, o["chave"])))
    # Alterna as lojas: cada loja entra uma vez por volta, a de melhor oferta primeiro.
    por_loja = {}
    for o in lista:
        por_loja.setdefault(o.get("plataforma") or "?", []).append(o)
    filas = sorted(por_loja.values(), key=lambda f: -_nota(f[0], tipo))
    ordem = []
    while any(filas):
        for fila in filas:
            if fila:
                ordem.append(fila.pop(0))
    return semelhanca.sem_repetidos(ordem, limite=qtd * 3)  # folga para produto sem cartão


# ---------- envio ----------

def _botoes(o, texto):
    com_foto = [{"text": "📲 Postar com foto", "url": post.link_central(o["chave"])}]
    so_texto = [{"text": "💬 Abrir no WhatsApp", "url": post.link_whatsapp(texto)}]
    return com_foto, so_texto


def mandar(tipo, qtd, token, chat_id, momento=None, cabecalho=True):
    """Manda até qtd ofertas do tipo, cada uma com o cartão. Devolve as enviadas."""
    momento = momento or agora()
    qtd = max(1, min(int(qtd or PADRAO), MAXIMO))
    enviados = _ler(ENVIADOS, {})
    fila = escolher(tipo, qtd, enviados, momento)
    if not fila:
        telegram.enviar_texto(token, chat_id, f"{TITULOS[tipo]}\nNão achei produtos novos agora. Tente mais tarde.")
        return []
    if cabecalho:
        telegram.enviar_texto(token, chat_id, f"<b>{TITULOS[tipo]}</b> · {qtd} achados com cartão e texto prontos")
    mandadas = []
    links.gerar(fila[: qtd * 2])  # link curto opapaiachou.com.br/o/... de cada uma (dados/links_curtos.json)
    for o in fila:
        if len(mandadas) >= qtd:
            break
        imagem = cartao.garantir(o, local=True)
        if not imagem:  # sem foto não vai (nem no post nem no vídeo)
            continue
        texto = post.texto_canal(o)
        com_foto, so_texto = _botoes(o, texto)
        try:
            try:
                telegram.enviar_post(token, chat_id, imagem, texto, botoes=[com_foto, so_texto])
            except RuntimeError:
                telegram.enviar_post(token, chat_id, imagem, texto, botoes=[com_foto])
        except RuntimeError as erro:
            print(f"Aviso: não consegui mandar {o['chave']}: {erro}")
            continue
        enviados[o["chave"]] = momento.isoformat(timespec="minutes")
        mandadas.append(o)
        time.sleep(1)
    limite = (momento - timedelta(days=10)).isoformat()
    _gravar(ENVIADOS, {c: d for c, d in enviados.items() if d >= limite})
    print(f"{TITULOS[tipo]}: {len(mandadas)} enviadas (" + ", ".join(o.get("plataforma", "?") for o in mandadas) + ")")
    return mandadas


# ---------- leitura dos comandos do Telegram ----------

def interpretar(texto):
    """'/descontos 8' -> ('desconto', 8); '/ajuda' -> ('ajuda', 0); outra coisa -> None."""
    achado = re.match(r"^/([a-z_]+)(?:@\w+)?(?:\s+(\d+))?", (texto or "").strip().lower())
    if not achado:
        return None
    nome, numero = achado.group(1), achado.group(2)
    if nome in ("ajuda", "start", "help"):
        return ("ajuda", 0)
    if nome in TIPOS:
        return (TIPOS[nome], int(numero) if numero else PADRAO)
    return None


def ler_telegram(token, chat_id):
    """Pega as mensagens novas do robô, responde os comandos do Bruno e guarda até onde leu."""
    estado = _ler(OFFSET, {})
    if not estado.get("menu"):
        try:
            telegram._chamar(token, "setMyCommands", {"commands": json.dumps(COMANDOS_MENU)})
            estado["menu"] = True
        except RuntimeError as erro:
            print(f"Aviso menu de comandos: {erro}")
    dados = {"timeout": 0, "allowed_updates": json.dumps(["message"])}
    if estado.get("offset"):
        dados["offset"] = estado["offset"]
    resposta = telegram._chamar(token, "getUpdates", dados)
    pedidos = []
    for upd in resposta.get("result", []):
        estado["offset"] = upd["update_id"] + 1
        msg = upd.get("message") or {}
        if str((msg.get("chat") or {}).get("id")) != str(chat_id):
            continue  # só o Bruno manda no robô
        if time.time() - (msg.get("date") or 0) > PEDIDO_VELHO:
            continue
        cmd = interpretar(msg.get("text"))
        if cmd:
            pedidos.append(cmd)
    _gravar(OFFSET, estado)
    if resposta.get("result"):  # confirma a leitura no próprio Telegram: o mesmo pedido nunca é atendido duas vezes
        try:
            telegram._chamar(token, "getUpdates", {"offset": estado["offset"], "limit": 1, "timeout": 0})
        except RuntimeError as erro:
            print(f"Aviso ao confirmar leitura: {erro}")
    if not pedidos:
        print("Nenhum comando novo.")
    for tipo, qtd in pedidos[:4]:  # no máximo 4 pedidos por vez
        if tipo == "ajuda":
            telegram.enviar_texto(token, chat_id, AJUDA)
        else:
            mandar(tipo, qtd, token, chat_id)
    return pedidos


def _variavel(nome):
    valor = os.environ.get(nome, "").strip()
    if not valor:
        sys.exit(f"Falta o segredo {nome}.")
    return valor


if __name__ == "__main__":
    args = sys.argv[1:]
    tipo = TIPOS.get(args[args.index("--tipo") + 1].lower().replace(" ", "").replace("ç", "c")) if "--tipo" in args else None
    qtd = int(args[args.index("--qtd") + 1]) if "--qtd" in args and args[args.index("--qtd") + 1].isdigit() else PADRAO
    if "--mostrar" in args:
        for t in ([tipo] if tipo else ["desconto", "cheio"]):
            print(f"\n== {TITULOS[t]} ==")
            for o in escolher(t, qtd)[:qtd]:
                print(f"- {o.get('plataforma')} | {o['nome'][:60]} | R$ {o['preco']} | de {o.get('preco_antigo')}")
        sys.exit(0)
    token, chat_id = _variavel("TELEGRAM_TOKEN"), _variavel("TELEGRAM_CHAT_ID")
    if tipo or "--tipo" in args:
        tipos = ["desconto", "cheio"] if (tipo is None) else [tipo]  # "os dois"
        for t in tipos:
            mandar(t, qtd, token, chat_id)
    else:
        ler_telegram(token, chat_id)
