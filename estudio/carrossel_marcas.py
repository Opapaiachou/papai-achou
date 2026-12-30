"""Carrossel de ofertas no padrão aprovado (capa e fecho com o Papai, cartões com loja, selo, de/por). Sem voz e sem créditos.

Uso: python carrossel_marcas.py pasta_saida '{"kicker":"...","linha1":"...","linha2":"...","sub":"...","fecho1":"...","fecho2":"...","chaves":["..."],"nomes":{"chave":"nome curto"}}'
Preços sempre do docs/ofertas.json; produto fora do site interrompe a geração.
Regra dos 100 (Bruno): abaixo de R$ 100 o selo mostra a porcentagem; de R$ 100 para cima, os reais a menos.
"""
import json, os, sys
from PIL import Image
import capas_papai as cp, semana as s, motor as m

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PAPAI = os.path.join(RAIZ, "midia", "papai", "lupa_sem_gorro.jpg")


def main(pasta, c):
    of = {o["chave"]: o for o in json.load(open(os.path.join(RAIZ, "docs", "ofertas.json"), encoding="utf-8"))}
    fora = [k for k in c["chaves"] if k not in of]
    if fora:
        sys.exit("fora do site: " + ", ".join(fora))
    os.makedirs(pasta, exist_ok=True)
    foto = Image.open(PAPAI).convert("RGB")
    T = len(c["chaves"]) + 2
    cp.capa(foto, c["kicker"], c["linha1"], c["linha2"], c["sub"], os.path.join(pasta, "01.jpg"))
    for i, k in enumerate(c["chaves"]):
        o = dict(of[k], nome=c.get("nomes", {}).get(k, of[k]["nome"]))
        o["foto"] = o.get("foto_post") or o["foto"]
        s.slide_produto(i + 2, T, o).convert("RGB").save(os.path.join(pasta, f"{i + 2:02d}.jpg"), quality=92)
    cp.fecho(foto, c["fecho1"], c["fecho2"], os.path.join(pasta, f"{T:02d}.jpg"))


if __name__ == "__main__":
    main(sys.argv[1], json.loads(sys.argv[2]))
