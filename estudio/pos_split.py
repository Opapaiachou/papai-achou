#!/usr/bin/env python3
"""Pós "Split screen" do Papai Achou: os 3 achados lado a lado + o total, por cima do vídeo.

Uso:
  python estudio/pos_split.py entrada.mp4 saida.mp4 --quadros 5.5,9.5,13.5 --ini 15.5 \
      --titulo "OS 3 PRESENTES" --total "R$ 81,98" [--sub "ATÉ R$ 50 CADA"] [--dur 1.8]

O que faz (sem mudar a duração nem o áudio):
- tira 1 quadro de cada cartão de produto (--quadros, no meio de cada cartão do render C) e recorta a área da foto + preço;
- monta uma tela violeta #5B2EFF -> #1A0B5C com as 3 colunas (split screen em 3), título branco e total em limão #C6F432;
- entra em --ini por --dur s: fundo em fade de 4 quadros, colunas em Slide in de baixo com 0,12 s de atraso entre elas,
  total em Pop in (135% -> 112% -> 100%) aos 0,45 s.
Nada nos 250 px de baixo nem a menos de 60 px da borda. Paleta fixa. Saída 1080x1920, yuv420p, 30 fps, áudio copiado.
Testado em 13/12 com midia/videos/11-12_top3_ate_50.mp4 (validar_video.py OK).
"""
import argparse
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marca_png import fonte, VIOLETA, ESCURO, LIMAO, LILAS, BRANCO  # noqa: E402

W, H = 1080, 1920
COL_W, COL_H = 300, 520
COL_Y = 560
GAP = 30  # 3*300 + 2*30 = 960 -> margem de 60 px dos dois lados


def quadro(arq, t, destino):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", arq, "-frames:v", "1", destino], check=True)


def coluna(png_quadro, destino):
    im = Image.open(png_quadro).convert("RGB")
    # cartão do estilo C: foto + nome + de/por ficam entre y 150 e 1780, x 90 a 990 (16/12: o "por" do render atual fica em y ~1700)
    im = im.crop((90, 150, 990, 1780))
    im.thumbnail((COL_W - 16, COL_H - 16), Image.LANCZOS)
    card = Image.new("RGBA", (COL_W, COL_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, COL_W - 1, COL_H - 1), radius=28, fill=LILAS, outline=LIMAO, width=6)
    card.paste(im, ((COL_W - im.width) // 2, (COL_H - im.height) // 2))
    card.save(destino)


def centro(d, y, txt, f, cor, peso=None, tam=None):
    w = d.textlength(txt, font=f)
    # 17/12: "AS 3 LEMBRANCINHAS" saiu de x 19 a 1059 (fora da margem de 60 px): reduz a fonte até caber em W-120
    while peso and tam and w > W - 120 and tam > 40:
        tam -= 4
        f = fonte(peso, tam)
        w = d.textlength(txt, font=f)
    d.text(((W - w) / 2, y), txt, font=f, fill=cor)


def fundo(titulo, sub, destino):
    im = Image.new("RGBA", (W, H))
    top, bot = (0x5B, 0x2E, 0xFF), (0x1A, 0x0B, 0x5C)
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)) + (255,))
    centro(d, 300, titulo, fonte(900, 92), BRANCO, 900, 92)
    if sub:
        centro(d, 420, sub, fonte(800, 52), LILAS, 800, 52)
    im.save(destino)


def total_png(total, destino):
    f = fonte(900, 150)
    tmp = Image.new("RGBA", (10, 10))
    w = int(ImageDraw.Draw(tmp).textlength(total, font=f)) + 80
    im = Image.new("RGBA", (w, 210), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 209), radius=40, fill=LIMAO)
    d.text((40, 10), total, font=f, fill=ESCURO)
    if w > W - 120:
        im = im.resize((W - 120, int(210 * (W - 120) / w)), Image.LANCZOS)
    im.save(destino)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada")
    ap.add_argument("saida")
    ap.add_argument("--quadros", required=True, help="3 tempos (s), um no meio de cada cartão de produto")
    ap.add_argument("--ini", type=float, required=True, help="início do split (s), ex.: corte do nº 1 para o fecho")
    ap.add_argument("--dur", type=float, default=1.8)
    ap.add_argument("--titulo", default="OS 3 PRESENTES")
    ap.add_argument("--sub", default="")
    ap.add_argument("--total", required=True)
    ap.add_argument("--crf", default="20")
    a = ap.parse_args()
    ts = [float(x) for x in a.quadros.split(",")]
    if len(ts) != 3:
        raise SystemExit("--quadros precisa de 3 tempos")

    tmp = tempfile.mkdtemp(prefix="split_")
    cols = []
    for i, t in enumerate(ts):
        q = os.path.join(tmp, f"q{i}.png")
        quadro(a.entrada, t, q)
        c = os.path.join(tmp, f"c{i}.png")
        coluna(q, c)
        cols.append(c)
    bg = os.path.join(tmp, "bg.png")
    fundo(a.titulo, a.sub, bg)
    tt = os.path.join(tmp, "total.png")
    total_png(a.total, tt)
    tw, th = Image.open(tt).size

    s, e = a.ini, a.ini + a.dur
    en = f"between(t,{s:.3f},{e:.3f})"
    fc = [f"[1:v]format=rgba,fade=t=in:st={s:.3f}:d=0.13:alpha=1,setpts=PTS[bg]",
          f"[0:v][bg]overlay=0:0:enable='{en}'[v0]"]
    last = "v0"
    for i in range(3):
        t0 = s + 0.08 + 0.12 * i
        x = 60 + i * (COL_W + GAP)
        # Slide in de baixo (200 px em 0,25 s, ease-out)
        y = f"{COL_Y}+200*pow(max(0,1-(t-{t0:.3f})/0.25),2)"
        fc.append(f"[{last}][{i + 2}:v]overlay=x={x}:y='{y}':enable='between(t,{t0:.3f},{e:.3f})'[v{i + 1}]")
        last = f"v{i + 1}"
    # total em Pop in: 3 tamanhos em sequência (135%, 112%, 100%)
    tp = s + 0.45
    fc.append("[5:v]split=3[p0][p1][p2]")
    for j, (k, d0, d1) in enumerate([(1.35, 0, 1 / 30), (1.12, 1 / 30, 2 / 30), (1.0, 2 / 30, None)]):
        w2, h2 = int(tw * k) // 2 * 2, int(th * k) // 2 * 2
        fc.append(f"[p{j}]scale={w2}:{h2}[s{j}]")
        a0 = tp + d0
        a1 = e if d1 is None else tp + d1
        fc.append(f"[{last}][s{j}]overlay=x=(W-w)/2:y={COL_Y + COL_H + 70}-(h-{th})/2:enable='between(t,{a0:.3f},{a1:.3f})'[t{j}]")
        last = f"t{j}"
    fc.append(f"[{last}]scale={W}:{H}:flags=lanczos,setsar=1,fps=30,format=yuv420p[out]")

    cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.entrada, "-loop", "1", "-i", bg]
    for c in cols:
        cmd += ["-loop", "1", "-i", c]
    cmd += ["-loop", "1", "-i", tt, "-filter_complex", ";".join(fc), "-map", "[out]", "-map", "0:a?",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", a.crf, "-c:a", "copy", "-shortest",
            "-movflags", "+faststart", a.saida]
    subprocess.run(cmd, check=True)
    print("ok:", a.saida)


if __name__ == "__main__":
    main()
