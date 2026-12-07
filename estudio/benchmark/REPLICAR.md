# Replicar o que mais engaja nos concorrentes (método fixo desde 07/12)

Objetivo: achar, todo dia, o que está dando MAIS engajamento nos concorrentes (posts orgânicos no Instagram e TikTok, anúncios no Meta e no Google, ofertas mais votadas) e transformar em **receitas** prontas para o modelo do Papai Achou. Cada receita é testada, medida e, se vencer, vira padrão.

Quem faz o quê:
- **Analista de concorrência** (8h17): coleta, pontua, escreve as receitas na fila `estudio/benchmark/fila_replicar.json` e mede as que já foram ao ar.
- **Gerente de marketing** (21h14): todo dia produz **1 vídeo de receita da fila** (status `testar`) + 1 vídeo do melhor formato atual (controle). Marca a receita como `em_teste` com a data e o nome do vídeo.
- **Diretor de imagens** (10h23): usa a receita no roteiro (decupagem, gancho, texto na tela) dentro da marca.
- **Gestor de campanhas**: usa as receitas do tipo `anuncio_google` / `anuncio_meta` para reescrever títulos, descrições e públicos (sem gastar mais).

## 1. Onde olhar (só fontes públicas)
| Fonte | O que pegar | Sinal de que funciona |
|---|---|---|
| Instagram dos concorrentes (perfil > Reels) | os 3 Reels com mais views/curtidas dos últimos 14 dias | views muito acima da média do próprio perfil |
| TikTok dos concorrentes e busca "achadinhos" | vídeos com mais views/curtidas na semana | views acima de 10x os seguidores |
| TikTok Creative Center (ads.tiktok.com/business/creativecenter) | Top Ads e hashtags/músicas em alta no Brasil, categoria e-commerce | ranking da própria ferramenta |
| Biblioteca de Anúncios da Meta (facebook.com/ads/library, país Brasil) | anúncios de lojas de achadinhos/varejo com texto, formato e chamada | anúncio ativo há 14 dias ou mais = está dando retorno |
| Central de Transparência de Anúncios do Google (adstransparency.google.com) | títulos e descrições de anúncios de presentes/ofertas de Natal | anúncio rodando há semanas, várias variações |
| Promobit / Pelando | ofertas mais votadas e comentadas do dia | produto e faixa de preço que o público quer agora |

Não copie texto, imagem, música com direito, nem marca de ninguém. Pegue só o **padrão** (tipo de gancho, estrutura, ritmo, chamada, faixa de preço, tema).

## 2. Pontuação de engajamento (para escolher o que replicar)
- Orgânico: `ER = (curtidas + 2×comentários + 3×compartilhamentos/salvos) ÷ seguidores`. Use views quando não houver seguidores.
- Compare com a média do próprio perfil: **replicar só o que tiver 3x ou mais a média dele** (é o "fora da curva").
- Anúncio: dias ativo + número de variações do mesmo anúncio (anunciante não mantém o que não vende).
- Anote sempre o link e os números como evidência.

## 3. Como transformar em receita (desconstruir)
Para cada achado: tipo de gancho (pergunta, número, preço, polêmica, "POV", lista, comparação, erro comum), estrutura (segundos de cada parte), texto na tela, duração, chamada (comentar, salvar, compartilhar, link, grupo), formato (Reels, carrossel, Story, anúncio de pesquisa), tema e faixa de preço.

## 4. Adaptar ao Papai Achou (obrigatório)
- Família toda; o Papai realista (gorro em dezembro); voz padrão Papai Noel; paleta fixa; formato 1080x1920 (`estudio/FORMATO_VIDEO.md`).
- Escolher o estilo do estúdio que mais se aproxima: `C` (top/contagem), `A` (tipografia cinética), `B` (objeto contínuo), `moderno` (editorial), `story`, carrossel padrão, ou **Dica do Papai** (o Papai ensinando).
- Produtos reais do `docs/ofertas.json`, com foto, no tema e faixa de preço da receita.
- Deixar um **pedido-modelo** pronto (bloco JSON no formato de `estudio/mg/gerar.py`) para o Gerente só trocar a data.
- Sempre `#publi`, "preços podem mudar", rótulo de IA.

## 5. Medir e decidir (48 h depois de ir ao ar)
Métricas no Metricool (ou no Instagram/TikTok): views, pulo nos 3 s, salvamentos, compartilhamentos, comentários, e cliques em /zap e no site (GA4, UTM do vídeo).
- **Venceu**: superou a média dos últimos 5 vídeos em views E (salvos+compart.) → status `vencedor`, entra na seção "Formatos vencedores" abaixo e passa a ser usada toda semana.
- **Empate**: repetir 1 vez com outro tema.
- **Perdeu 2 vezes**: status `descartado` (com o motivo).

## Formatos vencedores (atualizado pelo Analista)
| Receita | Desde | Resultado | Usar |
|---|---|---|---|
| Top 3 em contagem (estilo C) | 05/12 | 65 views, 2,4x o 2º melhor, único salvamento | 1 vídeo por dia |
| Dica do Papai (o Papai ensinando) | 05/12 | 4 a 10x mais views que lista de produto | 1 vídeo por dia |
