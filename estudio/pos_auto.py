#!/usr/bin/env python3
"""Pós automático do Papai Achou (Diretor de imagens, 16/12/2026).

Problema que resolve: desde 10/12 os roteiros pedem flash, zoom punch, camera shake, blur reveal, light leak,
grain e split screen (estudio/pos_minimo.py e estudio/pos_split.py), mas o vídeo ia ao ar SEM o pós, porque
o passo era manual. Agora basta pôr o campo "pos" no vídeo do pedido (estudio/pedidos/<data>.json):

  "pos": {"split": {"titulo": "AS 3 LEMBRANCINHAS", "sub": "ATÉ R$ 15 CADA", "total": "R$ 36,54"}}
  "pos": {}                      -> só o pós mínimo (sem split)
  "pos": {"shake": 12.4}         -> tempo do camera shake (padrão: 0,85 s depois do 3º corte)
  "pos": {"spin": true}          -> (17/12) Spin transition + motion blur nos cortes entre os cartões
                                    (2º e 3º corte); ou "spin": [8.5, 12.5] com os tempos exatos
  "pos": {"glitch": true}        -> (18/12) Glitch transition na paleta (fantasmas limão/violeta + faixas)
                                    no 1º corte (gancho -> 1º cartão); ou "glitch": [3.5] com os tempos

O estúdio (posts.py, depois do gerador) roda este script: para cada vídeo com "pos" e sem
midia/videos/<nome>_pos.mp4, pega o render cru (estudio/saida3/<nome>.mp4 ou midia/videos/<nome>.mp4),
mede os cortes reais (scdet), aplica o split (se pedido) e o pós mínimo e grava estudio/saida3/<nome>_pos.mp4,
que o workflow publica em midia/videos/. Se algo falhar, o render cru continua lá (nada se perde).
O Gerente programa o <nome>_pos.mp4 (conferir "OK" no validar_video.py, que este script também roda).

Uso manual: python estudio/pos_auto.py [arquivo_pedido.json ...]
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, ".."))
SAIDA_V = os.path.join(AQUI, "saida3")
sys.path.insert(0, AQUI)
from pos_minimo import detectar_cortes  # noqa: E402


def _bruto(nome):
    for c in (os.path.join(SAIDA_V, nome + ".mp4"), os.path.join(RAIZ, "midia", "videos", nome + ".mp4")):
        if os.path.exists(c):
            return c
    return None


def processar(v):
    nome, pos = v["nome"], v.get("pos")
    if pos is None:
        return None
    if os.path.exists(os.path.join(RAIZ, "midia", "videos", nome + "_pos.mp4")) and not v.get("refazer"):
        return None
    bruto = _bruto(nome)
    if not bruto:
        return {"nome": nome + "_pos", "ok": False, "motivo": "render cru não encontrado"}
    cortes = detectar_cortes(bruto)
    if len(cortes) < 2:
        return {"nome": nome + "_pos", "ok": False, "motivo": f"cortes insuficientes: {cortes}"}
    os.makedirs(SAIDA_V, exist_ok=True)
    tmp = tempfile.mkdtemp()
    entrada = bruto
    sp = pos.get("split")
    if sp and len(cortes) >= 4:
        c1, c2, c3, c4 = cortes[:4]
        meio = os.path.join(tmp, "split.mp4")
        # quadro do fim de cada cartão (0,4 s antes do corte seguinte): o preço "por" já entrou com a fala
        cmd = [sys.executable, os.path.join(AQUI, "pos_split.py"), bruto, meio,
               "--quadros", f"{c2 - 0.4:.2f},{c3 - 0.4:.2f},{c4 - 0.4:.2f}", "--ini", f"{c4:.2f}",
               "--dur", str(sp.get("dur", 1.8)), "--titulo", sp["titulo"], "--total", sp["total"]]
        if sp.get("sub"):
            cmd += ["--sub", sp["sub"]]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0 and os.path.exists(meio):
            entrada = meio
        else:
            print("split falhou, segue só com o pós mínimo:", r.stderr[-400:])
    shake = pos.get("shake", (cortes[2] + 0.85) if len(cortes) >= 3 else cortes[-1] + 0.85)
    saida = os.path.join(SAIDA_V, nome + "_pos.mp4")
    cmd = [sys.executable, os.path.join(AQUI, "pos_minimo.py"), entrada, saida,
           "--cortes", ",".join(f"{c:.3f}" for c in cortes), "--shake", f"{shake:.2f}",
           "--crf", str(pos.get("crf", 26))]
    spin = pos.get("spin")
    if spin is True:
        spin = cortes[1:3]  # trocas de cartão (o 1º corte é o gancho; o 4º vai para o split/fecho)
    if spin:
        cmd += ["--spin", ",".join(f"{float(s):.3f}" for s in spin)]
    glitch = pos.get("glitch")
    if glitch is True:
        glitch = cortes[:1]  # (18/12) 1º corte: gancho -> 1º cartão
    if glitch:
        cmd += ["--glitch", ",".join(f"{float(s):.3f}" for s in glitch)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode != 0 or not os.path.exists(saida):
        return {"nome": nome + "_pos", "ok": False, "motivo": "pos_minimo falhou: " + r.stderr[-300:]}
    from validar_video import validar
    ok, problemas = validar(saida)
    if not ok:
        os.remove(saida)
        return {"nome": nome + "_pos", "ok": False, "motivo": "fora do padrão: " + "; ".join(problemas)}
    return {"nome": nome + "_pos", "ok": True, "formato": "1080x1920 9:16 H.264 30fps", "cortes": cortes,
            "split": bool(sp) and entrada != bruto, "spin": bool(spin), "glitch": bool(glitch), "arquivo": f"midia/videos/{nome}_pos.mp4",
            "url": f"https://raw.githubusercontent.com/Opapaiachou/papai-achou/main/midia/videos/{nome}_pos.mp4"}


def gerar(arquivos=None):
    arquivos = arquivos or sorted(glob.glob(os.path.join(AQUI, "pedidos", "*.json")))
    for arq in arquivos:
        try:
            ped = json.load(open(arq, encoding="utf-8"))
        except Exception as e:
            print("pedido ilegível:", arq, repr(e)[:200]); continue
        res = []
        for v in ped.get("videos", []):
            try:
                r = processar(v)
            except Exception as e:
                r = {"nome": v.get("nome", "?") + "_pos", "ok": False, "motivo": repr(e)[:300]}
            if r:
                print(r); res.append(r)
        if res:
            base = os.path.splitext(os.path.basename(arq))[0]
            pasta = os.path.join(AQUI, "saida", f"post_pedido-{base}")
            os.makedirs(pasta, exist_ok=True)
            json.dump(res, open(os.path.join(pasta, "resultado_pos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    gerar(sys.argv[1:] or None)
