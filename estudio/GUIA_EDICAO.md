# Guia de edição dos vídeos do Papai Achou

Todo vídeo novo (Reels e TikTok, 9:16, 15 a 30 s) usa este cardápio. A regra é **evoluir a cada vídeo**:
nunca repetir a mesma combinação do vídeo anterior e sempre testar pelo menos 1 recurso novo,
mantendo o que deu mais retenção. Cada vídeo publicado é anotado em `estudio/historico_edicao.json`.

## NOTA DE QUALIDADE (régua fixa desde 08/12) – leia `estudio/NOTA_QUALIDADE.md`
Pedido do Bruno: só publicar vídeo **nota 8 ou 9**, e trabalhar cada roteiro para chegar ao **10**. A nota é a soma de 10 critérios de 1 ponto (gancho, Papai em movimento, preço, narração, ritmo, edição, área segura, produtos, chamada, estratégia), cada um provado no vídeo. Nota 7 só sai com o ponto que faltou anotado; nota 6 ou menos volta para correção. Todo roteiro termina com a **nota prevista** ponto a ponto e o que falta para o 10.
**Pronúncia:** a voz padrão lê marcas pela tabela `estudio/mg/pronuncia.py` (Nike = "Náiqui", KaBuM = "Cabúm", Shopee = "Xópi"…). Marca nova no roteiro = conferir se está na tabela; se não estiver, acrescentar e conferir os fonemas antes do render. O preço é falado com centavos, igual à tela.

## FORMATO OBRIGATÓRIO (trava desde 06/12) – leia `estudio/FORMATO_VIDEO.md`
Todo vídeo de Reels, Stories e TikTok: **1080 x 1920 (9:16)**, pixel quadrado, H.264, yuv420p, 30 fps, AAC. Nenhum texto a menos de 60 px da borda. Só programe vídeo com `"ok": true` e `"formato": "1080x1920 9:16 H.264 30fps"` no resultado.json (ou "OK" no `python estudio/validar_video.py <arquivo>`). Vídeos do gerador até 06/12 (720x1280) não podem ser publicados. Para comprimir antes de subir, use o comando de `estudio/mg/PEDIDOS.md` (mantém 1080x1920).

## REPLICAR O QUE MAIS ENGAJA NOS CONCORRENTES (pedido do Bruno, desde 07/12)
Método em `estudio/benchmark/REPLICAR.md`; receitas em `estudio/benchmark/fila_replicar.json`.
- **Diretor de imagens:** o roteiro do dia seguinte (`estudio/roteiros/<data>.md`) tem DOIS vídeos: (A) a primeira receita `"testar"` da fila com prazo válido — fiel à estrutura e ao tipo de gancho que deu engajamento no concorrente, mas 100% na nossa marca — e (B) o melhor formato da tabela "Formatos vencedores" (controle). Em cada roteiro, deixe o bloco de pedido pronto e anote o id da receita (R0X) no `historico_edicao.json`. Na nota dos posts, avalie também se a receita foi seguida.
- **Gerente de marketing:** produz os dois e marca a receita como `"em_teste"` (regra em `estudio/mg/PEDIDOS.md`).
- Copiar só o padrão (gancho, estrutura, ritmo, chamada); nunca textos, imagens, músicas ou marcas dos concorrentes.

## Público e voz
- O Papai Achou é para a **família toda** (mãe, pai, filhos, avós, quem cozinha, quem treina, o gamer da casa), não só para pais. Nada de títulos "pai atleta", "pai gamer": use "pra quem ama esporte", "pro gamer da casa", "presente pra família toda".
- **Voz padrão das campanhas (a mesma de 01/12): Papai Noel do Kokoro** — voz `pm_santa`, `speed=1.12`, `lang="pt-br"` (kokoro-onnx, o estúdio já baixa o modelo no workflow). Tratamento: reamostrar para 44,1 kHz, `highpass=f=70`, `acompressor=threshold=0.08:ratio=3:attack=5:release=80`, `volume=6dB`. Gere uma frase por cartão (pausa de 0,2 s entre frases) para sincronizar os preços com a fala. NÃO trocar por outra voz (neural/edge-tts, Antonio, voz feminina) sem o Bruno pedir.

## Produção do dia a dia: vídeos por pedido (OBRIGATÓRIO para economizar)
- Vídeos de achados, Reels/TikTok e Stories são feitos pelo **gerador por pedido** (`estudio/mg/`, instruções em `estudio/mg/PEDIDOS.md`): crie `estudio/pedidos/<AAAA-MM-DD>.json` pela API do GitHub e o próprio workflow renderiza tudo (voz padrão, trilha na batida, preços do `docs/ofertas.json`) em `midia/videos/<nome>.mp4`. Sem navegador e sem créditos.
- Estilos: `moderno` (legendas editoriais: serifa itálica Instrument Serif/Playfair + Inter Tight, fundos cotelê/quadriculado, grão), `A` tipografia cinética, `B` objeto contínuo, `C` top 3, `story` (1 achado, 8 s, "TOQUE NO LINK").
- Flow (créditos) só para cenas novas do Papai em movimento; as cenas ficam em `midia/cenas/` e o gerador reaproveita os quadros.
- Links com UTM por conteúdo: `https://opapaiachou.com.br/?achado=<id>&utm_source=<instagram|tiktok|whatsapp>&utm_medium=<story|reels|video|grupo>&utm_campaign=natal_<DDMM>&utm_content=<nome>` (o `<id>` é o hash `idDo` de `docs/app.js` sobre a chave do produto). Stories saem com autoPublish=false para o Bruno colar o link no adesivo.

## Chamadas para o site e o grupo do WhatsApp (OBRIGATÓRIO desde 05/12)
Baseado no doc "Benchmark de concorrentes – Papai Achou" (https://claude.ai/artifact/2nW5g6rJQh1Fa1L7CMFsau). Todo conteúdo leva a pessoa para o SITE ou para o GRUPO:
- Legenda de Reels/TikTok: gancho → preços → "👉 Link na bio: opapaiachou.com.br" → "💬 Grupo de ofertas no WhatsApp: opapaiachou.com.br/zap" → pergunta que gere comentário (ex.: "Qual desses você dava de presente? Comenta 1, 2 ou 3 👇") → #publi e "preços podem mudar".
- Fim do vídeo: cartão "Link na bio" + "Grupo no WhatsApp" com @opapaiachou; a locução fecha com "Link na bio e entra no grupo do Papai!".
- Stories (por dia): 1 com adesivo para o produto no site (UTM) + 1 "Entra no grupo" com adesivo para https://opapaiachou.com.br/zap?z=story; 1 enquete ou caixinha por dia.
- Carrossel: última lâmina "VER TODOS NO SITE" + "GRUPO NO WHATSAPP: opapaiachou.com.br/zap".
- O site tem botão fixo do grupo e convite na vitrine (docs/convite.js). Detalhes completos em estudio/mg/PEDIDOS.md.

## Carrossel do Instagram (padrão aprovado – OBRIGATÓRIO)
Nunca publicar carrossel só com as fotos dos produtos. Todo carrossel segue o padrão abaixo (1080x1350):
- **Slide 1 – capa:** foto do Papai realista (quadro de uma cena de `midia/cenas/` do mesmo segmento), logo "papai achou" no topo, selo limão com o tema (ex.: PRESENTE DE MARCA), título em branco + segunda linha em limão, subtítulo e "arrasta pro lado".
- **Slides de produto (5 a 7):** fundo violeta com pontinhos, logo Papai Achou + @opapaiachou e paginação no topo, cartão branco com a foto, pílula da loja, selo limão "-XX% OFF", nome, "de R$ X" riscado, "R$ Y" grande em violeta, "Preço conferido em DD/MM • pode mudar" e o botão "link na bio > opapaiachou.com.br".
- **Último slide – fechamento:** foto do Papai, chamada (ex.: "Filtro por marca / no site do Papai"), botão limão "VER TODOS NO SITE", site e "links de afiliado".
- Como gerar: `estudio/semana.py` (função `carrossel()` com os produtos de `docs/ofertas.json`) para os cartões e `estudio/capas_papai.py` (`trocar()`) para capa e fechamento com o Papai. O workflow do estúdio publica em `midia/posts/post_<data>-<tema>/`; use esses arquivos (raw.githubusercontent.com) no Metricool.
- Só use produtos que ainda estão no `docs/ofertas.json` na hora de gerar (o robô tira do site o que saiu do ar ou subiu de preço).

## Estrutura de um vídeo (ritmo)
- **0 a 1,5 s – gancho:** o Papai realista (rosto do Bruno, físico atlético, gorro de Natal, camiseta roxa) em movimento + 1 frase forte com palavra-destaque (ex.: "Presente de MARCA por menos de R$ 100").
- **1,5 a 20 s – produtos:** 3 a 5 produtos, cada um com 3 a 5 s; cartão de preço entra junto com a fala do locutor.
- **Últimos 3 s – chamada:** "Link na bio / opapaiachou.com.br" + handle @opapaiachou.
- Troca de plano a cada 1,5 a 3 s. O Papai não fala na tela; quem anuncia é o locutor.

## Identidade visual (OBRIGATÓRIO – não inventar cores)
A paleta é fixa. Toda arte, vídeo, carrossel e página usa SÓ estas cores:

| Papel | Cor | Uso |
|---|---|---|
| Principal | Violeta **#5B2EFF** | fundos, faixas, botões |
| Profundidade | Violeta escuro **#1A0B5C** | degradês (violeta → violeta escuro), contornos de texto, rodapé |
| Destaque | Limão **#C6F432** | palavra-destaque, preço, botão principal, selos |
| Apoio claro | Lilás **#F4F1FF** | fundos claros, cartões, texto secundário sobre escuro |
| Texto | Branco **#FFFFFF** | textos sobre violeta |

- Fonte: **Outfit ExtraBold/Black** nos títulos e preços; Inter nos textos corridos.
- Natal: o vermelho aparece SÓ no gorro do Papai/mascote e em detalhes pequenos (no máximo 5% da tela). Nada de fundo, faixa, título ou preço vermelho.
- Proibido: laranja, amarelo, azul, verde-escuro, rosa ou qualquer cor fora da tabela em textos, fundos, light leak e brilhos.
- Efeitos com cor seguem a paleta: light leak e glow em **lilás/violeta claro ou limão** (nunca laranja); flash em branco ou lilás; preço "de" riscado em lilás/branco com risco limão ou branco.
- Degradê padrão: violeta #5B2EFF em cima → violeta escuro #1A0B5C embaixo.
- Melhorias são bem-vindas DENTRO da paleta: variações de opacidade, degradês entre as cores da marca, contraste, sombras em violeta escuro, cartões lilás. Teste uma melhoria por vez e anote o resultado no histórico.

## Cenas do Papai por segmento (cada vídeo em um ambiente diferente)
Nada de repetir o mesmo cenário e o mesmo gesto. O ambiente e a ação do Papai seguem o tipo de produto do vídeo.
Padrão do personagem em todas: o Papai realista (rosto do Bruno), físico atlético, camiseta roxa (no esporte pode ser
camiseta/regata roxa esportiva), gorro de Papai Noel em dezembro, sem falar na tela. Vertical 9:16, câmera com movimento
(travelling, drone, câmera na mão, slow motion), luz natural bonita.

| Segmento | Ambientes | Ações do Papai (variar a cada vídeo) |
|---|---|---|
| Fitness / esporte (Nike, adidas, Mizuno, Olympikus) | parque ao amanhecer, pista de corrida, quadra de basquete de rua, quadra de futsal, academia, praia | correndo em slow motion, amarrando o tênis, arremessando a bola na cesta, chutando a bola, pulando corda, levantando halter, alongando, bebendo água na garrafa |
| Casa e cozinha | cozinha moderna iluminada, churrasqueira na varanda, mesa de jantar de Natal | cozinhando e virando a frigideira, tirando comida da air fryer, cortando legumes, servindo café, montando a mesa da ceia, abrindo um pote |
| Presentes de Natal | sala com árvore de Natal, rua de compras enfeitada, shopping, porta de casa | carregando sacolas de presentes, embrulhando presente, entregando presente para a família, colocando presentes embaixo da árvore |
| Crianças / brinquedos | sala com brinquedos, quintal, parquinho | brincando de carrinho no chão, montando LEGO, segurando a bicicleta de uma criança (criança de costas, sem rosto), abrindo caixa de brinquedo |
| Tecnologia útil / gamer | home office, setup gamer com luz neon, sofá da sala | jogando videogame empolgado, colocando o fone, testando a caixa de som, mexendo no celular, desembalando produto |
| Moda e calçados | rua urbana, closet, provador, frente do espelho | provando o tênis, ajeitando a jaqueta, desfilando na rua, se olhando no espelho |
| Beleza e cuidados | banheiro clean, penteadeira | passando perfume, arrumando a barba, entregando kit de presente para a esposa (de costas) |
| Escola | mesa de estudo, porta da escola | arrumando a mochila, separando material, entregando lancheira |

Regras:
- Gere no Flow 1 cena por segmento do vídeo (2 a 4 cenas curtas por vídeo), cada uma com movimento de câmera diferente.
- Guarde as cenas boas em `midia/cenas/<segmento>/` no repositório e anote em `estudio/cenas.json` (segmento, ambiente, ação, arquivo, data). Reaproveite cenas para economizar créditos, mas nunca a mesma cena em dois vídeos seguidos.
- Prompt base para o Flow (Veo, 9:16): "Homem brasileiro de óculos, barba, físico atlético, camiseta roxa, gorro de Papai Noel, [AÇÃO] em [AMBIENTE], câmera [MOVIMENTO], luz natural, realista, sem texto, sem falas."

## Transições (escolha 2 ou 3 por vídeo)
| Nome | O que é | Quando usar |
|---|---|---|
| Seamless transition | transição planejada para parecer que o vídeo nunca foi cortado | abertura do Papai → primeiro produto |
| Split screen | divide a tela para mostrar duas cenas ao mesmo tempo | comparar "preço de" x "preço por", ou Papai + produto |
| Freeze frame | congela a imagem e introduz um texto ou elemento gráfico | revelar o preço |
| Speed ramp | acelera e desacelera o vídeo para criar impacto | gesto do Papai antes do preço |
| Mask transition | uma pessoa ou objeto passa na frente e serve de máscara para revelar outra cena | Papai passa a mão/caixa na frente da câmera |
| Spin transition | rotação da câmera ou da imagem | troca de categoria |
| Glitch transition | distorção digital breve antes da próxima cena | produto de tecnologia/gamer |
| Flash transition | um flash branco ou claro separa as cenas | entre produtos, no ritmo da trilha |
| Cut on action | corta durante um movimento, mantendo a continuidade | Papai aponta → corte para o produto |
| Match cut | corta entre duas cenas com formas, posições ou movimentos semelhantes | caixa do Papai ↔ caixa do produto |

## Texto com palavra-destaque
A frase inteira aparece, mas UMA palavra recebe cor, tamanho ou animação diferente.
Exemplo: *O segredo é a* **CONSTÂNCIA**. No Papai Achou: *Presente bom e* **BARATO**; *Tênis Nike por* **R$ 151**.
Cor da palavra-destaque: limão #C6F432 (sobre violeta ou com contorno violeta escuro). Nunca sobre o rosto.

## Animações de entrada de texto (1 principal + 1 de apoio por vídeo)
Scale up (cresce até o tamanho final) · Word-by-word (palavra por palavra) · Tracking animation (letras afastadas que se aproximam) · Mask reveal (revelado por máscara) · Blur reveal (de desfocado a nítido) · Bounce (entra com pequeno salto) · Typewriter (como se fosse digitado) · Slide in (desliza pela tela) · Pop in (surge rápido aumentando) · Fade in (aparece suavemente).
Sugestão: preço com Pop in ou Bounce; gancho com Word-by-word; nome do produto com Slide in.

## Efeitos visuais (2 a 4 por vídeo, sem exagero)
Tracking de texto (o texto acompanha a pessoa ou objeto) · Outline (contorno numa palavra ou objeto) · Freeze frame (congela um momento) · Flash frame (quadro branco muito rápido) · Light leak (vazamento de luz em lilás/limão, nunca laranja) · Glow (brilho suave em limão no preço) · Film grain (textura de filme) · Motion blur (desfoque em movimento rápido) · Camera shake (tremor curto para enfatizar o preço) · Zoom punch (aproximação rápida numa palavra ou no preço).

## Como fazer na prática
- **No Flow (Veo):** peça na cena os movimentos que geram a transição: "o Papai passa uma caixa de presente na frente da câmera" (mask), "gira o corpo rápido" (spin), "aponta para a direita" (cut on action), "câmera aproxima rápido" (zoom punch). Varie gestos: nada de repetir o movimento do vídeo anterior.
- **Na edição (estudio/, ffmpeg):** flash (`fade` em branco de 2 a 4 quadros), freeze (`tpad=stop_mode=clone` + texto), speed ramp (`setpts` variável), zoom punch (`zoompan`/`scale` rápido), camera shake (`crop` com deslocamento senoidal curto), glitch (deslocamento de canais RGB por 3 a 5 quadros), split screen (`hstack`/`vstack` 540x480), light leak e film grain (sobreposição/`noise`), texto animado (`drawtext` com `alpha`/`fontsize` em função de `t`).
- Sempre: sem faixas pretas (recorte 540x960 a partir de 720x1280 em `crop=540:960:90:162`), preço legível, locução clara com trilha baixa (0,14), cartões sincronizados com a fala. A saída final é SEMPRE 1080x1920 (`scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p`, 30 fps).

## Checklist antes de liberar
- [ ] Formato conferido: 1080x1920 9:16, yuv420p, 30 fps (`validar_video.py` OK) e nenhum texto cortado na borda
1. Gancho em até 1,5 s? 2. Pelo menos 2 transições e 1 recurso novo frente ao vídeo anterior? 3. Palavra-destaque no gancho e no preço? 4. Nenhum texto em cima do rosto? 5. Áudio sem estourar e cartões sincronizados? 6. Chamada final com o site? 7. Registro feito em `historico_edicao.json`. 8. Nota ≥ 8 na régua de `estudio/NOTA_QUALIDADE.md` (pontos anotados), com as marcas faladas certo (`estudio/mg/pronuncia.py`) e o preço falado igual ao da tela?
