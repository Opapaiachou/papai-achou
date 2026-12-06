# Vídeos por pedido (sem navegador, sem créditos do Flow)

1. Crie `estudio/pedidos/<AAAA-MM-DD>.json` (formato completo no topo de `estudio/mg/gerar.py`) e faça commit pela API do GitHub.
2. O workflow "Estúdio de vídeos" roda sozinho (~5-10 min) e publica:
   - `midia/videos/<nome>.mp4` → URL pública `https://raw.githubusercontent.com/Opapaiachou/papai-achou/main/midia/videos/<nome>.mp4` (use no Metricool);
   - `midia/posts/post_pedido-<AAAA-MM-DD>/resultado.json` → preços usados, links curtos e vídeos que NÃO saíram (produto fora do site).
3. Confira o resultado.json antes de programar. Vídeo já existente não é refeito (use `"refazer": true`).
4. **Vídeo com `"ok": false` (foto não baixou ou produto fora do site) NUNCA é usado**: não programe, não reaproveite vídeo antigo no lugar e não poste o produto sem foto. Troque o produto por outro do `docs/ofertas.json` com foto válida e gere de novo.

Estilos: `moderno` (legendas editoriais: serifa itálica + sans, cotelê/quadriculado), `A` (tipografia cinética), `B` (objeto contínuo),
`C` (top 3 com contagem), `story` (1 achado, 8 s, área segura do Instagram, "TOQUE NO LINK").
Voz padrão (Kokoro pm_santa 1.12 tratada), trilha 120 BPM e preços SEMPRE do docs/ofertas.json na hora do render.
Cenas do Papai para "papai"/"papai_fecho": nomes dos arquivos em midia/cenas (sem .mp4) + segundo do quadro.

## Chamadas para o site e o grupo do WhatsApp (OBRIGATÓRIO desde 05/12)
Baseado no doc "Benchmark de concorrentes – Papai Achou" (https://claude.ai/artifact/2nW5g6rJQh1Fa1L7CMFsau). Todo conteúdo leva a pessoa para o SITE ou para o GRUPO:
- Legenda de Reels/TikTok: gancho → preços → "👉 Link na bio: opapaiachou.com.br" → "💬 Grupo de ofertas no WhatsApp: opapaiachou.com.br/zap" → pergunta que gere comentário (ex.: "Qual desses você dava de presente? Comenta 1, 2 ou 3 👇") → #publi e "preços podem mudar".
- Primeiro comentário no Instagram (firstCommentText): "Os links estão no site 👉 opapaiachou.com.br · Grupo: opapaiachou.com.br/zap".
- Fim do vídeo: cartão "Link na bio" + "Grupo no WhatsApp" com @opapaiachou; a locução fecha com "Link na bio e entra no grupo do Papai!".
- Stories (por dia): 1 com adesivo para o produto no site (UTM) + 1 "Entra no grupo" com adesivo para https://opapaiachou.com.br/zap?z=story; 1 enquete ou caixinha por dia ("Qual presente falta pra você?").
- Carrossel: última lâmina "VER TODOS NO SITE" + "GRUPO NO WHATSAPP: opapaiachou.com.br/zap".
- Grupo do WhatsApp: 1 vez por dia "Chama alguém pro grupo do Papai 👇 opapaiachou.com.br/zap".
- O site já tem botão fixo do grupo e convite no meio da vitrine (docs/convite.js); medir clique_rede (rede=whatsapp, local=flutuante|vitrine) no GA4.

## Antes de planejar (OBRIGATÓRIO desde 05/12)
- Leia a análise mais recente em `estudio/analises/` e o benchmark do dia em `estudio/benchmark/` e aplique as regras.
  Hoje: 1 vídeo DICA DO PAPAI + 1 TOP 3 em contagem por dia; gancho com pergunta/número; motivo para salvar e compartilhar.
- Ao fim de cada noite, escreva `estudio/analises/<AAAA-MM-DD>.md` com os números do dia e o que mudar (mesmo formato).

## Programação (Metricool no limite do plano desde 05/12)
- Não programe no Metricool enquanto o limite não for liberado (os posts falham com "account limit").
- Programe direto nas plataformas pelo Chrome do Bruno: Instagram em Meta Business Suite > Criar reel (reels_composer) > Programar;
  TikTok em TikTok Studio > Carregar > Programar, com "Divulgue o conteúdo" + "Conteúdo de marca" e "Conteúdo gerado por IA".
  Vídeo até ~3,5 MB para subir pelo navegador (comprimir com ffmpeg -crf 26 se precisar).
