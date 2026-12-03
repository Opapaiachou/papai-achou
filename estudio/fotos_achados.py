"""Baixa as fotos de achados escolhidos (docs/ofertas.json) para os vídeos de motion graphics.

Sai em saida/post_fotos-<data>/<chave>.jpg + achados.json (o workflow copia para midia/posts/).
"""
import io, json, os, urllib.request
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
CHAVES = [
    "magalu-magalu-180883200", "magalu-magalu-cckf6j9cea", "awin-79926-47026375136",
    "awin-51271-39253782293", "awin-51271-42317947047", "shopee-58211736942",
    "awin-17729-36997716912", "awin-30511-33153922645", "awin-17697-46911106111",
]


def gerar(data="03-12"):
    ofs = {o["chave"]: o for o in json.load(open(os.path.join(AQUI, "..", "docs", "ofertas.json"), encoding="utf-8"))}
    pasta = os.path.join(AQUI, "saida", f"post_fotos-{data}")
    os.makedirs(pasta, exist_ok=True)
    dados = []
    for k in CHAVES:
        o = ofs.get(k)
        if not o:
            continue
        try:
            with urllib.request.urlopen(urllib.request.Request(o["foto"], headers=UA), timeout=25) as r:
                im = Image.open(io.BytesIO(r.read())).convert("RGB")
            im.thumbnail((1000, 1000))
            im.save(os.path.join(pasta, k + ".jpg"), quality=90)
            dados.append({x: o.get(x) for x in ("chave", "nome", "preco", "preco_antigo", "desconto", "plataforma", "categoria", "curto")})
        except Exception as e:
            print("sem foto", k, e)
    json.dump(dados, open(os.path.join(pasta, "achados.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("fotos:", len(dados))


if __name__ == "__main__":
    gerar()
