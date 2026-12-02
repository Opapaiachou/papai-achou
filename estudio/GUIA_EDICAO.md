# Guia de edição dos vídeos do Papai Achou

Todo vídeo novo (Reels e TikTok, 9:16, 15 a 30 s) usa este cardápio. A regra é **evoluir a cada vídeo**:
nunca repetir a mesma combinação do vídeo anterior e sempre testar pelo menos 1 recurso novo,
mantendo o que deu mais retenção. Cada vídeo publicado é anotado em `estudio/historico_edicao.json`.

## Estrutura de um vídeo (ritmo)
- **0 a 1,5 s – gancho:** o Papai realista (rosto do Bruno, físico atlético, gorro de Natal, camiseta roxa) em movimento + 1 frase forte com palavra-destaque (ex.: "Presente de MARCA por menos de R$ 100").
- **1,5 a 20 s – produtos:** 3 a 5 produtos, cada um com 3 a 5 s; cartão de preço entra junto com a fala do locutor.
- **Últimos 3 s – chamada:** "Link na bio / opapaiachou.com.br" + handle @opapaiachou.
- Troca de plano a cada 1,5 a 3 s. O Papai não fala na tela; quem anuncia é o locutor.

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
Cores da palavra-destaque: limão #C6F432 sobre violeta #5B2EFF, ou vermelho de Natal #D62839. Nunca sobre o rosto.

## Animações de entrada de texto (1 principal + 1 de apoio por vídeo)
Scale up (cresce até o tamanho final) · Word-by-word (palavra por palavra) · Tracking animation (letras afastadas que se aproximam) · Mask reveal (revelado por máscara) · Blur reveal (de desfocado a nítido) · Bounce (entra com pequeno salto) · Typewriter (como se fosse digitado) · Slide in (desliza pela tela) · Pop in (surge rápido aumentando) · Fade in (aparece suavemente).
Sugestão: preço com Pop in ou Bounce; gancho com Word-by-word; nome do produto com Slide in.

## Efeitos visuais (2 a 4 por vídeo, sem exagero)
Tracking de texto (o texto acompanha a pessoa ou objeto) · Outline (contorno numa palavra ou objeto) · Freeze frame (congela um momento) · Flash frame (quadro branco muito rápido) · Light leak (vazamento de luz, combina com Natal) · Glow (brilho suave, bom em preço e luzinhas) · Film grain (textura de filme) · Motion blur (desfoque em movimento rápido) · Camera shake (tremor curto para enfatizar o preço) · Zoom punch (aproximação rápida numa palavra ou no preço).

## Como fazer na prática
- **No Flow (Veo):** peça na cena os movimentos que geram a transição: "o Papai passa uma caixa de presente na frente da câmera" (mask), "gira o corpo rápido" (spin), "aponta para a direita" (cut on action), "câmera aproxima rápido" (zoom punch). Varie gestos: nada de repetir o movimento do vídeo anterior.
- **Na edição (estudio/, ffmpeg):** flash (`fade` em branco de 2 a 4 quadros), freeze (`tpad=stop_mode=clone` + texto), speed ramp (`setpts` variável), zoom punch (`zoompan`/`scale` rápido), camera shake (`crop` com deslocamento senoidal curto), glitch (deslocamento de canais RGB por 3 a 5 quadros), split screen (`hstack`/`vstack` 540x480), light leak e film grain (sobreposição/`noise`), texto animado (`drawtext` com `alpha`/`fontsize` em função de `t`).
- Sempre: sem faixas pretas (recorte 540x960 a partir de 720x1280 em `crop=540:960:90:162`), preço legível, locução clara com trilha baixa (0,14), cartões sincronizados com a fala.

## Checklist antes de liberar
1. Gancho em até 1,5 s? 2. Pelo menos 2 transições e 1 recurso novo frente ao vídeo anterior? 3. Palavra-destaque no gancho e no preço? 4. Nenhum texto em cima do rosto? 5. Áudio sem estourar e cartões sincronizados? 6. Chamada final com o site? 7. Registro feito em `historico_edicao.json`.
