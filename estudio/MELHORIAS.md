# Papai Achou: lista de melhorias por agente (aprovada pelo Bruno em 11/12/2026)

Fonte: auditoria de 11/12/2026 (48 itens). Cada agente lê ESTE arquivo a cada execução, faz os itens dele em ordem de prioridade e marca o status aqui (commit pequeno), trocando `[ ]` por `[x]` e anotando data e resultado curto ao lado.

Decisões do Bruno em 11/12:
- Vídeos: passar de 2 para **1 vídeo por dia bem feito, às 19h00** (Reel + TikTok). Os Stories continuam (10 achados + grupo).
- Liberado: trocar a bio do Instagram e do TikTok (texto do item 14 + link opapaiachou.com.br), fixar posts no Instagram.
- 13/12: os agentes trabalham SÓ com as contas do Papai Achou (site, @opapaiachou no Instagram e TikTok, grupo do WhatsApp, Telegram, afiliados e HubSpot). A divulgação em perfil pessoal foi descartada (item 45).
- 13/12: grupo com 3 horários (manhã 8h, almoço 12h, fim de tarde 18h); o bloco das 21h saiu e a fila dados/grupo.json é a única seleção de ofertas.
- 13/12: bebida alcoólica e lingerie liberadas no orgânico, com os cuidados de estudio/mg/PEDIDOS.md (bebida nunca em anúncio pago).
- 13/12: e-mail de contato único, provisório: opapaiachou_@outlook.com (até o Bruno criar a caixa contato@opapaiachou.com.br).
- Fazer uma versão melhorada do vídeo "Como o Papai escolhe um achado?" e fixar no Instagram (e no TikTok, se der).
- Regra geral: nada de gastar dinheiro, aceitar termos ou publicar em nome do Bruno fora do que está liberado acima.

Prioridades: P0 = antes do Natal (até 20/12) · P1 = semana seguinte · P2 = janeiro.

---

## Agente Site e SEO (novo, só GitHub, sem navegador)

- [x] P0 · 1. /natal.html com curadoria real: só presentes, seções por pessoa (pra mãe, pro pai, pra criança) e faixa (amigo secreto até R$ 50, até R$ 100, até R$ 200), contagem regressiva mantida. Aceite: 12 primeiros cards são presentes, nenhum suplemento na primeira tela. ✅ 11/12/2026: Natal só com presentes (sai suplemento, higiene, peça de PC, capinha, escola); filtros "Pra quem" (mãe, pai, criança) e faixa "Amigo secreto até R$ 50"; sem filtro, seções de 8 por pessoa + amigo secreto + "Mais presentes". Testado em 360/768/1280 sem rolagem horizontal.
- [x] P0 · 2. Linha de categorias sem cortar botão ("Presentes") e sem rolagem horizontal da página. Aceite: 360, 768 e 1280 px. ✅ 12/12/2026: os botões de categoria (e os de "Pra quem"/faixa do Natal) quebram linha; no celular ficam um pouco menores. Testado em início, Natal e marca: 0 botões cortados e nenhuma rolagem lateral em 360/768/1280 (antes "Presentes" cortava até em 1280).
- [x] P0 · 3. Cards: título em até 2 linhas com altura fixa, imagem object-fit contain em fundo neutro, selo de desconto menor fora da área do produto. ✅ 12/12/2026: título com 2 linhas e altura igual em todos os cards; foto inteira (contain) em fundo branco; loja e "Novo" numa faixa acima da foto; selo -XX% pequeno ao lado do preço. Comprar, compartilhar, cupom e GA4 intactos. estilo.css v12, app.js v17.
- [x] P0 · 4. Selo "✓ Checado em DD/MM" em todos os cards (campo data do ofertas.json); comparação entre lojas quando houver. ✅ 13/12/2026: todo card de oferta mostra a pílula "✓ Checado em DD/MM" (data do robô; substitui o antigo "achado em"); catálogo da página de marca fica sem selo (é preço da loja). "Na Magalu: R$ X" aparece sempre que o robô traz preco_mercado maior (hoje 27 cards), mesmo com preço "de". Só app.js (CSS junto). Testado em início, Natal e marca (Kabum) em 360/768/1280: 0 ofertas sem selo, nada vazando do card, sem rolagem lateral, Comprar em todos.
- [x] P0 · 5a. /privacidade.html (LGPD) no ar e link "Privacidade" no rodapé de todas as páginas. ✅ 13/12/2026: opapaiachou.com.br/privacidade.html, versão 1.1 (sem pendências), responsável Bruno Nascimento, contato provisório opapaiachou_@outlook.com.
- [x] P0 · 5b. /termos.html (links de afiliado, preços que mudam, quem vende é a loja) e link "Termos" no rodapé ao lado de "Privacidade". Contato: opapaiachou_@outlook.com (o mesmo da política). ✅ 15/12/2026: opapaiachou.com.br/termos.html, versão 1.0 (10 seções: afiliado sem custo extra, preço/estoque/cupom mudam, quem vende e entrega é a loja, curadoria, grupo, Google Analytics, contato opapaiachou_@outlook.com, responsável Bruno Nascimento), com H1, meta description, canonical e Open Graph. "Privacidade · Termos" no rodapé de início, Natal, Sobre, marca, privacidade, links, 404, postar e stories (texto da política intacto). Testado em 360/768/1280: sem rolagem lateral, sem erro de JS, Comprar intacto.
- [x] P0 · 9. H1 na página Sobre e hierarquia de headings revisada nas páginas. ✅ 16/12/2026: Sobre ganhou H1 "Sobre o Papai Achou" + linha da promessa (e o texto de preços agora cita o "✓ Checado em"); início, Natal e marca ganharam um H2 só para leitor de tela antes da grade, então fica H1 → H2 → H3 (cards) sem pular nível. Conferido em início, Natal, Sobre, marca, termos e privacidade: 1 H1 por página, 0 saltos. estilo.css v13.
- [x] P0 · 10. Meta description única por página (home, Natal, Sobre). ✅ 16/12/2026: início, Natal e Sobre já tinham descrições diferentes (conferido); a página de marca repetia a do início e ganhou a sua. Todas as páginas públicas agora têm descrição própria.
- [x] P0 · 11. Open Graph completo com imagem do mascote (home e /natal.html com prévia certa no WhatsApp). ✅ 17/12/2026: início, Natal e Sobre com OG completo (canonical, og:url, site_name, locale pt_BR, imagem do mascote 1200x630 com tipo, tamanho e alt, twitter:card grande); cada página com título e descrição próprios. Testado em 360/768/1280: 0 erros de JS, sem rolagem lateral, Comprar intacto. Pendente (opcional): prévia própria de Natal com o mascote de gorro: estudio/og_natal.py gera docs/img/compartilhar-natal.png (240 KB, testado), mas esta execução não consegue subir arquivo binário; quem tiver git push roda o script, sobe o PNG e troca compartilhar.png → compartilhar-natal.png nas 3 tags do natal.html. O WhatsApp guarda prévia antiga em cache por alguns dias.
- [x] P1 · 6. Carregamento progressivo (24 a 36 cards, resto ao rolar); busca e filtros no catálogo inteiro. ✅ 18/12/2026: início e Natal abrem com 24 cards no celular (36 em tela ≥ 900 px) e o resto entra sozinho ao rolar (+ botão "Ver mais achados/presentes (N restantes)" de reserva); no Natal sem filtro as seções seguem iguais e só "Mais presentes" vem em partes; marca segue 60 por vez, agora também ao rolar. Busca, filtros, faixa e ordem continuam no catálogo inteiro (contagem mostra o total). Evento GA4 novo ver_mais (pagina, metodo botao/rolagem). Só app.js. Testado em 360/768/1280: 0 erros de JS, sem rolagem lateral, Comprar em todos os cards, posição da tela não pula ao carregar.
- [ ] P1 · 7. Avaliações com padrão único (nota + contagem + loja); nada de "★5" sem contexto.
- [ ] P1 · 8. CTA do WhatsApp sem cobrir o botão "Comprar" em 360 px.
- [ ] P1 · 41. Eventos do GA4: clique_comprar (loja, categoria, preço), clique_whatsapp (posição), busca, filtro, compartilhar (manter clique_oferta).
- [ ] P1 · 33/35. Cupom por loja no card (docs/cupons.json) e comparação de preço entre lojas como padrão do card.
- [ ] P2 · 12. Página individual por achado (URL própria, foto, preço, por que o Papai escolheu, parecidos, OG por item).
- [ ] P2 · 13. Sitemap e dados estruturados Product/Offer nas páginas de achado.
- [ ] P2 · 19 (parte site). Código curto de cada achado visível no card, igual ao usado nas redes e no grupo.

## Agente Dados e medição (novo, semanal)

- [ ] P1 · 42. Painel semanal de 15 minutos: cliques por loja e categoria, entradas no grupo, seguidores ganhos, vídeo com mais views, o que saiu do catálogo. Arquivo estudio/dados/<AAAA-MM-DD>.md.
- [ ] P1 · 43. Testes A/B, um fator por vez: horário de postagem, capa com e sem preço, CTA site x grupo. Registrar hipótese, período e resultado.
- [ ] P2 · 44. Funil medido (visitante → clique na loja → entrada no grupo → venda por afiliado), primeiro a linha de base, sem meta inventada.
- [ ] P1 · 41 (conferência). Conferir no GA4 se os eventos novos do Agente Site chegam.

## Gerente de marketing (Instagram, TikTok, programação)

- [ ] P0 · 14/21. Bio do Instagram e do TikTok: "Achados conferidos por um pai 🔎 / Sem cilada: preço checado no histórico ✅ / Ofertas do dia no grupo 👇" + link opapaiachou.com.br (liberado pelo Bruno).
- [ ] P0 · 15. Fixar no Instagram: versão melhorada de "Como o Papai escolhe um achado?" + post de apresentação (liberado).
- [x] P0 · 26. 1 vídeo por dia às 19h00 (Reel + TikTok), no lugar de 2. ✅ 16/12/2026: retomado após 14 e 15/12 sem vídeo; R18 "amigo secreto até R$ 50" programado no IG (Business Suite) e no TikTok (Studio) às 19h00 com capa de texto grande; registro em estudio/agenda.json. Rotina diária segue no Gerente.
- [x] P0 · 20. Todo Story de oferta com legenda e adesivo de link (já é o padrão; não postar story mudo). ✅ 16/12/2026: 11 Stories programados no Business Suite, todos com adesivo de link (UTM do links.json) logo abaixo da seta "TOQUE NO LINK"; o editor aceita o adesivo ao programar (precisa arrastar o adesivo para baixo da seta).
- [ ] P1 · 16. Destaques: Como funciona, Natal, Até R$ 50, Grupo VIP, com capas no padrão da marca (Bruno cria os destaques pelo app se o Business Suite não permitir).
- [x] P1 · 18. Editorias fixas: achado do dia, confiança/cilada (a que mais performa), presente por pessoa/faixa de preço. ✅ 17/12/2026: rodízio em uso e registrado na agenda: 13/12 confiança/cilada, 16/12 faixa de preço (amigo secreto até R$ 50), 17/12 presente por pessoa (professora). Próximas pela fila: 18/12 R25 (achado do dia: tênis de marca pela metade), 19/12 R23, 21/12 R26 (Dica do Papai).
- [x] P1 · 23. Legenda do TikTok curta: gancho, 3 itens com preço, CTA do grupo, hashtags; lista longa no comentário fixado. ✅ 17/12/2026: virou padrão do Gerente (16 e 17/12 com legenda de 1 linha no TikTok Studio: gancho + 3 preços + /zap + #publi; a legenda longa só no IG; registrada em legenda_tiktok no estudio/agenda.json). O comentário fixado com a lista longa só dá depois de publicar (fica como pendência do dia seguinte).
- [x] P1 · 25. Séries fixas com o que performou: "Top 3 achados do dia" e confiança/cilada. ✅ 18/12/2026: série "Top 3" = todo vídeo das 19h no estilo C (contagem 3-2-1 + split com total/economia, como 16, 17 e 18/12); rodízio semanal das editorias: seg/qui confiança ou cilada, ter/sex achado do dia (Top 3 de marca/preço), qua/sáb presente por pessoa ou faixa de preço, dom receita da fila. O Analista compara views/salvamentos por editoria após 2 semanas. Aviso ao Diretor: fotos da Magalu/Netshoes (a-static.mlcdn.com.br) não baixam no estúdio (18/12, 2 renders perdidos); roteiro deve trazer produtos e reservas de outras lojas.
- [ ] P1 · 19 (parte redes). "Comenta PAPAI23 que eu mando o link" com o código do achado.
- [x] P2 · 48. Mesmo vídeo no IG e TikTok com capa e legenda nativas de cada rede. ✅ 23/12/2026: padrão em uso desde 22/12 (e de novo em 23/12, R22 mesa da ceia): capa capa_reel.py enviada nas duas redes (IG: Miniatura > Carregar imagem no Business Suite; TikTok: Editar capa > Carregar capa), legenda longa só no IG (de/por, link na bio, /zap, pergunta, #publi) e legenda curta de 1 linha no TikTok (gancho + 3 preços + /zap + #publi). Fica faltando só o comentário fixado com a lista longa no TikTok depois de publicar.

## Diretor de imagens

- [x] P0 · Roteiro da versão melhorada de "Como o Papai escolhe um achado?" (confiança: histórico de preço, loja confiável, sem cilada), 20 a 30 s, para fixar no perfil. ✅ 12/12/2026: estudio/roteiros/como-o-papai-escolhe-v2.md (estilo C, ~22 s, 3 achados com histórico REAL do robô: câmera KaBuM 279,90→119,90, mixer Arno loja oficial, teclado AOC com "de" de 21 dias), pedido JSON, legendas e nota prevista 10; novo estudio/pos_historico.py (gráfico do preço com freeze, mask reveal, typewriter e carimbo, testado). Vai ao ar 13/12 19h; falta o Gerente produzir e o Bruno fixar.
- [x] P0 · 17/22. Capa de Reel e TikTok com texto grande (produto + preço); nunca a mesma foto de gorro sem informação. ✅ 12/12/2026: estudio/capa_reel.py (Papai de uma cena + pílula do tema + produto + "de" riscado + preço gigante em limão, dentro do recorte 4:5 do perfil, paleta fixa), testado; todo roteiro passa a trazer o comando da capa (13/12: "SEM CILADA · Câmera de segurança · R$ 119,90").
- [x] P0 · 24. Gancho nos 3 primeiros segundos, falado e escrito ("presente de marca até R$ 100, sem cilada"). ✅ 12/12/2026: regra nos roteiros – a fala_gancho contém as palavras da tela (13/12: tela "SEM CILADA? / 3 FILTROS", voz "Como o Papai escolhe sem cilada? Três filtros!"); o erro de 11/12 (tela R$ 26,90?!, voz "até cinquenta") vira ponto 1 = 0 na nota. Conferir em cada render.
- [x] P0 (extra, 16/12) · Pós automático: os recursos dos roteiros (flash, zoom punch, shake, blur reveal, light leak, grain, split screen) nunca chegavam ao ar porque o pós era manual. ✅ 16/12/2026: estudio/pos_auto.py + gancho em estudio/posts.py: vídeo com "pos" no pedido ganha midia/videos/<nome>_pos.mp4 (cortes medidos, split opcional, validar_video OK; se falhar, o cru segue valendo). pos_split.py corrigido (o "por" do render atual ficava fora do recorte). Testado no 16-12_amigo_secreto_ate_50 (4,9 MB, OK); pedido de 16/12 e roteiro de 17/12 já trazem "pos". Falta: Gerente programar o _pos.
- [x] P0 (extra, 17/12) · Recurso novo de verdade no ar a cada vídeo: o pós só tinha flash/zoom/shake/blur/leak/grain/split. ✅ 17/12/2026: estudio/pos_minimo.py ganhou --spin (Spin transition de até 14° em 5 quadros, cantos violeta escuro + Motion blur tmix 3 quadros, os 2 inéditos no canal) e o pos_auto.py lê "pos": {"spin": true} (2º e 3º corte). Testado no render cru de 17/12 (validar_video OK). Pronúncia: Predator e Lite Flow na tabela (fonemas conferidos). Roteiro 18/12 (R25 tênis de marca) já pede spin + split com a economia.
- [x] P0 (extra, 18/12) · Recurso inédito a cada vídeo + gancho curto. ✅ 18/12/2026: estudio/pos_minimo.py ganhou --glitch (Glitch transition DENTRO da paleta: fantasmas limão #C6F432 e violeta #5B2EFF a ±22 px + 2 faixas deslizando, 5 quadros; o glitch RGB comum tem vermelho/ciano e sairia da paleta) e o pos_auto.py lê "pos": {"glitch": true} (1º corte). Testado no render cru de 18/12 (cor preservada, validar_video OK; corrigido um bug em que format=gray num ramo do split deixava o vídeo todo cinza). Roteiro 19/12 (R27 mais buscados de 2026, sem produto da Magalu) já pede glitch + spin + split e gancho falado de ~2,8 s (em 18/12 o plano do gancho durou 5,5 s).
- [x] P0 (extra, 19/12) · Troca de plano a cada ≤ 3 s também nos cartões (ponto 5 da nota, que faltava no 17 e no 18/12). ✅ 19/12/2026: "gancho": {"linhas": [...], "reenquadra": true} no pedido (estilo C) faz a foto do produto dar um punch-in de 14% em 0,25 s a 2,2 s de cada cartão, dentro do recorte da foto (rótulo, selo e preço parados): cartão de 4,5-5 s vira 2 planos. Só estudio/mg/motor.html (o gerar.py já repassa o "gancho" inteiro); sem a chave nada muda. Testado no motor (quadros 5,0 x 6,0 s, sem erro de JS). Pronúncia: Minecraft e body splash na tabela (fonemas conferidos). Histórico: sem git push de novo; registro de 19/12 em estudio/historico_edicao_pendente_19-12.json (mesmo formato dos de 12 a 18/12).
- [ ] P1 · 37/38/39. Identidade igual entre site, IG e TikTok; templates de capa, carrossel (com selo "checado") e story de oferta.
- [ ] P2 · 40. Vídeo de apresentação de 30 s com rosto e voz reais do Bruno (depende de o Bruno gravar).

## Textos e envios do grupo

- [x] P0 · 27. Mensagem de boas-vindas do grupo: horários das ofertas, como comprar pelo link, afiliado sem custo extra (Bruno fixa no grupo). ✅ 11/12/2026: texto em estudio/grupo/boas-vindas.md (horários, como comprar, código do achado, afiliado sem custo extra, site); falta o Bruno fixar no grupo.
- [x] P0 · 28. Horários fixos, 3 a 5 achados por envio (não 6), com o código do achado igual ao do site e das redes. ✅ 11/12/2026: envios em 3 horários (manhã, almoço, fim de tarde) com 3 a 5 achados, cada um com "Código: <curto>" e link opapaiachou.com.br/o/<curto>.
- [x] P1 · 30. Mesmo conteúdo pronto para o Telegram t.me/papaiachou. ✅ 11/12/2026: cada envio já sai com a versão para o Telegram (mesmos achados e texto).
- [ ] P2 · 29/31. Régua de lembrete (1, 3, 7 dias) e lista de transmissão/canal: depende do CRM na Brevo; só planejar.

## Analista de concorrência

- [x] P1 · 46. Mapear contas de achadinhos e de bairro/família para parceria de divulgação sem custo (lista com perfil, público, contato público). ✅ 12/12/2026: estudio/benchmark/parcerias.md com 5 contas família (10-22 mil, ER 2,4-4,5%) + 2 de achadinhos pequenos + 1 referência; contato público só DM/Linktree; ninguém contatado. Falta: contas de bairro (depende do Bruno).
- [x] P1 · 47. Pautas pesquisáveis ("presente de Natal até R$ 50", "amigo secreto sem errar") para a fila de replicação. ✅ 13/12/2026: estudio/benchmark/pautas_pesquisaveis.md com 10 frases exatas do autocompletar do Google (1º "presente de natal até 20 reais", 2º "até 50 reais"), cada uma ligada a uma receita e prazo; viraram R20 (até R$ 20), R21 (professora/equipe) e R22 (mesa da ceia). Sem volume em números (Trends não abre aqui).
- [x] P2 · 36. Calendário comercial pós-Natal (volta às aulas, Carnaval, Dia das Mães, Dia dos Pais, Black Friday) com páginas temáticas. ✅ 16/12/2026: estudio/benchmark/calendario_pos_natal.md com 15 datas (26/12/2026 a Natal 2027), início de postagem, frase de busca, editoria e página temática sugerida (/reveillon, /voltaasaulas, /carnaval, /maes, /pais...). Páginas não criadas: dependem do OK do Bruno.

## Fiscal de produtos

- [ ] P1 · 34. Revisão do catálogo nos posts: preço vencido, link quebrado, sem estoque → sai (já faz nos posts; registrar também no painel de Dados).

## Itens do Bruno

- [ ] 32. Amazon Associados (Mercado Livre: já tem cadastro desde 18/11; falta integrar ao site).
- ~~45. Divulgação em perfil pessoal~~ DESCARTADO em 13/12 (fora das contas do Papai Achou; rascunho apagado).
- [ ] 40. Gravar o vídeo de 30 s de apresentação (rosto e voz).
