"""Trava de formato dos vídeos do Papai Achou (Reels, Stories e TikTok).

Padrão obrigatório de todo vídeo que vai para Instagram ou TikTok:
  - 1080 x 1920 px, proporção 9:16, pixel quadrado (SAR 1:1)
  - H.264 (perfil high), yuv420p em faixa de TV (nada de yuvj420p), 30 fps
  - áudio AAC 44,1 kHz
  - duração: Story de 3 a 60 s; Reels/TikTok de 5 a 90 s
  - arquivo até 100 MB

Uso:
  python estudio/validar_video.py arquivo.mp4 [mais.mp4 ...]
  (sai com código 1 se algum vídeo estiver fora do padrão)

No estúdio, gerar.py chama validar() depois de cada render: vídeo reprovado
sai com "ok": false no resultado.json e NÃO pode ser programado.
"""
import json
import os
import subprocess
import sys

PADRAO = {"largura": 1080, "altura": 1920, "fps": 30, "codec": "h264", "pix_fmt": "yuv420p"}


def info(arq):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", arq],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return None
    return json.loads(r.stdout)


def validar(arq, story=None):
    """Devolve (ok, lista_de_problemas)."""
    if not os.path.exists(arq):
        return False, ["arquivo não existe"]
    if story is None:
        story = "story" in os.path.basename(arq).lower()
    d = info(arq)
    if not d:
        return False, ["ffprobe não conseguiu ler o arquivo"]
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    p = []
    if not v:
        return False, ["sem trilha de vídeo"]
    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        rot = int(sd.get("rotation", 0) or 0) or rot
    rot = rot or int((v.get("tags") or {}).get("rotate", 0) or 0)
    if rot % 180:
        w, h = h, w
        p.append(f"vídeo com rotação de {rot}° nos metadados (exporte sem rotação)")
    if (w, h) != (PADRAO["largura"], PADRAO["altura"]):
        p.append(f"tamanho {w}x{h} (precisa ser 1080x1920, 9:16)")
    sar = v.get("sample_aspect_ratio", "1:1")
    if sar not in ("1:1", "0:1", "N/A", None):
        p.append(f"pixel não quadrado (SAR {sar})")
    if v.get("codec_name") != PADRAO["codec"]:
        p.append(f"codec {v.get('codec_name')} (precisa ser H.264)")
    if v.get("pix_fmt") != PADRAO["pix_fmt"]:
        p.append(f"cor {v.get('pix_fmt')} (precisa ser yuv420p)")
    try:
        n, dd = v.get("avg_frame_rate", "0/1").split("/")
        fps = float(n) / float(dd) if float(dd) else 0
    except ValueError:
        fps = 0
    if abs(fps - PADRAO["fps"]) > 0.5:
        p.append(f"{fps:.2f} fps (precisa ser 30)")
    if not a:
        p.append("sem áudio")
    elif a.get("codec_name") != "aac":
        p.append(f"áudio {a.get('codec_name')} (precisa ser AAC)")
    dur = float(d["format"].get("duration", 0) or 0)
    lo, hi = (3, 60) if story else (5, 90)
    if not lo <= dur <= hi:
        p.append(f"duração {dur:.1f} s (permitido {lo} a {hi} s)")
    tam = int(d["format"].get("size", 0) or 0)
    if tam > 100 * 1024 * 1024:
        p.append(f"arquivo com {tam / 1048576:.0f} MB (máximo 100 MB)")
    return (not p), p


if __name__ == "__main__":
    ruim = 0
    for arq in sys.argv[1:]:
        ok, prob = validar(arq)
        print(("OK   " if ok else "ERRO ") + arq + ("" if ok else "  -> " + "; ".join(prob)))
        ruim += not ok
    sys.exit(1 if ruim else 0)
