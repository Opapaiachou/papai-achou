"""Baixa as fotos de achados escolhidos (docs/ofertas.json) para os vídeos de motion graphics.

Sai em saida/post_fotos-<data>/<chave>.jpg + achados.json (o workflow copia para midia/posts/).
"""
import io, json, os, urllib.request
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
CHAVES = [
    "shopee-58264863200", "magalu-magalu-ded631k4h8", "magalu-magalu-217546600",
    "awin-17729-38657632186", "magalu-magalu-cedba4jdjf", "shopee-20397786258",
    "awin-17697-46419102360", "awin-17697-46991075407", "magalu-magalu-gehfjb5389",
    "shopee-58266689128", "shopee-55813452549", "magalu-magalu-kd84e0kd11",
    "awin-17697-46134944223", "shopee-22995173604", "shopee-58220917080",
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
