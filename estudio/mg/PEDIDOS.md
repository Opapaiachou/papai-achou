# Vídeos por pedido (sem navegador, sem créditos do Flow)

1. Crie `estudio/pedidos/<AAAA-MM-DD>.json` (formato completo no topo de `estudio/mg/gerar.py`) e faça commit pela API do GitHub.
2. O workflow "Estúdio de vídeos" roda sozinho (~5-10 min) e publica:
   - `midia/videos/<nome>.mp4` → URL pública `https://raw.githubusercontent.com/Opapaiachou/papai-achou/main/midia/videos/<nome>.mp4` (use no Metricool);
   - `midia/posts/post_pedido-<AAAA-MM-DD>/resultado.json` → preços usados, links curtos e vídeos que NÃO saíram (produto fora do site).
3. Confira o resultado.json antes de programar. Vídeo já existente não é refeito (use `"refazer": true`).

Estilos: `moderno` (legendas editoriais: serifa itálica + sans, cotelê/quadriculado), `A` (tipografia cinética), `B` (objeto contínuo),
`C` (top 3 com contagem), `story` (1 achado, 8 s, área segura do Instagram, "TOQUE NO LINK").
Voz padrão (Kokoro pm_santa 1.12 tratada), trilha 120 BPM e preços SEMPRE do docs/ofertas.json na hora do render.
Cenas do Papai para "papai"/"papai_fecho": nomes dos arquivos em midia/cenas (sem .mp4) + segundo do quadro.
