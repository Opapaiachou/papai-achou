#!/usr/bin/env python3
"""Pós mínimo do Papai Achou: aplica recursos do cardápio que o gerador não faz.

Uso:
  python estudio/pos_minimo.py midia/videos/<nome>.mp4 midia/videos/<nome>_pos.mp4 [--cortes 3.5,7.5] [--precos 5.2,9.1] [--shake 13.0]

O que entra (tudo dentro da paleta, sem mexer no áudio nem no tamanho):
- Flash lilás #F4F1FF de 3 quadros em cada corte (transição "Flash").  Cortes: --cortes ou detecção automática (scdet).
- Zoom punch (+8% em 0,25 s) em cada --precos (ou 0,4 s depois de cada corte, se não informar).
- Camera shake de 5 quadros nos tempos de --shake (pouso do preço do nº 1 / total).
- Blur reveal do gancho (desfocado -> nítido em 0,35 s; --blur 0 desliga).
- Light leak lilás no canto de cima nos primeiros 0,9 s (gancho), film grain leve no vídeo todo.
- (17/12) --spin 8.5,12.5: Spin transition nesses cortes (giro de até 14° em 5 quadros, 2 antes e 2 depois
  do corte, cantos em violeta escuro #1A0B5C) com Motion blur (tmix de 3 quadros) no mesmo trecho.
- (18/12) --glitch 3.5: Glitch transition DENTRO DA PALETA nesses cortes (5 quadros, 2 antes e 2 depois):
  2 "fantasmas" da imagem deslocados ±22 px, um tingido de limão #C6F432 e outro de violeta #5B2EFF
  (no lugar do RGB vermelho/ciano do glitch comum, que sai da paleta), e 2 faixas horizontais deslizadas.
Saída: 1080x1920, yuv420p, 30 fps, H.264 + AAC copiado. Confira depois com estudio/validar_video.py.
Testado em 11/12 com 11-12_cesta_do_papai e 11-12_top3_ate_50 (19,5 s cada, ~35 s de processamento).
"""
import argparse
import re
import subprocess
import sys

LILAS = "0xF4F1FF"


def detectar_cortes(arq, limiar=10.0):
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", arq, "-vf", f"scdet=threshold={limiar}", "-an", "-f", "null", "-"],
        capture_output=True, text=True)
    ts = [float(x) for x in re.findall(r"lavfi\.scd\.time: ([0-9.]+)", r.stderr)]
    limpos = []
    for t in ts:  # cortes colados (1 quadro) contam uma vez só
        if t > 0.5 and (not limpos or t - limpos[-1] > 0.3):
            limpos.append(t)
    return limpos


def lista(s):
    return [float(x) for x in s.split(",") if x.strip()] if s else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada")
    ap.add_argument("saida")
    ap.add_argument("--cortes")
    ap.add_argument("--precos")
    ap.add_argument("--shake")
    ap.add_argument("--blur", default="0.35", help="duração do blur reveal no gancho (0 = desliga)")
    ap.add_argument("--spin", help="cortes com Spin transition + motion blur (ex.: 8.5,12.5)")
    ap.add_argument("--glitch", help="cortes com Glitch transition na paleta (ex.: 3.5)")
    ap.add_argument("--crf", default="20")
    a = ap.parse_args()

    cortes = lista(a.cortes) or detectar_cortes(a.entrada)
    precos = lista(a.precos) or [c + 0.4 for c in cortes]
    shakes = lista(a.shake) or []
    spins = lista(a.spin) or []
    glitches = lista(a.glitch) or []
    print("cortes:", cortes, "| zoom punch:", precos, "| shake:", shakes, "| spin:", spins, "| glitch:", glitches)

    # zoom punch: fator 1 + 0.08*sen(pi*x) durante 0,25 s
    bump = "+".join(f"if(between(t,{p:.3f},{p+0.25:.3f}),sin(PI*(t-{p:.3f})/0.25),0)" for p in precos) or "0"
    z = f"(1+0.08*({bump}))"
    # camera shake: deslocamento senoidal de 5 quadros
    sh = "+".join(f"between(t,{s:.3f},{s+0.17:.3f})" for s in shakes) or "0"
    cx = f"(iw-1080)/2+if({sh},14*sin(2*PI*30*t),0)"
    cy = f"(ih-1920)/2+if({sh},10*cos(2*PI*25*t),0)"

    f = [f"[0:v]fps=30,scale=w='ceil(1112*{z}/2)*2':h='ceil(1978*{z}/2)*2':eval=frame:flags=bicubic,"
         f"crop=1080:1920:x='{cx}':y='{cy}'"]
    if spins:
        # Spin transition: ângulo sobe até 0,24 rad no corte e volta (sinal alterna entre cortes), 2 quadros
        # antes e 2 depois; o motion blur (tmix) só nesse trecho. Cantos em violeta escuro da paleta.
        jan = "+".join(f"between(t,{s - 0.07:.3f},{s + 0.07:.3f})" for s in spins)
        ang = "+".join(f"if(between(t,{s - 0.07:.3f},{s + 0.07:.3f}),{(-1) ** i}*0.24*cos(PI*(t-{s:.3f})/0.14),0)"
                       for i, s in enumerate(spins))
        f.append(f"rotate=a='{ang}':fillcolor=0x1A0B5C:enable='{jan}'")
        f.append(f"tmix=frames=3:weights='1 2 1':enable='{jan}'")
    if glitches:
        # Glitch na paleta: fecha a cadeia, sobrepõe 2 fantasmas tingidos (limão à direita, violeta à esquerda)
        # e 2 faixas deslizadas, só na janela de 5 quadros de cada corte; depois a cadeia continua.
        jg = "+".join(f"between(t,{g - 0.07:.3f},{g + 0.07:.3f})" for g in glitches)
        f[-1] += "[g0]"
        g = (f";[g0]split=4[gb][gl][gv][gf];"
             "[gl]hue=s=0,format=rgb24,lutrgb=r='val*198/255':g='val*244/255':b='val*50/255',"
             "format=rgba,colorchannelmixer=aa=0.42[glt];"
             "[gv]hue=s=0,format=rgb24,lutrgb=r='val*91/255':g='val*46/255':b='val',"
             "format=rgba,colorchannelmixer=aa=0.42[gvt];"
             "[gf]split[gf1][gf2];[gf1]crop=1080:150:0:760[fx1];[gf2]crop=1080:90:0:1190[fx2];"
             f"[gb][glt]overlay=x=22:y=0:enable='{jg}'[g1];"
             f"[g1][gvt]overlay=x=-22:y=0:enable='{jg}'[g2];"
             f"[g2][fx1]overlay=x='40*sin(2*PI*45*t)':y=760:enable='{jg}'[g3];"
             f"[g3][fx2]overlay=x='-56*cos(2*PI*40*t)':y=1190:enable='{jg}',format=yuv420p")
        f[-1] += g
    # flash lilás: 3 quadros com opacidade 0.85 / 0.5 / 0.2
    for c in cortes:
        q = 1 / 30
        for i, al in enumerate((0.85, 0.5, 0.2)):
            ini = c + i * q
            f.append(f"drawbox=x=0:y=0:w=iw:h=ih:color={LILAS}@{al}:t=fill:"
                     f"enable='between(t,{ini:.4f},{ini + q - 0.001:.4f})'")
    f.append("noise=alls=5:allf=t")
    base = ",".join(f) + "[vb]"
    # blur reveal na abertura: o 1º quadro já mostra o gancho, só que desfocado, e fica nítido em --blur s
    br = float(a.blur)
    if br > 0:
        base += (f";[vb]split[n][d];[d]gblur=sigma=22[dd];"
                 f"[dd][n]blend=all_expr='if(lt(T,{br}),A*(1-T/{br})+B*(T/{br}),B)'[v0]")
    else:
        base += ";[vb]null[v0]"
    leak = (f"color=c={LILAS}:s=1080x1920:r=30:d=0.9,format=rgba,"
            "geq=r=244:g=241:b=255:a='110*exp(-((X-880)*(X-880)+(Y-260)*(Y-260))/180000)*(1-T/0.9)'[lk]")
    graf = f"{base};{leak};[v0][lk]overlay=0:0:eof_action=pass,setsar=1,format=yuv420p[v]"

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", a.entrada,
           "-filter_complex", graf, "-map", "[v]", "-map", "0:a?",
           "-c:v", "libx264", "-profile:v", "high", "-crf", a.crf, "-preset", "medium", "-r", "30",
           "-c:a", "copy", "-movflags", "+faststart", a.saida]
    r = subprocess.run(cmd)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
