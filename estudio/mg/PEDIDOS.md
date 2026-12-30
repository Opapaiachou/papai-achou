# Vídeos por pedido (sem navegador, sem créditos do Flow)

## TEMA DA VEZ (OBRIGATÓRIO desde 23/12/2026, pedido do Bruno): leia `estudio/CAMPANHAS.md`
O tema do dia (vídeo, Stories, grupo) sai da tabela de `estudio/CAMPANHAS.md`: ano novo, saldão, férias e volta às aulas. Ela vale acima da ordem da fila de receitas.
Não use mais receita de Natal ou de ceia. Nunca prometa entrega. Em 23/12, o vídeo das 19h é `23-12_ano_novo_casa_nova` (pedido 2026-12-23-v2), NÃO o `23-12_mesa_da_ceia`.

1. Crie `estudio/pedidos/<AAAA-MM-DD>.json` (formato completo no topo de `estudio/mg/gerar.py`) e faça commit pela API do GitHub.
2. O workflow "Estúdio de vídeos" roda sozinho (~5-10 min) e publica:
   - `midia/videos/<nome>.mp4` → URL pública `https://raw.githubusercontent.com/Opapaiachou/papai-achou/main/midia/videos/<nome>.mp4` (use no Metricool);
   - `midia/posts/post_pedido-<AAAA-MM-DD>/resultado.json` → preços usados, links curtos e vídeos que NÃO saíram (produto fora do site).
3. Confira o resultado.json antes de programar. Vídeo já existente não é refeito (use `"refazer": true`).
4. **Vídeo com `"ok": false` (foto não baixou ou produto fora do site) NUNCA é usado**: não programe, não reaproveite vídeo antigo no lugar e não poste o produto sem foto. Troque o produto por outro do `docs/ofertas.json` com foto válida e gere de novo.

Estilos: `moderno` (legendas editoriais: serifa itálica + sans, cotelê/quadriculado), `A` (tipografia cinética), `B` (objeto contínuo),
`C` (top 3 com contagem), `story` (1 achado, 8 s, área segura do Instagram, "TOQUE NO LINK").
Voz: SÓ o Finn, em arquivos ("narracao") ou, sem narração, "sem_voz": true (só trilha e texto; ver o topo do gerar.py). A voz antiga foi desligada em 30/12. Trilha 120 BPM e preços SEMPRE do docs/ofertas.json na hora do render.
Cenas do Papai para "papai"/"papai_fecho": nomes dos arquivos em midia/cenas (sem .mp4) + segundo do quadro.
Nos estilos A/B/C o gancho usa 3 s da cena a partir desse segundo (o Papai se mexe); escolha um segundo com gesto.

## Bebidas alcoólicas e lingerie (decisão do Bruno em 13/12/2026)
- PODEM ir ao site e aos posts ORGÂNICOS das contas @opapaiachou (Reels, TikTok, Stories, carrossel, grupo e Telegram).
- Bebida alcoólica: NUNCA em anúncio pago nem impulsionamento (restrição de público); post sempre com o aviso
  "🔞 Venda proibida para menores de 18 anos. Aprecie com moderação." (o robô já põe no texto: `regras.AVISO_BEBIDA`).
  Nada de mostrar alguém bebendo, nem o Papai com bebida, nem associar a direção ou esporte. Acessórios
  (taças, abridor, copo, adega) são produto comum e não levam o aviso.
- Lingerie: tratar como produto normal de moda. Use só a foto do PRODUTO (peça sozinha ou em manequim/cabide);
  sem modelo em pose sensual, sem close de corpo; não use lingerie como capa de Reel/TikTok nem como Story isolado.
  Se a única foto disponível for apelativa, troque o produto.
- Para anúncio pago, use só produtos em que `regras.pode_anuncio_pago(nome)` é verdadeiro (sem bebida e sem lingerie).
- Continua BLOQUEADO: conteúdo sexual/adulto, réplica ou falsificação, promessa de saúde ou emagrecimento e produto sem foto.

## Para a nota 8+ (desde 08/12 – régua em `estudio/NOTA_QUALIDADE.md`)
- Falas curtas: `fala_gancho` até 8 palavras, `nome_fala` até 3 palavras, `fala_fecho` até 8 palavras. O gerador fala só o preço "por" (com centavos); o "de" aparece pequeno e riscado na tela.
- Marcas: a pronúncia vem de `estudio/mg/pronuncia.py` (Nike = "Náiqui"). Escreva a marca normal na fala; se for uma marca nova, acrescente na tabela antes.
- Estilo C: a contagem 3-2-1 é automática; `rotulo` é o público ("PRA QUEM TREINA"), curto, e vai na pílula do topo.
- O fecho dos estilos A/B/C e moderno já mostra o Papai, o site e o GRUPO NO WHATSAPP /grupo.

## Chamadas para o site e o grupo do WhatsApp (OBRIGATÓRIO desde 05/12)
Baseado no doc "Benchmark de concorrentes – Papai Achou" (https://claude.ai/artifact/2nW5g6rJQh1Fa1L7CMFsau). Todo conteúdo leva a pessoa para o SITE ou para o GRUPO:
- Legenda de Reels/TikTok: gancho → preços → "👉 Link na bio: opapaiachou.com.br" → "💬 Grupo de ofertas no WhatsApp: opapaiachou.com.br/grupo" → pergunta que gere comentário (ex.: "Qual desses você dava de presente? Comenta 1, 2 ou 3 👇") → #publi e "preços podem mudar".
- Primeiro comentário no Instagram (firstCommentText): "Os links estão no site 👉 opapaiachou.com.br · Grupo: opapaiachou.com.br/grupo".
- Fim do vídeo: cartão "Link na bio" + "Grupo no WhatsApp" com @opapaiachou; a locução fecha com "Link na bio e entra no grupo do Papai!".
- Stories (por dia): 1 com adesivo para o produto no site (UTM) + 1 "Entra no grupo" com adesivo para https://opapaiachou.com.br/grupo?o=story; 1 enquete ou caixinha por dia ("Qual presente falta pra você?").
- Carrossel: última lâmina "VER TODOS NO SITE" + "GRUPO NO WHATSAPP: opapaiachou.com.br/grupo".
- Grupo do WhatsApp: 1 vez por dia "Chama alguém pro grupo do Papai 👇 opapaiachou.com.br/grupo".
- O site já tem botão fixo do grupo e convite no meio da vitrine (docs/convite.js); medir clique_rede (rede=whatsapp, local=flutuante|vitrine) no GA4.

## Antes de planejar (OBRIGATÓRIO desde 05/12)
- Leia a análise mais recente em `estudio/analises/` e o benchmark do dia em `estudio/benchmark/` e aplique as regras.
  Hoje: 1 vídeo DICA DO PAPAI + 1 TOP 3 em contagem por dia; gancho com pergunta/número; motivo para salvar e compartilhar.
- Ao fim de cada noite, escreva `estudio/analises/<AAAA-MM-DD>.md` com os números do dia e o que mudar (mesmo formato).

## Programação (Metricool no limite do plano desde 05/12)
- Não programe no Metricool enquanto o limite não for liberado (os posts falham com "account limit").
- Programe direto nas plataformas pelo Chrome do Bruno: Instagram em Meta Business Suite > Criar reel (reels_composer) > Programar;
  TikTok em TikTok Studio > Carregar > Programar, com "Divulgue o conteúdo" + "Conteúdo de marca" e "Conteúdo gerado por IA".
  Vídeo até ~3,5 MB para subir pelo navegador. Para comprimir, MANTENHA 1080x1920 (nunca reduza o tamanho da tela, nunca corte nem gire):
  `ffmpeg -i in.mp4 -vf "scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p" -r 30 -c:v libx264 -profile:v high -crf 28 -preset slow -c:a aac -b:a 96k -ar 44100 -movflags +faststart out.mp4`
  (se ainda passar de 3,5 MB, suba o -crf de 2 em 2 até 32) e rode `python estudio/validar_video.py out.mp4` antes de subir: só suba com "OK".


## Formato (trava desde 06/12 – ver estudio/FORMATO_VIDEO.md)
Todos os estilos saem em 1080x1920 (9:16), H.264, yuv420p, 30 fps. Depois do render o `validar_video.py` confere; se reprovar, o vídeo não é publicado e o `resultado.json` traz `"ok": false` com o motivo. Só programe o que vier com `"ok": true` e `"formato": "1080x1920 9:16 H.264 30fps"`. Ganchos curtos (até ~14 caracteres por linha).

## Receita da fila de replicação (OBRIGATÓRIO desde 07/12 – ver estudio/benchmark/REPLICAR.md)
Pedido do Bruno: pegar o que mais engaja nos concorrentes e replicar no nosso modelo.
- Todo dia, 1 dos 2 vídeos vem da `estudio/benchmark/fila_replicar.json`: a primeira receita com `"status": "testar"` e prazo válido (use o `pedido_modelo`, trocando a data e os produtos se algum saiu do site ou está sem foto). O outro vídeo é o melhor formato da tabela "Formatos vencedores" (controle).
- Depois de programar, mude a receita para `"status": "em_teste"` e preencha `"no_ar": {"data": "AAAA-MM-DD", "video": "<nome>", "redes": ["instagram", "tiktok"]}` (commit pequeno). O Analista mede 48 h depois.
- Stories (`tipo: story`) e chamadas (`tipo: chamada`) da fila entram junto, se couberem no dia. `precisa_bruno` só com o OK dele.

## Stories do dia em IMAGEM: 10 achados + grupo (OBRIGATÓRIO desde 08/12, pedido do Bruno)
Economia de créditos: os Stories de produto são imagens 1080x1920 geradas pelo estúdio (`estudio/stories_dia.py`), sem vídeo e sem Flow.
1. Logo cedo, crie `estudio/stories/<AAAA-MM-DD>.json` com `{"qtd": 10}` (ou `"chaves": [...]` para escolher produtos; o resto é completado sozinho) e faça commit pela API.
2. Em ~10 min sai `midia/posts/post_stories-<data>/`: `01.jpg`…`10.jpg` (produtos, lojas intercaladas) + `11.jpg` (entra no grupo) e `links.json` (horário e o link com UTM de cada um).
3. Programe no **Meta Business Suite** pelo Chrome do Bruno: Criar story → imagem → **adesivo de Link** com o `link` do links.json, **SEM ARRASTAR** (Bruno, 29/12): aplique e deixe no centro, onde ele nasce; a seta "TOQUE NO LINK" da arte já aponta para esse ponto. Antes de programar, confira na prévia que ele está logo abaixo da seta e não cobre foto, nome nem preço → Programar no `horario` (blocos 8h30, 12h30, 19h30; o do grupo às 19h50). Horário que já passou: use o próximo bloco.
4. Se o Business Suite não oferecer o adesivo de link ao programar, NÃO poste sem link: avise o Bruno com a página `https://opapaiachou.com.br/stories.html?d=<data>` (ele baixa e cola o link pelo celular).
5. Enquete/caixinha: 1 por dia, só pelo app (Bruno). Stories em vídeo só quando forem receita da fila de replicação.
6. No relatório, liste os 11 horários programados e, no dia seguinte, os toques no link (Insights do Story) e as sessões com utm_medium=story no GA4.
