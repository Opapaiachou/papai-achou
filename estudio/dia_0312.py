"""03/12: carrossel "Amigo secreto até R$ 50" no padrão aprovado.

Cartões de produto com semana.carrossel(); capa e fechamento com o Papai são trocados em capas_papai.gerar().
Curadoria do gerente de marketing em 02/12 à noite. Na hora de gerar só entra o que ainda está no site
(docs/ofertas.json) e custa até R$ 50; se faltar produto, completa com as melhores ofertas até R$ 50.
"""
import json, os
import semana as s

AMIGO_0312 = ["shopee-22894820805", "shopee-58222395374", "awin-30511-33153922645",
              "magalu-magalu-180883200", "shopee-22995173604", "magalu-magalu-230288700"]
NATAL = {"Crianças", "Presentes", "Maquiagem e beleza", "Casa e cozinha", "Moda", "Fitness", "Tecnologia útil", "Gamer"}
PASTA = os.path.join(s.SAIDA, "post_03-12-amigo-secreto")


def gerar():
    # paleta fixa: o risco do preço "de" sai em violeta (nada de vermelho/rosa fora do gorro)
    s.VERMELHO = s.VIOLETA
    ofs = {o["chave"]: o for o in json.load(open(s.OFERTAS, encoding="utf-8"))}
    lista = [ofs[c] for c in AMIGO_0312
             if c in ofs and ofs[c]["preco"] <= 50 and s.foto(ofs[c]["foto"]) is not None]
    for o in lista:
        s.USADOS.add(o["chave"])
    if len(lista) < 5:
        lista += s.escolher(6 - len(lista), categorias=NATAL, preco_max=50, min_desc=35, excluir=s.ACESSORIO_FRACO)
    s.carrossel(PASTA, "AMIGO SECRETO", "Amigo secreto *até R$ 50*", "Presente bom pra família toda",
                lista, "Mais presentes *no site*")
    print("carrossel 03/12:", len(lista), "produtos")


if __name__ == "__main__":
    gerar()
