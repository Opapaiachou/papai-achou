#!/usr/bin/env python3
"""Pós "prova do Papai": mostra o HISTÓRICO DE PREÇO real (dados/monitor_precos.json) por cima do vídeo.

Recursos do cardápio que o gerador não faz (nunca foram ao ar até 12/12):
- Freeze frame: o quadro do instante congela enquanto o cartão está na tela (o áudio segue normal, a duração não muda).
- Mask reveal: o gráfico é revelado da esquerda para a direita em 0,5 s (a linha "anda" no tempo).
- Typewriter: "Preço conferido em DD/MM" aparece letra por letra embaixo do cartão.
- Pop in: carimbo APROVADO (limão) ou CILADA (violeta escuro) entra em 3 quadros (135% -> 112% -> 100%).

Uso (antes do pos_minimo.py, para o flash/grain/zoom valerem também por cima do cartão):
  python estudio/pos_historico.py entrada.mp4 saida.mp4 \
     --caso "awin-17729-30355092813|KaBuM|5.2|2.4|APROVADO|ok" \
     --caso "awin-17729-38754300968|KaBuM|10.4|2.4|CILADA|cilada" --conferido 13/12
  caso = chave | loja | início (s) | duração (s) | texto do carimbo | ok/cilada
  --y = topo do cartão (padrão 560: abaixo do rosto do Papai no estilo moderno, acima dos 250 px de baixo).
Saída: 1080x1920, yuv420p, 30 fps, H.264, áudio copiado. Confira com estudio/validar_video.py.
Testado em 12/12 em 11-12_top3_ate_50 (19,5 s em ~20 s; validar_video OK).
"""
import argparse
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marca_png as mp  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def faixa_texto(texto, destino):
    f = mp.fonte(800, 46)
    tmp = Image.new("RGBA", (10, 10))
    bb = ImageDraw.Draw(tmp).textbbox((0, 0), texto, font=f)
    w, h = bb[2] - bb[0] + 60, bb[3] - bb[1] + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 22, fill=mp.ESCURO)
    d.text((30 - bb[0], 20 - bb[1]), texto, font=f, fill=mp.LIMAO)
    im.save(destino)
    return w, h, len(texto)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada")
    ap.add_argument("saida")
    ap.add_argument("--caso", action="append", required=True)
    ap.add_argument("--conferido", default="", help="DD/MM da conferência (vai no typewriter)")
    ap.add_argument("--y", type=int, default=560)
    ap.add_argument("--crf", default="20")
    a = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix="poshist_")
    entradas, filtros = ["-i", a.entrada], []
    atual, k = "[0:v]", 1
    x_card = (1080 - 960) // 2
    for n, c in enumerate(a.caso):
        chave, loja, ini, dur, carimbo, tipo = c.split("|")
        ini, dur = float(ini), float(dur)
        fim = ini + dur
        # freeze: quadro do início
        fz = os.path.join(tmp, f"fz{n}.png")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ini:.3f}", "-i", a.entrada, "-frames:v", "1", fz], check=True)
        g = mp.grafico_preco(chave, os.path.join(tmp, f"g{n}.png"), loja=loja)
        tw, th, nch = faixa_texto(f"Preço conferido em {a.conferido}" if a.conferido else "Preço conferido pelo robô",
                                  os.path.join(tmp, f"t{n}.png"))
        sel = [mp.selo(carimbo, os.path.join(tmp, f"s{n}_{i}.png"), tipo, tam=s) for i, s in enumerate((1.35, 1.12, 1.0))]
        entradas += ["-i", fz,
                     "-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}", "-i", g,
                     "-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}", "-i", os.path.join(tmp, f"t{n}.png")]
        for s in sel:
            entradas += ["-i", s]
        iz, ig, it, s0, s1, s2 = k, k + 1, k + 2, k + 3, k + 4, k + 5
        k += 6
        en = f"enable='between(t,{ini:.3f},{fim:.3f})'"
        # 1) freeze frame
        filtros.append(f"{atual}[{iz}:v]overlay=0:0:{en}[f{n}a]")
        # 2) mask reveal do gráfico (esquerda -> direita em 0,5 s)
        filtros.append(f"[{ig}:v]format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':"
                       f"a='alpha(X,Y)*lt(X,W*min(1,T/0.5))',setpts=PTS+{ini:.3f}/TB[g{n}]")
        filtros.append(f"[f{n}a][g{n}]overlay={x_card}:{a.y}:eof_action=pass[f{n}b]")
        # 3) typewriter: letra por letra (45 ms) a partir de 0,6 s
        filtros.append(f"[{it}:v]format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':"
                       f"a='alpha(X,Y)*lt(X,W*min(1,floor(max(0,T-0.6)/0.045)/{nch}))',setpts=PTS+{ini:.3f}/TB[t{n}]")
        filtros.append(f"[f{n}b][t{n}]overlay={x_card}:{a.y + 720}:eof_action=pass[f{n}c]")
        # 4) pop in do carimbo aos 0,8 s (3 tamanhos, 1 quadro cada, depois fica)
        tp = ini + 0.8
        q = 1 / 30
        cx, cy = 540, a.y + 930  # centro do carimbo: logo abaixo da faixa "Preço conferido"
        prev = f"f{n}c"
        for i, (si, de, ate) in enumerate(((s0, tp, tp + q), (s1, tp + q, tp + 2 * q), (s2, tp + 2 * q, fim))):
            w, h = Image.open(sel[i]).size
            filtros.append(f"[{prev}][{si}:v]overlay={cx - w // 2}:{cy - h // 2}:"
                           f"enable='between(t,{de:.4f},{ate:.4f})'[f{n}s{i}]")
            prev = f"f{n}s{i}"
        atual = f"[{prev}]"
    filtros.append(f"{atual}setsar=1,format=yuv420p[v]")
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *entradas,
           "-filter_complex", ";".join(filtros), "-map", "[v]", "-map", "0:a?",
           "-c:v", "libx264", "-profile:v", "high", "-crf", a.crf, "-preset", "medium", "-r", "30",
           "-c:a", "copy", "-movflags", "+faststart", a.saida]
    r = subprocess.run(cmd)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
