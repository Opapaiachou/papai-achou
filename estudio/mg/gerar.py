"""Gerador de vídeos por pedido (motion graphics, sem créditos do Flow).

Como usar (agentes): crie estudio/pedidos/<AAAA-MM-DD>.json e faça commit. O workflow do estúdio roda,
e cada vídeo do pedido sai em midia/videos/<nome>.mp4 (URL pública: raw.githubusercontent.com/...),
com o resultado (preços usados, produtos que saíram do site) em midia/posts/post_pedido-<arquivo>/resultado.json.

Formato do pedido:
{
 "videos": [
  {"nome": "04-12_parece_caro", "estilo": "moderno",          # moderno | A | B | C | story | site (tour do site, ver tour_site.py)
   "papai": ["presentes_segurando_presentes_513da984", 2],    # cena de midia/cenas e segundo (abertura)
   "papai_fecho": ["presentes_entregando_caixa_fa818719", 2], # (moderno) foto do fecho
   "gancho": {"linha": "presentes que parecem", "destaque": "caros", "sub": "(mas custam <b><u>bem menos</u></b>)"},
   "fecho": {"linha": "ninguém precisa saber", "destaque": "quanto custou"},
   "fala_gancho": "Presentes que parecem caros, mas custam bem menos. O Papai achou!",
   "fala_fecho": "Ninguém precisa saber quanto custou. Link na bio!",
   "itens": [
     {"chave": "magalu-magalu-kd84e0kd11", "nome_tela": "relógio Champion dourado", "nome_fala": "relógio Champion dourado",
      "prefixo": "pra ela, parece de", "palavra": "joalheria", "fonte": "serif", "rotulo": "PRA ELA"}
   ]}
 ]
}
- O preço e o desconto vêm SEMPRE do docs/ofertas.json na hora de renderizar (a fala do preço é gerada sozinha).
- Produto fora do site: o vídeo não é gerado e o motivo vai no resultado.json.
- Estilo A/B/C: use "gancho" {"palavras": [["PRESENTE",0],["ÚTIL",1],...]} (A) ou {"linhas": ["PRO GAMER","DA CASA"]} (B/C).
- (C) "sub": linha em limão embaixo do gancho (ex.: "até R$ 70").
- Story: 1 item, sem gancho/fecho (fala só do produto).
- (moderno) "marcas": [["Nike","adidas"],["LEGO","KaBuM"]] = linhas de marcas na abertura; cada marca acende
  (pop + brilho limão + sublinhado) na hora em que a "fala_gancho" a cita. A narração não muda: as marcas precisam
  estar escritas na fala_gancho; "marcas_fala": {"C&A": "C e A"} diz como a marca aparece na fala.
- VOZ (Bruno, 23/12): SÓ o Finn (Google AI Studio). A voz antiga foi desligada em 30/12. Cada vídeo diz de onde vem a voz:
    "narracao": "31-12_nome"  -> usa midia/voz/31-12_nome/0.wav, 1.wav... (uma por frase, na ordem) e falas.json
                                 (lista com o texto exato de cada frase). Se um preço mudou, o texto não bate e o vídeo não sai.
    "sem_voz": true           -> só trilha e texto na tela, sem narração.
  Sem nenhum dos dois, o vídeo não é gerado e o resultado.json traz em "falas" o texto exato para gravar com o Finn.
- FORMATO (trava desde 06/12, ver estudio/FORMATO_VIDEO.md): todo vídeo sai em 1080x1920 (9:16), H.264, yuv420p,
  30 fps; depois do render o validar_video.py confere e, se reprovar, o vídeo não é publicado ("ok": false).
"""
import asyncio, base64, glob, io, json, os, re, shutil, subprocess, sys, urllib.request
import numpy as np, soundfile as sf

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
SAIDA_V = os.path.join(AQUI, "..", "saida3")
SAIDA_R = os.path.join(AQUI, "..", "saida")
SR, BPM = 44100, 120
BEAT = 60 / BPM
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
VOZ = os.path.join(AQUI, "..", "voz")
sys.path.insert(0, AQUI)
from pronuncia import falar  # marcas na pronúncia brasileira ("Nike" -> "Náiqui")

# ---------- números por extenso ----------
_U = "zero um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze quinze dezesseis dezessete dezoito dezenove".split()
_D = "_ _ vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split()
_C = "_ cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos oitocentos novecentos".split()


def extenso(n):
    n = int(n)
    if n < 20: return _U[n]
    if n < 100: return _D[n // 10] + ("" if n % 10 == 0 else " e " + _U[n % 10])
    if n == 100: return "cem"
    if n < 1000: return _C[n // 100] + ("" if n % 100 == 0 else " e " + extenso(n % 100))
    mil = "mil" if n // 1000 == 1 else extenso(n // 1000) + " mil"
    r = n % 1000
    return mil if not r else mil + (" e " if r < 100 or r % 100 == 0 else " ") + extenso(r)


def reais(v):
    """Preço falado igual ao da tela: 49,99 -> "quarenta e nove e noventa e nove"; 119,00 -> "cento e dezenove reais"."""
    r, c = int(v), int(round((v - int(v)) * 100))
    if c == 100: r, c = r + 1, 0
    if c == 0: return extenso(r) + (" real" if r == 1 else " reais")
    if c < 10:  # 106,02 -> "cento e seis reais e dois centavos"
        return extenso(r) + (" real" if r == 1 else " reais") + " e " + extenso(c) + (" centavo" if c == 1 else " centavos")
    return extenso(r) + " e " + extenso(c)


# ---------- recursos ----------
def preparar_fontes():
    pasta = os.path.join(AQUI, "fontes")
    if os.path.exists(os.path.join(pasta, "instrument-serif-latin-400-italic.woff2")):
        return
    os.makedirs(pasta, exist_ok=True)
    tmp = os.path.join(AQUI, "_npm")
    os.makedirs(tmp, exist_ok=True)
    subprocess.run(["npm", "pack", "@fontsource/instrument-serif", "@fontsource/playfair-display", "@fontsource/inter-tight"], cwd=tmp, check=True,
                   stdout=subprocess.DEVNULL)
    for tgz in glob.glob(os.path.join(tmp, "*.tgz")):
        subprocess.run(["tar", "xzf", tgz, "-C", tmp], check=True)
        for f in glob.glob(os.path.join(tmp, "package", "files", "*latin-*.woff2")):
            if "-ext-" not in f:
                shutil.copy(f, pasta)
        shutil.rmtree(os.path.join(tmp, "package"))


def quadro(cena, seg, destino):
    arq = os.path.join(RAIZ, "midia", "cenas", cena + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(seg), "-i", arq, "-frames:v", "1",
                    "-vf", "crop=540:960:90:162,scale=720:1280", destino], check=True)


def foto(url, destino, chave=None):
    from PIL import Image
    if chave:  # reaproveita foto já baixada pelo estúdio
        for f in glob.glob(os.path.join(RAIZ, "midia", "posts", "post_fotos-*", chave + ".jpg")):
            shutil.copy(f, destino); return True
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                im = Image.open(io.BytesIO(r.read())).convert("RGB")
            im.thumbnail((1000, 1000))
            im.save(destino, quality=90)
            return True
        except Exception as e:
            print("foto falhou", url[:60], e)
    return False


# ---------- áudio: narração do Finn (arquivos prontos) ou só trilha + trilha 120 BPM ----------
def voz(frase, arq):
    raise RuntimeError("a voz antiga foi desligada (Bruno, 23/12): use a narração do Finn")


def ler_finn(pasta_voz, i, arq):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(pasta_voz, f"{i}.wav"), "-af",
                    f"aresample={SR},highpass=f=70,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ac", "1", arq], check=True)
    return sf.read(arq)[0]


def conferir_narracao(v, falas):
    """None se está tudo certo; senão, o motivo para não gerar."""
    if v.get("sem_voz"):
        return None
    if not v.get("narracao"):
        return "falta a narração do Finn (ou use \"sem_voz\": true)"
    p = os.path.join(RAIZ, "midia", "voz", v["narracao"])
    if not os.path.exists(os.path.join(p, "falas.json")):
        return f"não achei midia/voz/{v['narracao']}/falas.json"
    if json.load(open(os.path.join(p, "falas.json"), encoding="utf-8")) != falas:
        return "a narração gravada não bate com o texto ou o preço de agora: grave de novo"
    faltam = [i for i in range(len(falas)) if not os.path.exists(os.path.join(p, f"{i}.wav"))]
    return f"faltam áudios do Finn: {faltam}" if faltam else None


def trilha(dur):
    n = int(dur * SR); out = np.zeros(n); rng = np.random.default_rng(1)
    acordes = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]
    for b in range(int(dur / BEAT) + 1):
        s = int(b * BEAT * SR); m = int(0.25 * SR); tt = np.arange(m) / SR
        kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9)
        e = min(n, s + m); out[s:e] += 0.55 * kick[:e - s]
        s2 = int((b + 0.5) * BEAT * SR); m2 = int(0.06 * SR)
        hat = np.diff(rng.standard_normal(m2) * np.exp(-np.arange(m2) / SR * 60), prepend=0)
        if s2 < n: e2 = min(n, s2 + m2); out[s2:e2] += 0.10 * hat[:e2 - s2]
        if b % 2 == 1:
            m3 = int(0.12 * SR); cl = rng.standard_normal(m3) * np.exp(-np.arange(m3) / SR * 25)
            e3 = min(n, s + m3); out[s:e3] += 0.16 * cl[:e3 - s]
    for c in range(int(dur / (4 * BEAT)) + 1):
        s = int(c * 4 * BEAT * SR); e = min(n, s + int(4 * BEAT * SR))
        if s >= n: break
        tt = np.arange(e - s) / SR; ac = acordes[c % 4]
        env = np.minimum(1, tt / 0.05) * np.exp(-tt * 0.5)
        pad = sum(np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) for f in ac) / 3
        out[s:e] += (0.12 * pad + 0.10 * np.sign(np.sin(2 * np.pi * ac[0] / 2 * tt)) * 0.25) * env
        mb = int(0.5 * SR); tb = np.arange(mb) / SR
        sino = sum(np.sin(2 * np.pi * f * tb) for f in (ac[2] * 4, ac[2] * 6)) * np.exp(-tb * 7) * 0.05
        eb = min(n, s + mb); out[s:eb] += sino[:eb - s]
    return out / (np.abs(out).max() + 1e-9)


def _fonemas(texto):
    """Tamanho aproximado da fala: letras e números, sem pontuação nem espaços."""
    return len(re.sub(r"[\W_]", "", falar(texto)))


def tempos_marcas(fala, marcas, a):
    """Em que segundo da narração (já gravada, `a`) cada marca começa.
    1) acha a pausa entre a frase de abertura e a lista (a mais perto do ponto esperado pelos fonemas);
    2) divide o trecho da lista entre as marcas pela quantidade de fonemas. A narração não muda."""
    posicoes, pos = [], 0
    for m in marcas:
        i = fala.find(m, pos)
        posicoes.append(i if i >= 0 else None)
        pos = i + len(m) if i >= 0 else pos
    validas = [p for p in posicoes if p is not None]
    if not validas:
        return [None] * len(marcas)
    win = int(0.01 * SR)
    env = np.array([np.sqrt(np.mean(a[k * win:(k + 1) * win] ** 2)) for k in range(len(a) // win)])
    falando = np.where(env >= 0.04 * env.max())[0]
    ini_fala, fim_fala = falando[0] / 100, (falando[-1] + 1) / 100
    lista_txt = fala[validas[0]:]
    f_intro, f_lista = _fonemas(fala[:validas[0]]), _fonemas(lista_txt)
    previsto = ini_fala + (fim_fala - ini_fala) * f_intro / max(1, f_intro + f_lista)
    pausas, k = [], 0
    quieto = env < 0.04 * env.max()
    while k < len(env):
        if quieto[k]:
            j = k
            while j < len(env) and quieto[j]:
                j += 1
            if j - k >= 4 and ini_fala < k / 100 and j / 100 < fim_fala:
                pausas.append(j / 100)
            k = j
        else:
            k += 1
    ini_lista = min(pausas, key=lambda x: abs(x - previsto)) if pausas else previsto
    if abs(ini_lista - previsto) > 0.6:
        ini_lista = previsto
    tempos = []
    for p in posicoes:
        if p is None:
            tempos.append(None); continue
        frac = _fonemas(fala[validas[0]:p]) / max(1, f_lista)
        tempos.append(round(ini_lista + (fim_fala - ini_lista) * frac, 3))
    return tempos


def audio(falas, pasta, minimo=2.0, marcas=None, narracao=None):
    if narracao:
        partes = [ler_finn(os.path.join(RAIZ, "midia", "voz", narracao), i, os.path.join(pasta, f"v{i}.wav")) for i in range(len(falas))]
    else:  # sem voz: o tempo de cada cartão é o de leitura do texto
        partes = [np.zeros(int(SR * max(1.4, 0.3 * len(f.split())))) for f in falas]
    marcas_t = tempos_marcas(falas[0], marcas, partes[0]) if marcas and narracao else None
    cenas, t = [], 0.5
    for a in partes:
        d = len(a) / SR
        dur = max(minimo, np.ceil((d + 0.35) / (2 * BEAT)) * 2 * BEAT)
        cenas.append({"ini": round(t, 3), "fim": round(t + dur, 3), "fala": round(d, 3)})
        t += dur
    total = t + 1.0
    mix = 0.13 * trilha(total)
    for c, a in zip(cenas, partes):
        s = int((c["ini"] + 0.05) * SR); mix[s:s + len(a)] += 0.9 * a / (np.abs(a).max() + 1e-9)
    for i, f in enumerate(falas):
        if " por " in f:
            cenas[i]["preco"] = round(cenas[i]["ini"] + 0.05 + cenas[i]["fala"] * f.rindex(" por ") / len(f) + 0.12, 3)
    sf.write(os.path.join(pasta, "audio.wav"), mix / (np.abs(mix).max() + 1e-9) * 0.95, SR)
    linha = {"bpm": BPM, "total": round(total, 3), "cenas": cenas}
    if marcas_t is not None:
        linha["marcas_t"] = [round(cenas[0]["ini"] + 0.05 + x, 3) if x is not None else None for x in marcas_t]
    json.dump(linha, open(os.path.join(pasta, "linha.json"), "w"))
    return total


# ---------- render (Playwright + Chrome) ----------
def garantir_playwright():
    try:
        import playwright  # noqa
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "playwright"], check=True)


def chrome():
    for c in ("/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium"):
        if os.path.exists(c): return c
    return None


async def gravar(html, d, saida, w, h, fps=30):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        exe = chrome()
        b = await p.chromium.launch(executable_path=exe, args=["--allow-file-access-from-files"]) if exe else await p.chromium.launch(args=["--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": w, "height": h})
        await pg.goto(f"file://{AQUI}/{html}?d={d}")
        total = await pg.evaluate("window.ready")
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-",
                               "-i", os.path.join(AQUI, d, "audio.wav"),
                               # PADRÃO FIXO Reels/Stories/TikTok: 1080x1920 (9:16), pixel quadrado, yuv420p faixa TV, 30 fps
                               "-vf", "scale=1080:1920:flags=lanczos:in_range=auto:out_range=tv,setsar=1,format=yuv420p",
                               "-r", str(fps), "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-preset", "veryfast",
                               "-b:v", "6M", "-maxrate", "8M", "-bufsize", "12M", "-pix_fmt", "yuv420p", "-color_range", "tv",
                               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                               "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2", "-shortest", "-movflags", "+faststart", saida], stdin=subprocess.PIPE)
        canvas = html == "motor.html"
        for i in range(int(total * fps)):
            if canvas:
                dd = await pg.evaluate(f"(draw({i / fps}), document.getElementById('c').toDataURL('image/jpeg', .92))")
                ff.stdin.write(base64.b64decode(dd.split(",", 1)[1]))
            else:
                await pg.evaluate(f"draw({i / fps})")
                ff.stdin.write(await pg.screenshot(type="jpeg", quality=88))
        ff.stdin.close(); ff.wait(); await b.close()


# ---------- pedido ----------
def gerar_video(v, ofertas, data):
    nome = v["nome"]; estilo = v.get("estilo", "moderno")
    if estilo == "site":  # Papai apresentando o site (tour gravado no site de verdade) — ver tour_site.py
        sys.path.insert(0, AQUI)
        import tour_site as tour
        saida, dur = tour.gerar_video_site(v, voz, trilha, SAIDA_V)
        sys.path.insert(0, os.path.join(AQUI, ".."))
        from validar_video import validar
        ok_fmt, problemas = validar(saida)
        if not ok_fmt:
            os.remove(saida)
            return {"nome": nome, "ok": False, "motivo": "fora do padrão 1080x1920: " + "; ".join(problemas)}
        return {"nome": nome, "ok": True, "formato": "1080x1920 9:16 H.264 30fps", "duracao": dur, "arquivo": f"midia/videos/{nome}.mp4",
                "url": f"https://raw.githubusercontent.com/Opapaiachou/papai-achou/main/midia/videos/{nome}.mp4"}
    d = os.path.join("work", nome); pasta = os.path.join(AQUI, d); os.makedirs(pasta, exist_ok=True)
    itens = []
    for i, it in enumerate(v["itens"]):
        o = ofertas.get(it["chave"])
        if not o or not o.get("preco") or not o.get("preco_antigo"):
            return {"nome": nome, "ok": False, "motivo": f"produto fora do site: {it['chave']}"}
        if not foto(o.get("foto_post") or o["foto"], os.path.join(pasta, f"p{i}.jpg"), it["chave"]):
            return {"nome": nome, "ok": False, "motivo": f"foto não baixou: {it['chave']}"}
        itens.append(dict(it, preco=o["preco"], preco_antigo=o["preco_antigo"], desconto=o.get("desconto") or 0,
                          plataforma=o["plataforma"], nome_tela=it.get("nome_tela") or o["nome"][:40], curto=o.get("curto")))
    falas_itens = []
    for it in itens:
        pre = it.get("prefixo_fala") or (f"{it['prefixo']} {it['palavra']}:" if estilo == "moderno" else "")
        fala = (pre + " " if pre else "") + f"{it.get('nome_fala') or it['nome_tela']}, por {reais(it['preco'])}."  # o "de" fica só na tela (pequeno e riscado): cartão mais curto
        falas_itens.append(fala[0].upper() + fala[1:])
    if estilo == "story":
        falas = [falas_itens[0].rstrip(".") + "!"]
    else:
        falas = [v["fala_gancho"]] + falas_itens + [v["fala_fecho"]]
    motivo = conferir_narracao(v, falas)
    if motivo:
        return {"nome": nome, "ok": False, "motivo": motivo, "falas": falas}
    if v.get("papai"):
        quadro(v["papai"][0], v["papai"][1], os.path.join(pasta, "papai.jpg"))
    n_quadros = 0
    if v.get("papai") and estilo in ("A", "B", "C"):  # Papai EM MOVIMENTO no gancho: 3 s da cena a 30 fps
        os.makedirs(os.path.join(pasta, "pp"), exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(v["papai"][1]), "-i", os.path.join(RAIZ, "midia", "cenas", v["papai"][0] + ".mp4"),
                        "-t", "3.2", "-vf", "crop=540:960:90:162,scale=720:1280,fps=30", "-q:v", "3",
                        os.path.join(pasta, "pp", "%03d.jpg")], check=False)
        n_quadros = len(glob.glob(os.path.join(pasta, "pp", "*.jpg")))
    if v.get("papai_fecho"):
        quadro(v["papai_fecho"][0], v["papai_fecho"][1], os.path.join(pasta, "papai2.jpg"))
    elif v.get("papai"):
        shutil.copy(os.path.join(pasta, "papai.jpg"), os.path.join(pasta, "papai2.jpg"))
    marcas_faladas = None
    if v.get("marcas") and estilo != "story":
        fala_m = v.get("marcas_fala", {})
        marcas_faladas = [fala_m.get(m, m) for linha in v["marcas"] for m in linha]
    audio(falas, pasta, minimo=7.5 if estilo == "story" else 2.0, marcas=marcas_faladas,
          narracao=None if v.get("sem_voz") else v["narracao"])
    cfg = {"estilo": {"A": "A", "B": "B", "C": "C", "story": "S"}.get(estilo, "M"), "base": "../../docs/img",
           "sub": v.get("sub"), "papai": bool(v.get("papai")), "itens": itens, "gancho": v.get("gancho", {}), "fecho": v.get("fecho", {}), "data": data,
           "marcas": v.get("marcas") or [], "papai_frames": n_quadros}
    if estilo in ("A",):
        cfg["gancho"] = [[p, d_] for p, d_ in v["gancho"]["palavras"]]
    if estilo in ("B", "C"):
        cfg["gancho2"] = v["gancho"]["linhas"]
    json.dump(cfg, open(os.path.join(pasta, "cfg.json"), "w"), ensure_ascii=False)
    os.makedirs(SAIDA_V, exist_ok=True)
    saida = os.path.join(SAIDA_V, nome + ".mp4")
    asyncio.run(gravar("moderno.html" if estilo == "moderno" else "motor.html", d, saida, 1080, 1920))
    # trava de formato: fora do padrão das plataformas = não sai do estúdio
    sys.path.insert(0, os.path.join(AQUI, ".."))
    from validar_video import validar
    ok_fmt, problemas = validar(saida, story=(estilo == "story"))
    if not ok_fmt:
        os.remove(saida)
        return {"nome": nome, "ok": False, "motivo": "fora do padrão 1080x1920: " + "; ".join(problemas)}
    return {"nome": nome, "ok": True, "formato": "1080x1920 9:16 H.264 30fps", "arquivo": f"midia/videos/{nome}.mp4",
            "url": f"https://raw.githubusercontent.com/Opapaiachou/papai-achou/main/midia/videos/{nome}.mp4",
            "produtos": [{"chave": i["chave"], "nome": i["nome_tela"], "preco": i["preco"], "preco_antigo": i["preco_antigo"],
                          "loja": i["plataforma"], "curto": i["curto"]} for i in itens]}


def gerar():
    pedidos = sorted(glob.glob(os.path.join(AQUI, "..", "pedidos", "*.json")))
    if not pedidos:
        return
    ofertas = {o["chave"]: o for o in json.load(open(os.path.join(RAIZ, "docs", "ofertas.json"), encoding="utf-8"))}
    preparar_fontes(); garantir_playwright()
    for arq in pedidos:
        ped = json.load(open(arq, encoding="utf-8"))
        base = os.path.splitext(os.path.basename(arq))[0]
        data = "/".join(reversed(base.split("-")[1:3])) if re.match(r"\d{4}-\d\d-\d\d", base) else ""
        res = []
        for v in ped.get("videos", []):
            if os.path.exists(os.path.join(RAIZ, "midia", "videos", v["nome"] + ".mp4")) and not v.get("refazer"):
                continue  # já renderizado
            try:
                r = gerar_video(v, ofertas, data)
            except Exception as e:
                r = {"nome": v.get("nome"), "ok": False, "motivo": repr(e)[:300]}
            print(r); res.append(r)
        if res:
            pasta = os.path.join(SAIDA_R, f"post_pedido-{base}")
            os.makedirs(pasta, exist_ok=True)
            json.dump(res, open(os.path.join(pasta, "resultado.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    gerar()
