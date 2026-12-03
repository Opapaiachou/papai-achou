"""Baixa as fotos de achados escolhidos (docs/ofertas.json) para os vídeos de motion graphics.

Sai em saida/post_fotos-<data>/<chave>.jpg + achados.json (o workflow copia para midia/posts/).
"""
import io, json, os, time, urllib.request
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
      "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8"}
CHAVES = [
    "magalu-magalu-ded631k4h8", "magalu-magalu-217546600", "magalu-magalu-cedba4jdjf", "magalu-magalu-gehfjb5389",
    "shopee-21527979819", "shopee-23595168090", "awin-17729-44980103673", "shopee-45419752955",
]


def baixar(url):
    for tentativa in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return Image.open(io.BytesIO(r.read())).convert("RGB")
        except Exception as e:
            print("tentativa", tentativa + 1, url[:70], e)
            time.sleep(3)
    return None


def gerar(data="03-12"):
    ofs = {o["chave"]: o for o in json.load(open(os.path.join(AQUI, "..", "docs", "ofertas.json"), encoding="utf-8"))}
    pasta = os.path.join(AQUI, "saida", f"post_fotos-{data}")
    os.makedirs(pasta, exist_ok=True)
    dados = []
    for k in CHAVES:
        o = ofs.get(k)
        if not o:
            print("fora do site", k)
            continue
        im = baixar(o["foto"])
        if im is None:
            continue
        im.thumbnail((1000, 1000))
        im.save(os.path.join(pasta, k + ".jpg"), quality=90)
        dados.append({x: o.get(x) for x in ("chave", "nome", "preco", "preco_antigo", "desconto", "plataforma", "categoria", "curto")})
    json.dump(dados, open(os.path.join(pasta, "achados.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("fotos:", len(dados))


if __name__ == "__main__":
    gerar()
