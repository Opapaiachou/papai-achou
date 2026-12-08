# Nota de qualidade dos vídeos do Papai Achou (régua fixa desde 08/12)

Pedido do Bruno (08/12): **sair da faixa 4–6 e publicar só campanhas nota 8 e 9, com análise para chegar ao 10.**
A nota deixa de ser impressão: são **10 critérios de 1 ponto**. Cada ponto só conta se der para provar no vídeo
(quadro, segundo ou arquivo). O Diretor de imagens dá a nota antes de liberar e de novo 48 h depois, com as métricas.

## Travas (qualquer uma = nota 0, não publica)
Outra voz que não a padrão (Kokoro `pm_santa` 1.12) · vídeo fora de 1080x1920 · produto fora do `docs/ofertas.json` ·
preço da tela diferente do site · carrossel sem o padrão aprovado · texto sobre o rosto · cor fora da paleta em texto/fundo.

## Os 10 pontos
| # | Critério | Vale 1 ponto quando… | Como conferir |
|---|---|---|---|
| 1 | **Gancho** | em até 1,5 s aparece número, preço ou pergunta, com UMA palavra-destaque em limão | quadro de 1,5 s |
| 2 | **Papai em movimento** | o Papai realista se mexe no gancho (cena, não foto parada) e o gesto é diferente do vídeo anterior | quadros 0,0 e 1,4 s diferentes |
| 3 | **Preço certo e claro** | só o "por" é grande (limão); o "de" é pequeno e riscado; o preço entra junto com a fala | quadro do preço + `linha.json` |
| 4 | **Narração** | voz padrão; marcas na pronúncia brasileira (`estudio/mg/pronuncia.py`: Nike = "Náiqui"); preço falado = preço da tela, com centavos | ouvir 1 vez inteiro |
| 5 | **Ritmo** | 15 a 30 s; algo muda na tela a cada 1,5–3 s; fecho de no máximo 4 s | `ffprobe` + folha de quadros |
| 6 | **Edição** | ≥ 2 transições do cardápio + 1 animação de texto principal + 1 de apoio + 2 a 4 efeitos, e ≥ 1 recurso que o histórico ainda não tinha | `historico_edicao.json` |
| 7 | **Área segura** | nada cortado ou saindo da tela; margem de 60 px; nada nos 250 px de baixo | folha de quadros |
| 8 | **Produtos** | 3 a 5 produtos no site, desconto ≥ 30% (ou ≥ 15% abaixo de outra loja na Dica), fotos sem criança de frente, cobrindo a família toda | `ofertas.json` + fotos |
| 9 | **Chamada** | fecho com o Papai + "Link na bio" + **GRUPO NO WHATSAPP /zap** + @opapaiachou; legenda no padrão (site, grupo, pergunta, #publi) e um motivo para SALVAR | quadro final + legenda |
| 10 | **Estratégia** | segue a receita da fila ou um formato vencedor E tem um motivo para ver até o fim (contagem até o nº 1, revelação, comparação) | roteiro + receita |

**Faixas:** 10 = tudo provado · **8–9 = padrão para publicar** · 7 = publica só se não houver outro e com o ponto que faltou anotado · ≤ 6 = volta para correção.
Depois de 48 h, a nota final soma o desempenho: acima da média dos últimos 5 em views **e** com salvamento/compartilhamento = mantém; abaixo nos dois = −1 e o motivo vai para o histórico.

## Por que os vídeos ficavam em 4–6 (e o que já foi corrigido no gerador em 08/12)
| Ponto perdido | Causa | Correção |
|---|---|---|
| 3 Preço | a rolagem mostrava o preço ANTIGO grande em limão antes do "por" | `motor.html`: o "por" entra com bounce na hora da fala; o "de" só aparece pequeno e riscado |
| 4 Narração | Kokoro lia marcas em inglês como português ("Nike" = "níque"); preço falado arredondado (R$ 49,99 virava "cinquenta reais") | `pronuncia.py` (tabela de marcas, conferida pelos fonemas) e preço falado com centavos; o "de" saiu da fala (fica só na tela) para encurtar cada cartão |
| 2 Papai | o gerador usava UMA foto parada da cena | o gancho dos estilos A/B/C usa 3 s da cena a 30 fps (o Papai se mexe) |
| 6/10 Contagem | no estilo C o número gigante usava o `rotulo`; com rótulo em texto ("PRA QUEM COZINHA") o 3-2-1 sumia | a contagem é sempre 3-2-1; o rótulo vai na pílula do topo |
| 7 Área segura | pílula "#RÓTULO LOJA" centrada a 150 px saía pela borda esquerda | pílula alinhada à margem segura e reduzida se não couber |
| 9 Chamada | fecho com o mascote parado ~6 s e sem o grupo | fecho com a foto do Papai, site, GRUPO NO WHATSAPP /zap e @opapaiachou (estilos A/B/C e moderno) |
| 1 Gancho | 2ª linha do gancho do estilo C em branco pequeno ("R$ 60") | a linha com número/pergunta sai em limão, maior (palavra-destaque) |

## O que ainda depende do pedido e do pós (para passar de 8 para 9–10)
- **Falas curtas:** `fala_gancho` até 8 palavras, `nome_fala` até 3 palavras, `fala_fecho` até 8 palavras ("Salva e entra no grupo do Papai!"). Cada palavra a mais alonga o plano.
- **Recursos do cardápio** que o gerador não faz (seamless, split screen, freeze, spin, calendário, contagem 12.12): ficam no pós em ffmpeg, com os comandos do roteiro do dia. Sem eles, o ponto 6 não vem.
- **Cena nova no Flow** por vídeo (gesto diferente). Com cena repetida, o ponto 2 vale só se o vídeo anterior usou outra.
- **Marca nova falada errado?** Acrescente em `PRONUNCIA` (`estudio/mg/pronuncia.py`) e confira os fonemas: `python estudio/mg/pronuncia.py "frase com a marca"`.

## Como registrar
No `historico_edicao.json`, cada vídeo ganha `"nota"` e `"pontos": {"1":1,"2":0,...}` com uma linha de motivo para cada ponto 0.
