"""Estilo "site" (tour_site.py): vídeo do Papai apresentando o site (tour gravado no site de verdade).

Pedido (estudio/pedidos/<data>.json):
{"nome": "08-12_tour_site", "estilo": "site", "url": "https://opapaiachou.com.br/",
 "cenas": [
   {"tipo": "papai", "cena": "gamer_videogame_0265d135", "ini": 1.8,
    "linha": "o site do Papai", "destaque": "CRESCEU", "sub": "mais de 50 mil produtos de marca",
    "fala": "O site do Papai cresceu! ..."},
   {"tipo": "site", "roteiro": "marcas", "linha": "...", "destaque": "...", "fala": "...",
    "novas": ["Calzedonia", "Legale Lover"]},          # roteiros: marcas | escolher | filtros | comprar
   {"tipo": "papai", "cena": "esporte_basquete_767ef85b", "ini": 5.4, "fecho": true, "fala": "Link na bio e entra no grupo do Papai!"}
 ]}
Cada cena dura a fala + 0,55 s. O site é filmado no celular (360 px, tela 2x) dentro da moldura da marca.
Fotos que não carregam (ex.: Magalu bloqueia o GitHub) somem da grade antes de filmar.
Saída no padrão travado: 1080x1920, H.264 high, yuv420p TV, 30 fps, AAC 44,1 kHz.
"""
import asyncio, glob, json, math, os, subprocess, sys
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
W, H, FPS, SR = 1080, 1920, 30, 44100
VIOLETA, ESCURO, LIMAO, LILAS, BRANCO = (91, 46, 255), (26, 11, 92), (198, 244, 50), (244, 241, 255), (255, 255, 255)
# tela do celular dentro do quadro (fora da área do texto do topo e dos 250 px de baixo)
VW, VH, DPR = 370, 545, 2
SX, SY = (W - VW * DPR) // 2, 585
ENC = ["-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-preset", "veryfast", "-b:v", "6M", "-maxrate", "8M",
       "-bufsize", "12M", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709",
       "-color_trc", "bt709", "-r", str(FPS)]


# ---------- fontes (Outfit, convertida do pacote npm) ----------
def fontes():
    pasta = os.path.join(AQUI, "fontes")
    alvo = {"900": "Outfit-Black.ttf", "800": "Outfit-ExtraBold.ttf", "600": "Outfit-SemiBold.ttf"}
    if all(os.path.exists(os.path.join(pasta, f)) for f in alvo.values()):
        return pasta
    os.makedirs(pasta, exist_ok=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "fonttools", "brotli"], check=True)
    tmp = os.path.join(AQUI, "_npm_outfit"); os.makedirs(tmp, exist_ok=True)
    subprocess.run(["npm", "pack", "@fontsource/outfit"], cwd=tmp, check=True, stdout=subprocess.DEVNULL)
    subprocess.run("tar xzf *.tgz", shell=True, cwd=tmp, check=True)
    from fontTools.ttLib import TTFont
    for peso, nome in alvo.items():
        t = TTFont(os.path.join(tmp, "package", "files", f"outfit-latin-{peso}-normal.woff2")); t.flavor = None
        t.save(os.path.join(pasta, nome))
    return pasta


_F = {}


def fonte(tam, peso="900"):
    k = (tam, peso)
    if k not in _F:
        nome = {"900": "Outfit-Black.ttf", "800": "Outfit-ExtraBold.ttf", "600": "Outfit-SemiBold.ttf"}[peso]
        _F[k] = ImageFont.truetype(os.path.join(fontes(), nome), tam)
    return _F[k]


def texto_img(txt, tam, cor, peso="900", largura=W - 140, contorno=0):
    """Texto numa imagem RGBA (encolhe até caber na largura segura)."""
    while True:
        f = fonte(tam, peso)
        x0, y0, x1, y1 = f.getbbox(txt, stroke_width=contorno)
        if x1 - x0 <= largura or tam <= 30: break
        tam -= 4
    im = Image.new("RGBA", (x1 - x0 + 8, y1 - y0 + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - x0, 4 - y0), txt, font=f, fill=cor, stroke_width=contorno, stroke_fill=ESCURO)
    return im


def ease(x):
    x = min(1, max(0, x)); return 1 - (1 - x) ** 3


def pop(x):  # 0 -> 1.12 -> 1
    x = min(1, max(0, x)); return 1 + 0.12 * math.sin(math.pi * x) if x < 1 else 1


# ---------- legendas (gancho/explicação) ----------
class Legenda:
    def __init__(self, c, y, fecho=False):
        self.camadas = []  # (img, y, atraso, tipo)
        yy = y
        if fecho:
            for txt, tam, cor, tipo in [("Link na bio", 92, BRANCO, "slide"), ("opapaiachou.com.br", 76, LIMAO, "pop"),
                                        ("e entra no grupo do WhatsApp", 52, LILAS, "slide"), ("@opapaiachou", 48, BRANCO, "slide")]:
                im = texto_img(txt, tam, cor, contorno=3)
                self.camadas.append((im, yy, 0.12 * len(self.camadas), tipo)); yy += im.height + 26
            return
        if c.get("linha"):
            im = texto_img(c["linha"], c.get("tam_linha", 74), BRANCO, contorno=3)
            self.camadas.append((im, yy, 0.0, "slide")); yy += im.height + 14
        if c.get("destaque"):
            im = texto_img(c["destaque"], c.get("tam_destaque", 132), LIMAO, contorno=4)
            self.camadas.append((im, yy, 0.18, "pop")); yy += im.height + 18
        if c.get("sub"):
            im = texto_img(c["sub"], 50, LILAS, peso="800", contorno=2)
            self.camadas.append((im, yy, 0.35, "slide"))

    def desenhar(self, quadro, t):
        for im, y, atraso, tipo in self.camadas:
            x = t - atraso
            if x <= 0: continue
            a = ease(x / 0.3)
            if tipo == "pop":
                s = pop(x / 0.35) * (0.6 + 0.4 * a)
                im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
                px, py = (W - im2.width) // 2, y + (im.height - im2.height) // 2
            else:
                im2 = im; px, py = (W - im.width) // 2 + int(80 * (1 - a)), y
            if a < 1:
                im2 = im2.copy(); im2.putalpha(im2.getchannel("A").point(lambda v: int(v * a)))
            quadro.alpha_composite(im2, (px, py))


# ---------- fundo da marca com moldura do celular ----------
def fundo():
    g = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(VIOLETA) * (1 - g) + np.array(ESCURO) * g).repeat(W, axis=1)
    im = Image.fromarray(arr.astype("uint8"), "RGB").convert("RGBA")
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(7)
    for _ in range(90):  # pontinhos lilás (padrão das artes)
        x, y, r = rng.integers(0, W), rng.integers(0, H), rng.integers(2, 5)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(244, 241, 255, 70))
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle((SX - 18, SY - 8, SX + VW * DPR + 18, SY + VH * DPR + 40), 64, fill=(10, 4, 40, 170))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(28)))
    ImageDraw.Draw(im).rounded_rectangle((SX - 14, SY - 14, SX + VW * DPR + 14, SY + VH * DPR + 14), 58, fill=ESCURO,
                                         outline=LIMAO, width=4)
    return im


def mascara_tela():
    m = Image.new("L", (VW * DPR, VH * DPR), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, VW * DPR - 1, VH * DPR - 1), 44, fill=255)
    return m


def degrade_baixo():
    a = np.clip((np.linspace(0, 1, H) - 0.45) / 0.55, 0, 1) ** 1.3 * 225
    arr = np.zeros((H, W, 4), "uint8"); arr[..., :3] = ESCURO; arr[..., 3] = a[:, None].astype("uint8")
    return Image.fromarray(arr, "RGBA")


# ---------- efeitos dentro do site (toque, menu de opções, aviso) ----------
CSS = """
#__tap{position:fixed;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;background:rgba(198,244,50,.55);
 border:3px solid #1A0B5C;z-index:99999;pointer-events:none;display:none}
#__veu{position:fixed;inset:0;background:rgba(26,11,92,.45);z-index:99990;display:none}
#__sheet{position:fixed;left:0;right:0;bottom:0;background:#fff;border-radius:22px 22px 0 0;z-index:99995;padding:14px 0 10px;
 font-family:Inter,system-ui,sans-serif;display:none;max-height:86%;overflow:hidden;box-shadow:0 -8px 30px rgba(26,11,92,.35)}
#__sheet .t{font:800 15px Outfit,Inter,sans-serif;color:#1A0B5C;padding:4px 20px 10px;border-bottom:1px solid #eee}
#__sheet ul{list-style:none;margin:0;padding:0}
#__sheet li{display:flex;align-items:center;justify-content:space-between;padding:7px 20px;font-size:15px;color:#1A0B5C}
#__sheet li.hi{background:#5B2EFF;color:#fff;font-weight:700}
#__sheet li b{background:#C6F432;color:#1A0B5C;font:900 11px Outfit,Inter,sans-serif;padding:3px 7px;border-radius:7px;letter-spacing:.5px}
#__ok{position:fixed;left:16px;right:16px;bottom:24px;background:#5B2EFF;color:#fff;border-radius:20px;padding:16px 18px;z-index:99996;
 font:600 15px Inter,system-ui,sans-serif;display:none;box-shadow:0 10px 30px rgba(26,11,92,.45)}
#__ok div{margin:7px 0;display:flex;gap:10px;align-items:center}
#__ok i{font-style:normal;background:#C6F432;color:#1A0B5C;border-radius:50%;width:24px;height:24px;display:inline-flex;
 align-items:center;justify-content:center;font-weight:900;flex:none}
"""
JS = """
window.__fx = {
 ok0(){ if(document.getElementById('__fxw')) return true; if(!document.body) return false;
  const s=document.createElement('style'); s.textContent=%s; document.head.appendChild(s);
  const d=document.createElement('div'); d.id='__fxw';
  d.innerHTML='<div id="__veu"></div><div id="__sheet"><div class="t"></div><ul></ul></div><div id="__ok"></div><div id="__tap"></div>';
  document.body.appendChild(d); return true; },
 centro(sel,txt){ const e=txt?[...document.querySelectorAll(sel)].find(b=>b.textContent===txt):document.querySelector(sel); if(!e) return null; const r=e.getBoundingClientRect();
  return [r.left+r.width/2, r.top+r.height/2]; },
 tap(x,y,p){ this.ok0(); const t=document.getElementById('__tap');
  if(p<0||p>1||x==null){t.style.display='none';return;} t.style.display='block'; t.style.left=x+'px'; t.style.top=y+'px';
  const s=p<.35? .6+p/.35*.6 : 1.2-(p-.35)/.65*.2; t.style.transform='scale('+s+')'; t.style.opacity=p<.8?1:(1-p)/.2; },
 sheet(titulo, itens, novas, hi, abre, nb){ this.ok0(); const sh=document.getElementById('__sheet'), v=document.getElementById('__veu');
  if(abre<=0){sh.style.display='none';v.style.display='none';return;}
  sh.style.display='block'; v.style.display='block'; v.style.opacity=abre; sh.style.transform='translateY('+((1-abre)*100)+'%%)';
  sh.querySelector('.t').textContent=titulo;
  const ul=sh.querySelector('ul'); ul.innerHTML='';
  itens.forEach((n,i)=>{ const li=document.createElement('li'); li.textContent=n; if(n===hi) li.className='hi';
   const k=novas.indexOf(n); if(k>=0 && k<nb){ const b=document.createElement('b'); b.textContent='NOVA'; li.appendChild(b);} ul.appendChild(li);}); },
 aviso(html, p){ this.ok0(); const o=document.getElementById('__ok'); if(p<=0){o.style.display='none';return;}
  o.style.display='block'; o.innerHTML=html; o.style.opacity=Math.min(1,p*3); o.style.transform='translateY('+((1-Math.min(1,p*2.5))*120)+'px)'; },
 alvo(sel, folga){ const e=document.querySelector(sel); if(!e) return 0; const h=document.querySelector('header.topo');
  return Math.max(0, e.getBoundingClientRect().top + scrollY - (h?h.offsetHeight:0) - (folga||10)); },
 limpar(){ document.querySelectorAll('#grade > li').forEach(li=>{ const im=li.querySelector('img');
  if(im && im.complete && im.naturalWidth===0) li.remove(); }); }
};
""" % json.dumps(CSS)

MARCAS_NOVAS_PADRAO = ["Alianças Imperiais", "C&A", "Calzedonia", "Legale Lover"]


class Site:
    def __init__(self, pg, base):
        self.pg, self.base, self.url_atual = pg, base, None

    async def abrir(self, caminho, limpar=True):
        if self.url_atual == caminho: return
        await self.pg.goto(self.base + caminho, wait_until="domcontentloaded")
        try:
            await self.pg.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            pass
        await self.pg.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')")
        await self.pg.wait_for_timeout(2500)
        if limpar and os.environ.get("SITE_LOCAL") != "1":
            await self.pg.evaluate("__fx.limpar()")
        await self.pg.evaluate("__fx.ok0()")
        self.url_atual = caminho

    async def js(self, s, *a):
        if not a: return await self.pg.evaluate(s)
        return await self.pg.evaluate(s, a[0] if len(a) == 1 else list(a))

    async def rolar(self, y):
        await self.pg.evaluate(f"window.scrollTo(0,{int(y)})")

    async def tocar(self, sel, p, txt=None):
        c = await self.pg.evaluate("([s,x])=>__fx.centro(s,x)", [sel, txt]) if 0 <= p <= 1 else None
        await self.pg.evaluate("([x,y,p])=>__fx.tap(x,y,p)", [c[0] if c else None, c[1] if c else None, p if c else -1])


# Cada roteiro recebe (site, t, dur, cena, estado) e ajusta a página para o quadro do tempo t.
async def r_marcas(s, t, dur, c, e):
    await s.abrir("index.html")
    if "y" not in e:
        e["y"] = await s.js("__fx.alvo('.linha-ordem', 40)")
        e["marcas"] = await s.js("[...document.querySelectorAll('#menu-marca option')].map(o=>o.textContent).filter((x,i)=>i>0)")
    f = t / dur
    await s.rolar(e["y"] * ease(f / 0.22))
    await s.tocar("#menu-marca", (f - 0.24) / 0.12)
    novas = c.get("novas") or MARCAS_NOVAS_PADRAO
    nb = int(max(0, (f - 0.42) / 0.09)) + (1 if f > 0.42 else 0)
    await s.pg.evaluate("([a,b,c,d])=>__fx.sheet('Escolha a marca', a, b, '', c, d)",
                        [e["marcas"], novas, ease((f - 0.3) / 0.1), nb])


async def r_escolher(s, t, dur, c, e):
    f = t / dur
    marca = c.get("marca", "Calzedonia")
    if f < 0.28:
        await s.abrir("index.html")
        if "y" not in e:
            e["y"] = await s.js("__fx.alvo('.linha-ordem', 40)")
            e["marcas"] = await s.js("[...document.querySelectorAll('#menu-marca option')].map(o=>o.textContent).filter((x,i)=>i>0)")
        await s.rolar(e["y"])
        novas = c.get("novas") or MARCAS_NOVAS_PADRAO
        hi = marca if f > 0.08 else ""
        await s.pg.evaluate("([a,b,c,d])=>__fx.sheet('Escolha a marca', a, b, c, 1-Math.max(0,(%f-0.2)/0.08), 9)" % f,
                            [e["marcas"], novas, hi, 0])
        await s.tocar("#__sheet li.hi", (f - 0.08) / 0.14)
        return
    await s.abrir("marca.html?m=" + marca)
    if "y2" not in e:
        e["y2"] = await s.js("__fx.alvo('#grade', 16)")
        e["fim"] = e["y2"] + 1900
    g = (f - 0.28) / 0.72
    await s.rolar(e["y2"] * ease(g / 0.3) + (e["fim"] - e["y2"]) * max(0, g - 0.3) / 0.7)


async def r_filtros(s, t, dur, c, e):
    f = t / dur
    await s.abrir("index.html")
    if "y" not in e:
        e["y"] = await s.js("__fx.alvo('#busca', 24)")
        e["busca"] = ""; e["chip"] = None; e["ordem"] = False
    await s.rolar(e["y"])
    palavra = c.get("busca", "tênis")
    # 1) busca: digita a palavra
    n = 0 if f < 0.08 else min(len(palavra), int((f - 0.08) / 0.22 * len(palavra)) + 1)
    alvo = palavra[:n] if f < 0.42 else ""
    if alvo != e["busca"]:
        await s.pg.evaluate("v=>{const b=document.getElementById('busca'); b.value=v; b.dispatchEvent(new Event('input'))}", alvo)
        e["busca"] = alvo
    await s.tocar("#busca", (f - 0.02) / 0.1)
    # 2) categoria
    chip = c.get("categoria", "Crianças")
    if f >= 0.5 and e["chip"] != chip:
        await s.js("n=>{const b=[...document.querySelectorAll('#chips .chip')].find(b=>b.textContent===n); b.scrollIntoView({inline:'center',block:'nearest'}); b.click()}", chip)
        await s.rolar(e["y"]); e["chip"] = chip
    elif 0.42 <= f < 0.5:
        await s.js("n=>{const b=[...document.querySelectorAll('#chips .chip')].find(b=>b.textContent===n); b.scrollIntoView({inline:'center',block:'nearest'})}", chip)
        await s.rolar(e["y"])
    if 0.42 <= f < 0.62:
        await s.tocar("#chips .chip", (f - 0.44) / 0.14, chip)
    # 3) ordenar por maior desconto (menu de opções)
    ops = ["Melhores achados", "Maior desconto", "Menor preço", "Mais recentes"]
    abre = ease((f - 0.68) / 0.06) if f < 0.84 else 1 - ease((f - 0.84) / 0.05)
    hi = "Maior desconto" if f > 0.77 else "Melhores achados"
    await s.pg.evaluate("([a,h,p])=>__fx.sheet('Ordenar', a, [], h, p, 0)", [ops, hi, abre])
    if 0.62 <= f < 0.76:
        await s.tocar("#ordem", (f - 0.62) / 0.12)
    elif 0.77 <= f < 0.86:
        await s.tocar("#__sheet li.hi", (f - 0.77) / 0.09)
    elif f >= 0.86:
        await s.pg.evaluate("__fx.tap(0,0,-1)")
    if f >= 0.86 and not e["ordem"]:
        await s.js("()=>{const o=document.getElementById('ordem'); o.value='desconto'; o.dispatchEvent(new Event('change'))}")
        e["ordem"] = True
    if f >= 0.86:
        await s.rolar(e["y"] + 240 * ease((f - 0.86) / 0.14))


async def r_comprar(s, t, dur, c, e):
    f = t / dur
    marca = c.get("marca", "Nike")
    await s.abrir("marca.html?m=" + marca)
    if "y" not in e:
        e["y"] = await s.js("__fx.alvo('#grade', 12)")
    await s.rolar(e["y"] * ease(f / 0.18))
    if 0.2 <= f < 0.4:
        await s.tocar("#grade > li:first-child a.botao", (f - 0.2) / 0.18)
    else:
        await s.pg.evaluate("__fx.tap(0,0,-1)")
    loja = c.get("loja_fala", marca)
    html = ("<div><i>✓</i>Você vai pra loja oficial " + loja + "</div><div><i>✓</i>Paga e recebe direto da loja</div>"
            "<div><i>✓</i>Com o desconto que o Papai achou</div>")
    await s.pg.evaluate("([h,p])=>__fx.aviso(h,p)", [html, (f - 0.36) / 0.64 if f > 0.36 else 0])


ROTEIROS = {"marcas": r_marcas, "escolher": r_escolher, "filtros": r_filtros, "comprar": r_comprar}


# ---------- áudio ----------
def falas_audio(cenas, pasta, voz):
    partes = []
    for i, c in enumerate(cenas):
        arq = os.path.join(pasta, f"f{i}.wav")
        try:
            a = voz(c["fala"], arq)
        except Exception as ex:  # sem Kokoro (teste local): silêncio com a duração estimada
            print("voz indisponível:", repr(ex)[:120])
            a = np.zeros(int(SR * (0.6 + len(c["fala"]) / 15.5)))
        partes.append(np.asarray(a, dtype="float64").reshape(len(a), -1).mean(axis=1))
    return partes


def mixar(partes, duracoes, pasta, trilha):
    total = sum(duracoes)
    mix = 0.12 * trilha(total)
    mix = mix[: int(total * SR)] if len(mix) >= int(total * SR) else np.pad(mix, (0, int(total * SR) - len(mix)))
    t = 0
    for a, d in zip(partes, duracoes):
        s = int((t + 0.15) * SR); a = 0.9 * a / (np.abs(a).max() + 1e-9) if np.abs(a).max() > 0 else a
        mix[s:s + len(a)] += a[: max(0, len(mix) - s)]; t += d
    fade = int(0.6 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
    arq = os.path.join(pasta, "audio.wav")
    sf.write(arq, mix / (np.abs(mix).max() + 1e-9) * 0.95, SR)
    return arq


# ---------- render ----------
def codificador(saida):
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-vf", "setsar=1,format=yuv420p"] + ENC + [saida], stdin=subprocess.PIPE)


def flash(q, t):
    if t < 0.1:
        a = int(255 * (1 - t / 0.1) * 0.85)
        q.alpha_composite(Image.new("RGBA", (W, H), (244, 241, 255, a)))


def cena_papai(c, dur, saida, deg):
    arq = os.path.join(RAIZ, "midia", "cenas", c["cena"] + ".mp4")
    vel = c.get("vel", 1.0)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(c.get("ini", 0)), "-i", arq, "-vf",
                            f"setpts=PTS/{vel},crop=540:960:90:162,scale={W}:{H}:flags=lanczos,fps={FPS}",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    leg = Legenda(c, c.get("y_texto", 1150 if not c.get("fecho") else 1120), fecho=c.get("fecho"))
    enc = codificador(saida); ultimo = None
    for i in range(int(round(dur * FPS))):
        buf = dec.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: ultimo = buf
        q = Image.frombytes("RGB", (W, H), ultimo).convert("RGBA")
        t = i / FPS
        z = 1 + 0.06 * t / dur  # aproximação lenta
        if z > 1.001:
            q = q.resize((int(W * z), int(H * z)), Image.BILINEAR).crop(((int(W * z) - W) // 2, (int(H * z) - H) // 2,
                                                                         (int(W * z) - W) // 2 + W, (int(H * z) - H) // 2 + H))
        q.alpha_composite(deg)
        leg.desenhar(q, t - 0.15)
        if c.get("flash"): flash(q, t)
        enc.stdin.write(q.convert("RGB").tobytes())
    dec.kill(); enc.stdin.close(); enc.wait()
    return enc.returncode == 0


async def cenas_site(lista, base, pasta):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        exe = next((x for x in ("/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium") if os.path.exists(x)), None)
        b = await (p.chromium.launch(executable_path=exe) if exe else p.chromium.launch())
        ctx = await b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=DPR, is_mobile=True, has_touch=True,
                                  locale="pt-BR",
                                  user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Version/17.0 Mobile/15E148 Safari/604.1")
        # não suja as métricas do GA4 com a gravação
        await ctx.route("**/*", lambda r: r.abort() if any(h in r.request.url for h in ("googletagmanager", "google-analytics", "analytics.google")) else r.continue_())
        await ctx.add_init_script(JS)
        pg = await ctx.new_page()
        base_img, mask = fundo(), mascara_tela()
        for c, dur, saida in lista:
            s = Site(pg, base); estado = {}
            leg = Legenda(c, c.get("y_texto", 175))
            enc = codificador(saida)
            for i in range(int(round(dur * FPS))):
                t = i / FPS
                await ROTEIROS[c["roteiro"]](s, t, dur, c, estado)
                shot = Image.open(__import__("io").BytesIO(await pg.screenshot(type="jpeg", quality=92))).convert("RGBA")
                q = base_img.copy()
                ent = ease(t / 0.35) if c.get("entra") else 1
                q.paste(shot, (SX, SY + int(260 * (1 - ent))), mask)
                leg.desenhar(q, t - 0.1)
                flash(q, t)
                enc.stdin.write(q.convert("RGB").tobytes())
            enc.stdin.close(); enc.wait()
            if enc.returncode != 0: raise RuntimeError("ffmpeg falhou em " + saida)
        await b.close()


def gerar_video_site(v, voz, trilha, saida_dir):
    nome = v["nome"]
    pasta = os.path.join(AQUI, "work", nome); os.makedirs(pasta, exist_ok=True)
    base = os.environ.get("SITE_BASE") or v.get("url", "https://opapaiachou.com.br/")
    cenas = v["cenas"]
    partes = falas_audio(cenas, pasta, voz)
    duracoes = [round(max(c.get("min", 2.2), len(a) / SR + 0.55) * FPS) / FPS for c, a in zip(cenas, partes)]
    arqs = [os.path.join(pasta, f"c{i:02d}.mp4") for i in range(len(cenas))]
    deg = degrade_baixo()
    for c, d, a in zip(cenas, duracoes, arqs):
        if c["tipo"] == "papai":
            if not cena_papai(c, d, a + ".tmp.mp4", deg): raise RuntimeError("cena do Papai falhou")
            os.replace(a + ".tmp.mp4", a)
    lista = [(c, d, a + ".tmp.mp4") for c, d, a in zip(cenas, duracoes, arqs) if c["tipo"] == "site"]
    asyncio.run(cenas_site(lista, base, pasta))
    for _, _, tmp in lista: os.replace(tmp, tmp[:-8])
    audio = mixar(partes, duracoes, pasta, trilha)
    with open(os.path.join(pasta, "lista.txt"), "w") as f:
        f.writelines(f"file '{a}'\n" for a in arqs)
    os.makedirs(saida_dir, exist_ok=True)
    saida = os.path.join(saida_dir, nome + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(pasta, "lista.txt"), "-i", audio,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
                    "-shortest", "-movflags", "+faststart", saida + ".tmp.mp4"], check=True)
    os.replace(saida + ".tmp.mp4", saida)
    return saida, round(sum(duracoes), 2)
