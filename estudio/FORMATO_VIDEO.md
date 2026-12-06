# Formato obrigatório dos vídeos (TRAVA desde 06/12/2026 – leitura obrigatória para todos os agentes)

Em 06/12 vídeos saíram fora do tamanho padrão das plataformas: o gerador por pedido (`estudio/mg/gerar.py`) gravava em 720x1280, com cor yuvj420p, 1,1 Mbps, e alguns textos passavam da borda (ex.: pílula "PARECE CARO", "pra quem ama café, parece de", "restaurante"). Isso foi corrigido no estúdio e agora é regra:

## Padrão de todo vídeo de Reels, Stories e TikTok
- **1080 x 1920 px (9:16)**, pixel quadrado (SAR 1:1), sem rotação nos metadados
- H.264 (perfil high), **yuv420p** em faixa TV (nunca yuvj420p), **30 fps**, ~6 Mbps
- Áudio AAC 44,1 kHz estéreo
- Reels/TikTok: 5 a 90 s (ideal 15 a 30 s). Story: 3 a 60 s (padrão 8 a 9 s)
- Arquivo até 100 MB

## Área segura (texto e preço)
- Nenhum texto a menos de 60 px da borda lateral (o estúdio encolhe o texto sozinho).
- Nada importante nos 250 px de baixo nem nos 120 px do lado direito (botões e legenda do Instagram/TikTok cobrem).
- Story: topo ~180 px e rodapé ~220 px livres.

## Como garantir
1. O gerador já grava neste padrão e roda `estudio/validar_video.py` em cada vídeo. Fora do padrão = o vídeo é apagado e volta com `"ok": false` e o motivo no `resultado.json`.
2. **Só programe vídeo com `"ok": true` e `"formato": "1080x1920 9:16 H.264 30fps"` no resultado.json.**
3. Vídeo de outra origem (lote3, Flow, Canva, Runway): rode `python estudio/validar_video.py <arquivo.mp4>` e só siga com "OK".
4. Vídeos antigos em 720x1280 (os do gerador até 06/12, ex.: `07-12_*`, `06-12_*_v2/_v3/_v4`, `story_*_0X-12`) **não podem ser publicados**: peça novo render com nome novo (ex.: sufixo `_1080`).
5. Produto que saiu do site ou foto que não baixou: o vídeo não sai (regra antiga, continua valendo).
