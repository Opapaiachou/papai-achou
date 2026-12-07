"""Envio das ofertas para o seu chat privado pelo robô oficial do Telegram."""

import json
import os
import time

import requests

API = "https://api.telegram.org/bot{token}/{metodo}"
LIMITE_LEGENDA = 1024


def _chamar(token, metodo, dados, tentativas=3, arquivo=None):
    """Chama a API do Telegram. Se ele demorar ou cair, tenta de novo antes de desistir.
    arquivo: (campo, caminho) para mandar uma imagem que está só no disco (ex.: o cartão recém-criado)."""
    for tentativa in range(1, tentativas + 1):
        try:
            if arquivo:
                with open(arquivo[1], "rb") as f:
                    resposta = requests.post(API.format(token=token, metodo=metodo), data=dados,
                                             files={arquivo[0]: (os.path.basename(arquivo[1]), f, "image/jpeg")}, timeout=60)
            else:
                resposta = requests.post(API.format(token=token, metodo=metodo), data=dados, timeout=60)
            corpo = resposta.json()
        except (requests.RequestException, ValueError) as erro:
            if tentativa == tentativas:
                raise RuntimeError(f"Telegram não respondeu a {metodo}: {erro}")
            time.sleep(5 * tentativa)
            continue
        if corpo.get("ok"):
            return corpo
        espera = (corpo.get("parameters") or {}).get("retry_after")
        if espera and tentativa < tentativas:  # limite de mensagens: espera o que o Telegram pedir
            time.sleep(int(espera) + 1)
            continue
        raise RuntimeError(f"Telegram recusou {metodo}: {corpo.get('description')}")


def enviar_post(token, chat_id, foto, texto, botoes=None):
    """Foto + texto puro (sem HTML), para copiar e colar no WhatsApp com os *asteriscos* intactos.

    botoes: lista de linhas de botões com link, ex.: [[{"text": "Abrir", "url": "https://..."}]].
    """
    extra = {"reply_markup": json.dumps({"inline_keyboard": botoes})} if botoes else {}
    local = bool(foto) and not str(foto).startswith("http") and os.path.exists(str(foto))
    base = {"chat_id": chat_id} if local else {"chat_id": chat_id, "photo": foto}
    arquivo = ("photo", foto) if local else None
    if foto and len(texto) <= LIMITE_LEGENDA:
        try:
            return _chamar(token, "sendPhoto", {**base, "caption": texto, **extra}, arquivo=arquivo)
        except RuntimeError:
            pass
    elif foto:
        try:
            _chamar(token, "sendPhoto", base, arquivo=arquivo)
        except RuntimeError:
            pass
    return _chamar(token, "sendMessage", {"chat_id": chat_id, "text": texto, "disable_web_page_preview": "true", **extra})


def enviar_oferta(token, chat_id, foto, legenda):
    """Manda a foto com a legenda. Se a legenda passar do limite, a foto vai sozinha e o texto em seguida."""
    if len(legenda) <= LIMITE_LEGENDA:
        try:
            return _chamar(token, "sendPhoto", {"chat_id": chat_id, "photo": foto, "caption": legenda, "parse_mode": "HTML"})
        except RuntimeError:
            pass  # foto recusada: manda só o texto
    else:
        try:
            _chamar(token, "sendPhoto", {"chat_id": chat_id, "photo": foto})
        except RuntimeError:
            pass
    return _chamar(token, "sendMessage", {"chat_id": chat_id, "text": legenda, "parse_mode": "HTML", "disable_web_page_preview": "false"})


def enviar_texto(token, chat_id, texto):
    return _chamar(token, "sendMessage", {"chat_id": chat_id, "text": texto, "parse_mode": "HTML"})
