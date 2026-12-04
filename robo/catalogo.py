"""Publica o catálogo completo das marcas (páginas de marca do site) no ramo "catalogo" do GitHub.

Por que um ramo separado: o catálogo tem dezenas de milhares de produtos e muda a cada rodada. No ramo
"catalogo" ele é substituído inteiro (um único commit, sem histórico), então o repositório não incha.
O site lê os arquivos em https://raw.githubusercontent.com/Opapaiachou/papai-achou/catalogo/marcas/...

Arquivos:
  marcas/indice.json            {"atualizado": "...", "marcas": {"Nike": {"slug": "nike", "total": 4120, "partes": 3}}}
  marcas/<slug>/<n>.json        até POR_ARQUIVO produtos em listas compactas:
                                [chave, nome, preco, preco_antigo, desconto, categoria, foto, link]
"""

import json
import os
import re
import shutil
import subprocess
import tempfile
import unicodedata
from datetime import datetime, timezone

from robo import curadoria, post, regras

RAIZ = os.path.dirname(os.path.dirname(__file__))
RAMO = "catalogo"
POR_ARQUIVO = 2000


def slug(marca):
    texto = unicodedata.normalize("NFKD", marca.lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", texto).strip("-") or "marca"


def montar(catalogos, pasta, agora=None):
    """Grava os arquivos do catálogo em `pasta`. catalogos: {marca: [itens]}. Devolve o índice."""
    agora = (agora or datetime.now(timezone.utc)).isoformat()
    indice = {"atualizado": agora, "marcas": {}}
    for marca, itens in sorted(catalogos.items()):
        linhas = []
        for item in itens:
            if regras.motivo_bloqueio(item["nome"]):
                continue
            nome = post._limpar_nome(item["nome"], limite=80)
            categoria = curadoria.categoria_final(nome, item.get("categoria") or "Outros")
            linhas.append([item["chave"], nome, round(item["preco"], 2),
                           round(item["preco_antigo"], 2) if item.get("preco_antigo") else None,
                           item.get("desconto") or 0, categoria, item.get("foto") or "", item["link"]])
        if not linhas:
            continue
        s = slug(marca)
        os.makedirs(os.path.join(pasta, "marcas", s), exist_ok=True)
        partes = 0
        for i in range(0, len(linhas), POR_ARQUIVO):
            partes += 1
            with open(os.path.join(pasta, "marcas", s, f"{partes}.json"), "w", encoding="utf-8") as f:
                json.dump(linhas[i:i + POR_ARQUIVO], f, ensure_ascii=False, separators=(",", ":"))
        indice["marcas"][marca] = {"slug": s, "total": len(linhas), "partes": partes}
    with open(os.path.join(pasta, "marcas", "indice.json"), "w", encoding="utf-8") as f:
        json.dump(indice, f, ensure_ascii=False, indent=1)
    return indice


def _git(*args, env=None):
    return subprocess.run(["git", "-C", RAIZ, *args], check=True, capture_output=True, text=True, env=env).stdout.strip()


def _anterior(pasta):
    """Copia para `pasta` o catálogo publicado antes (marca cujo feed falhou nesta rodada mantém o que tinha)."""
    try:
        _git("fetch", "-q", "--depth=1", "origin", RAMO)
        texto = _git("show", f"FETCH_HEAD:marcas/indice.json")
        return json.loads(texto)
    except Exception:
        return None


def publicar(catalogos):
    """Monta o catálogo e faz um commit único (sem histórico) no ramo "catalogo", com push forçado."""
    if not catalogos:
        print("Catálogo das marcas: nenhuma marca lida nesta rodada; o catálogo publicado continua o mesmo.")
        return None
    pasta = tempfile.mkdtemp(prefix="catalogo-")
    try:
        indice = montar(catalogos, pasta)
        # Marcas que não vieram nesta rodada (feed fora do ar): copia os arquivos já publicados.
        antigo = _anterior(pasta)
        if antigo:
            for marca, info in antigo.get("marcas", {}).items():
                if marca in indice["marcas"]:
                    continue
                try:
                    os.makedirs(os.path.join(pasta, "marcas", info["slug"]), exist_ok=True)
                    for n in range(1, info["partes"] + 1):
                        conteudo = _git("show", f"FETCH_HEAD:marcas/{info['slug']}/{n}.json")
                        with open(os.path.join(pasta, "marcas", info["slug"], f"{n}.json"), "w", encoding="utf-8") as f:
                            f.write(conteudo)
                    indice["marcas"][marca] = info
                except Exception:
                    continue
            with open(os.path.join(pasta, "marcas", "indice.json"), "w", encoding="utf-8") as f:
                json.dump(indice, f, ensure_ascii=False, indent=1)
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(pasta, ".indice-git"),
                   GIT_AUTHOR_NAME="robo-papai-achou", GIT_AUTHOR_EMAIL="robo@users.noreply.github.com",
                   GIT_COMMITTER_NAME="robo-papai-achou", GIT_COMMITTER_EMAIL="robo@users.noreply.github.com")
        subprocess.run(["git", "-C", RAIZ, "--work-tree", pasta, "add", "-A", "marcas"], check=True, env=env,
                       capture_output=True)
        arvore = _git("write-tree", env=env)
        commit = _git("commit-tree", arvore, "-m", "Catálogo das marcas (substituído a cada rodada)", env=env)
        _git("push", "-q", "--force", "origin", f"{commit}:refs/heads/{RAMO}")
        total = sum(i["total"] for i in indice["marcas"].values())
        resumo = ", ".join(f"{m} {i['total']}" for m, i in indice["marcas"].items())
        print(f"Catálogo das marcas publicado: {total} produtos ({resumo}).")
        return indice
    finally:
        shutil.rmtree(pasta, ignore_errors=True)
