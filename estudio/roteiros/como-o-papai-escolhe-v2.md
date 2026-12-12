# Roteiro – "Como o Papai escolhe um achado?" v2 (vídeo de CONFIANÇA para fixar no perfil)

Escrito pelo Diretor de imagens e edição em 12/12/2026 (10h30). Item P0 da seção "Diretor de imagens" em `estudio/MELHORIAS.md`.
Vai ao ar como o vídeo do dia **13/12 às 19h00** (Reel + TikTok) e o Bruno **fixa** no Instagram (e no TikTok, se der).

| Nome do render | Estilo | Duração prevista | Editoria | Receita |
|---|---|---|---|---|
| `13-12_como_escolhe_v2` | **C** (contagem 3-2-1) + `pos_historico.py` + `pos_minimo.py` | ~22 s (20 a 30 s) | confiança / sem cilada | controle (a v1 de 23/11 foi o melhor post do período: 252 views, 197 de alcance) |

**Por que estilo C e não moderno:** o moderno usa uma FOTO parada do Papai na abertura (ponto 2 da régua cai); o C usa 3 s da cena em movimento e é o formato que mais segura nos 3 primeiros segundos (44% de pulo contra 73-85% dos outros). O defeito da etiqueta "O Papai achou!" na testa (y ≈ 50-70 px) é contornado com um plano ABERTO (a cabeça fica no meio da tela, a etiqueta cai sobre o fundo da cozinha).

**O que muda da v1 para a v2:** a v1 dizia "4 filtros" com *exemplos ilustrativos*. A v2 mostra **prova real**: o gráfico do preço de cada achado, tirado do robô do Papai (`dados/monitor_precos.json`, um preço por dia desde 21/11). Nada de exemplo inventado.

---

## 1. Produtos (`docs/ofertas.json` + `dados/monitor_precos.json`, conferidos em 12/12 10h; fotos vistas: só produto, fundo branco, sem pessoas, sem texto estrangeiro)

| Nº | Filtro (rótulo) | Nome na tela | Loja | De | **Por** | Desc. | Prova no histórico | Link curto | chave |
|---|---|---|---|---|---|---|---|---|---|
| 3 | **PREÇO CAIU** | Câmera de segurança | KaBuM | R$ 279,90 | **R$ 119,90** | -57% | R$ 279,90 de 21/11 a 02/12; **R$ 119,90 desde 03/12** (10 dias) | opapaiachou.com.br/o/1fr4d5t | awin-17729-30355092813 |
| 2 | **LOJA OFICIAL** | Mixer Arno Turbomix Duo | Arno (loja da marca) | R$ 99,99 | **R$ 84,99** | -15% | R$ 99,99 de 01/12 a 11/12; R$ 84,99 em 12/12 (desconto pequeno, mas de verdade) | opapaiachou.com.br/o/1cjliun | awin-108626-40352632439 |
| 1 | **SEM CILADA** | Teclado gamer AOC | KaBuM | R$ 499,99 | **R$ 299,99** | -40% | o "de" R$ 499,99 valeu **21 dias seguidos** (21/11 a 11/12); caiu em 12/12 | opapaiachou.com.br/o/28hexmg | awin-17729-42471543475 |
| Reserva (nº 3 ou 1) | PREÇO CAIU | Câmera de segurança Bullet | KaBuM | R$ 429,90 | R$ 199,90 | -54% | R$ 429,90 até 02/12; R$ 199,90 desde 03/12 | opapaiachou.com.br/o/11j4wgt | awin-17729-30355092825 |
| Reserva (nº 2) | LOJA OFICIAL | LEGO Creator 3 em 1 Lobo | LEGO (loja da marca) | R$ 449,99 | R$ 299,99 | -33% | R$ 449,99 até 26/11; R$ 299,99 desde 27/11 | opapaiachou.com.br/o/2q9ecwb | awin-30511-45203674278 |

Família toda: a câmera é pra casa toda, o mixer pra quem cozinha, o teclado pro gamer da casa.
**Atenção ao render:** o teclado AOC caiu de preço HOJE (12/12). Se em 13/12 voltar a R$ 499,99 ou sair do site, o gerador recusa (`"ok": false`) → usar a reserva Bullet no nº 1 e mudar a fala para "câmera Bullet".

**Evitados de propósito (e o porquê – é a própria regra do vídeo):**
- **Mochila HyperX Knight** (`z3i5civ`, R$ 249,99 "de R$ 515,90", -52%): no robô ela custava **R$ 279,99 em 21/11** e **R$ 199,99 em 28/11**; o "de R$ 515,90" só apareceu em 27/11. Desconto real perto de 11%, e já esteve mais barata. **Recomendo ao Fiscal / Agente Site tirar do site ou mostrar o desconto real.**
- **LEGO DOTS Esporte** (`1m7ii1h`, R$ 19,99 "de R$ 39,99"): em 11 dias de monitor (21/11 a 01/12) sempre R$ 19,99; o "de" nunca apareceu no robô. Foi usado em 10 e 11/12 como "-50%". Não usar mais como "desconto".
- Teclado Redragon Pollux (`nrnvrhw`): o "de R$ 285,89" subiu de R$ 249,99 em 25/11; o desconto real é 40%, não 48% → fora do vídeo de confiança.

---

## 2. Gancho e capa

- **Na tela (0,0-1,5 s):** linha 1 "**SEM CILADA?**" em limão (palavra-destaque, maior) · linha 2 "3 FILTROS".
- **Falado (mesmas palavras da tela):** "Como o Papai escolhe sem cilada? Três filtros!"
- **Capa (gerar com o comando do 6.5 – testada em 12/12, a imagem binária não pôde ser enviada pela API de texto):** `midia/posts/capas/13-12_como_escolhe_v2.jpg` (1080x1920; Papai na cozinha, pílula SEM CILADA, "Câmera de segurança", "de R$ 279,90" riscado, **R$ 119,90** gigante em limão, @opapaiachou + site; texto dentro do recorte 4:5 do perfil). Gerada por `estudio/capa_reel.py`.
  URL: `https://raw.githubusercontent.com/Opapaiachou/papai-achou/main/midia/posts/capas/13-12_como_escolhe_v2.jpg` (Business Suite: Editar capa > Enviar imagem; TikTok Studio: Capa > Carregar).

## 3. Locução (voz padrão: Papai Noel do Kokoro `pm_santa`, `speed=1.12`, `lang="pt-br"`; 44,1 kHz, `highpass=f=70`, `acompressor=threshold=0.08:ratio=3:attack=5:release=80`, `volume=6dB`; uma frase por cartão, 0,2 s entre frases; trilha a 0,14) – **57 palavras**

1. "Como o Papai escolhe sem cilada? Três filtros!"
2. "Três: o preço caiu mesmo. Câmera de segurança, por cento e dezenove e noventa."
3. "Dois: loja oficial. Mixer Arno, por oitenta e quatro e noventa e nove."
4. "Um: sem desconto maquiado. Teclado gamer, por duzentos e noventa e nove e noventa e nove."
5. "Só o aprovado vai pro grupo. Link na bio!"

(O gerador monta "prefixo_fala + nome_fala + por <preço>" sozinho; preço falado com centavos, igual à tela.) Pronúncia: KaBuM e Arno já estão em `estudio/mg/pronuncia.py`; "AOC" fica só na tela (a fala diz "teclado gamer").

## 4. Cena do Papai

- **Abertura:** `cozinha_frigideira_66f542f3`, segundo **0,5** (plano aberto: o Papai sorri e levanta a frigideira até ~2,5 s; a cabeça fica no meio da tela, então a etiqueta "O Papai achou!" do motor cai sobre a coifa, não sobre o rosto). Não usada em 11/12 nem no roteiro de 12/12.
- **Fecho:** `presentes_segurando_presentes_513da984`, segundo 2.
- **Cena nova (se houver crédito no Flow; não é obrigatória):** segmento Tecnologia útil / sofá da sala. Gesto nunca usado: conferir o preço no celular.
  > "Homem brasileiro de óculos, barba, físico atlético, camiseta roxa, gorro de Papai Noel, sentado no sofá da sala com árvore de Natal, olha o celular desconfiado, aproxima o rosto da tela, depois sorri e faz joinha para a câmera; câmera na mão em leve push-in; luz natural, realista, sem texto na tela do celular, sem falas, sem logotipos."
  Salvar em `midia/cenas/tecnologia_conferindo_celular_<hash>.mp4` + `estudio/cenas.json` e usar `["tecnologia_conferindo_celular_<hash>", 0]` na abertura.

## 5. Decupagem plano a plano (~22 s; tempos estimados pelos renders C de 11/12 – confirmar os cortes no render, ver 6.2)

| Tempo | Plano | Texto (animação) | Efeito | Transição de saída |
|---|---|---|---|---|
| 0,0–1,5 s | Papai levanta a frigideira (plano aberto) | "**SEM CILADA?**" limão + "3 FILTROS" (**Pop in** do gerador) | **Blur reveal** 0,35 s + **light leak lilás** 0,9 s (pos_minimo) | – |
| 1,5–3,3 s | mesmo plano (Papai sorri para a câmera) | linhas seguem | film grain (vídeo todo) | **cartela 3** em outline + **flash lilás** |
| 3,3–5,6 s | Cartão nº 3 – câmera, pílula "PREÇO CAIU · KaBuM" | "de R$ 279,90" pequeno riscado; "**R$ 119,90**" **Bounce** com a fala | **Zoom punch** 0,4 s depois do corte | **Freeze frame** (o quadro congela) |
| 5,6–7,8 s | Freeze + **cartão do histórico** (279,90 → 119,90) | gráfico em **Mask reveal** (esq. → dir. em 0,5 s); "Preço conferido em 13/12" em **Typewriter**; carimbo **APROVADO** em **Pop in** | – | **cartela 2** + flash lilás |
| 7,8–11,8 s | Cartão nº 2 – mixer Arno, "LOJA OFICIAL · Arno" | "**R$ 84,99**" Bounce | Zoom punch | **cartela 1** + flash lilás |
| 11,8–14,1 s | Cartão nº 1 – teclado AOC, "SEM CILADA · KaBuM" | "de R$ 499,99" riscado; "**R$ 299,99**" Bounce | Zoom punch | **Freeze frame** |
| 14,1–16,6 s | Freeze + histórico (499,99 por 21 dias → 299,99) | Mask reveal + Typewriter + carimbo **SEM CILADA** (Pop in) | **Camera shake** 5 quadros no pouso do carimbo | flash lilás |
| 16,6–22,0 s | Fecho: Papai segurando presentes + site + **GRUPO /zap** + @opapaiachou (gerador) | "Só o aprovado vai pro grupo" | Zoom punch | fim |

Regras de tela: nada sobre o rosto (o cartão do histórico fica de y 560 a 1260, abaixo do queixo nos planos de produto – no C a tela de produto não tem o Papai); margem de 60 px; nada nos 250 px de baixo; vermelho só no gorro; o gráfico usa só violeta, violeta escuro, limão e lilás.

**Recursos**
- Transições (4): **cartela 3-2-1** (gerador) · **Flash lilás** (pós) · **Freeze frame** (pós, 1º uso real) · troca de cartão.
- Texto: principal **Mask reveal** (gráfico do preço) + **Typewriter** ("Preço conferido em 13/12") · apoio **Pop in** (carimbo e gancho) e **Bounce** (preço) · **Blur reveal** no gancho.
- Efeitos (5): **Freeze frame**, **Zoom punch**, **Camera shake**, **Light leak lilás**, **Film grain**.
- **Nunca usados no `historico_edicao.json` (publicados):** Freeze frame, Mask reveal, Typewriter, **gráfico do histórico de preço com carimbo** (recurso novo do canal) e **capa com texto grande**.

## 6. Como fazer (tudo por script, sem passo manual)

### 6.1 Pedido do gerador → `estudio/pedidos/2026-12-13.json`
```json
{
 "obs": "Diretor 12/12: vídeo de confiança 'Como o Papai escolhe um achado?' v2 (fixar no perfil). Roteiro: estudio/roteiros/como-o-papai-escolhe-v2.md",
 "videos": [
  {"nome": "13-12_como_escolhe_v2", "estilo": "C",
   "papai": ["cozinha_frigideira_66f542f3", 0.5],
   "papai_fecho": ["presentes_segurando_presentes_513da984", 2],
   "gancho": {"linhas": ["SEM CILADA?", "3 FILTROS"]},
   "fala_gancho": "Como o Papai escolhe sem cilada? Três filtros!",
   "fala_fecho": "Só o aprovado vai pro grupo. Link na bio!",
   "itens": [
    {"chave": "awin-17729-30355092813", "nome_tela": "Câmera de segurança", "nome_fala": "câmera de segurança", "prefixo_fala": "Três: o preço caiu mesmo.", "rotulo": "PREÇO CAIU"},
    {"chave": "awin-108626-40352632439", "nome_tela": "Mixer Arno Turbomix Duo", "nome_fala": "mixer Arno", "prefixo_fala": "Dois: loja oficial.", "rotulo": "LOJA OFICIAL"},
    {"chave": "awin-17729-42471543475", "nome_tela": "Teclado gamer AOC", "nome_fala": "teclado gamer", "prefixo_fala": "Um: sem desconto maquiado.", "rotulo": "SEM CILADA"}
   ]}
 ]
}
```

### 6.2 Cortes reais do render
```bash
ffmpeg -hide_banner -i midia/videos/13-12_como_escolhe_v2.mp4 -vf scdet=threshold=10 -an -f null - 2>&1 | grep -o "lavfi.scd.time: [0-9.]*"
```
Chame os cortes de C1 (gancho → nº 3), C2 (nº 3 → nº 2), C3 (nº 2 → nº 1), C4 (nº 1 → fecho).

### 6.3 Histórico de preço (freeze + mask reveal + typewriter + carimbo) – `estudio/pos_historico.py` (testado em 12/12)
```bash
python estudio/pos_historico.py midia/videos/13-12_como_escolhe_v2.mp4 /tmp/v2_hist.mp4 --conferido 13/12 \
  --caso "awin-17729-30355092813|KaBuM|<C2-2.3>|2.2|APROVADO|ok" \
  --caso "awin-17729-42471543475|KaBuM|<C4-2.5>|2.4|SEM CILADA|ok"
```
O que faz por dentro: extrai o quadro do início e o sobrepõe (`overlay ... enable=between(t,ini,fim)` = **freeze** sem mudar a duração nem o áudio); gera o cartão do gráfico com `estudio/marca_png.py` a partir de `dados/monitor_precos.json` e revela com `geq=a='alpha(X,Y)*lt(X,W*min(1,T/0.5))'` (**mask reveal**); a faixa "Preço conferido em 13/12" entra com `geq=a='alpha(X,Y)*lt(X,W*floor((T-0.6)/0.045)/N)'` (**typewriter**, 45 ms por letra); o carimbo entra aos 0,8 s em 3 quadros (135% → 112% → 100%, **pop in**). Teste de 12/12 em `11-12_top3_ate_50`: 19,5 s em ~20 s, `validar_video.py` OK.

### 6.4 Pós mínimo (flash, zoom punch, shake, blur reveal, light leak, grain) – passar os cortes do 6.2 (senão o scdet conta o cartão do gráfico como corte)
```bash
python estudio/pos_minimo.py /tmp/v2_hist.mp4 midia/videos/13-12_como_escolhe_v2_pos.mp4 --cortes <C1>,<C2>,<C3>,<C4> --shake <C4-2.5+0.85>
python estudio/validar_video.py midia/videos/13-12_como_escolhe_v2_pos.mp4
```
Para subir pelo navegador: comprimir com o comando de `estudio/mg/PEDIDOS.md` (mantém 1080x1920) e validar de novo.

### 6.5 Capa
Rodar no estúdio (ou em qualquer máquina com o repositório) e fazer commit do JPG; se o produto do nº 3 mudar, trocar título e preços:
```bash
python estudio/capa_reel.py midia/posts/capas/13-12_como_escolhe_v2.jpg --cena cozinha_frigideira_66f542f3 --seg 2 \
  --tema "SEM CILADA" --titulo "Câmera de segurança" --preco "R$ 119,90" --de "R$ 279,90"
```

## 7. Legendas

**Instagram (Reel, fixar no perfil):**
🔎 Como o Papai escolhe um achado? Sem cilada, em 3 filtros:

3️⃣ O preço caiu mesmo: câmera de segurança por R$ 119,90 (era R$ 279,90 até 02/12)
2️⃣ Loja oficial: mixer Arno Turbomix Duo por R$ 84,99 (era R$ 99,99)
1️⃣ Sem desconto maquiado: teclado gamer AOC por R$ 299,99 (custou R$ 499,99 por 21 dias seguidos)

O robô do Papai anota o preço de cada achado todo dia. Se o "de" subiu antes da promoção, não entra.
Salva pra conferir antes de comprar 📌

👉 Link na bio: opapaiachou.com.br
💬 Grupo de ofertas no WhatsApp: opapaiachou.com.br/zap

Qual filtro você já usava? Comenta 1, 2 ou 3 👇

Preços conferidos em 13/12, podem mudar a qualquer momento. #publi Links de afiliado: você não paga nada a mais.

#semcilada #dicadopapai #presentedenatal #natal2026 #achadinhos #papaiachou

**Primeiro comentário (IG):** "Os links estão no site 👉 opapaiachou.com.br · Grupo: opapaiachou.com.br/zap"

**TikTok (curta, item 23):** "🔎 Como o Papai escolhe sem cilada? Câmera R$ 119,90 · mixer Arno R$ 84,99 · teclado gamer R$ 299,99. Grupo: opapaiachou.com.br/zap 👇 Preços de 13/12, podem mudar. #publi #semcilada #achadinhos #papaiachou" (lista completa no comentário fixado). Rótulo de IA ligado; TikTok com "Conteúdo de marca" + "Conteúdo gerado por IA".

## 8. Nota prevista (régua `estudio/NOTA_QUALIDADE.md`)
| # | Ponto | Previsto | Prova / risco |
|---|---|---|---|
| 1 | Gancho | 1 | "SEM CILADA?" limão + "3 FILTROS" antes de 1,5 s, falado com as mesmas palavras |
| 2 | Papai em movimento | 1 | levanta a frigideira em plano aberto; cena fora de 11 e 12/12 |
| 3 | Preço | 1 | "de" pequeno riscado, "por" com bounce na fala + gráfico com o preço de hoje em limão |
| 4 | Narração | 1 | voz padrão, 57 palavras, preços com centavos |
| 5 | Ritmo | 1 | troca a cada 2,2-2,5 s (o gráfico divide o cartão em dois planos); ~22 s |
| 6 | Edição | 1 | só com `pos_historico.py` + `pos_minimo.py` |
| 7 | Área segura | 1 | plano aberto tira a etiqueta "O Papai achou!" do rosto – **conferir no quadro 0,5 s**; se cair na testa, vale 0 (nota 9) |
| 8 | Produtos | 1 | 3 no site, histórico real, família toda |
| 9 | Chamada | 1 | fecho com site + grupo /zap + "salva" na legenda |
| 10 | Estratégia | 1 | editoria confiança (a que mais performa) + vídeo para fixar |
**Previsto: 10.** Sem os pós: 9. Para o 10 garantido: corrigir a etiqueta do motor.html (descer para baixo da 2ª linha do gancho).
