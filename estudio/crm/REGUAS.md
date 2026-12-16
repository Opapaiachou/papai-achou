# Réguas de CRM — Papai Achou (v1, 16/12/2026)

Status: **rascunho.** Nada sai sem o Bruno aprovar o texto EXATO. HubSpot Free = sem automação: o agente monta o lote do dia e prepara; o envio é manual depois da aprovação.

Regras gerais (valem para todas):
- Só recebe quem tem `Consentimento ofertas = sim` e 18+.
- Descadastro em toda comunicação, respeitado na hora (registro guardado 5 anos — política v1.1).
- Achado só entra se estiver no site no dia (`docs/ofertas.json`); nunca bebida alcoólica nem lingerie em e-mail.
- Links no domínio próprio com UTM `utm_source=email&utm_medium=email&utm_campaign=<régua>_<etapa>`.
- Uma pessoa em uma régua por vez. Prioridade: Pós-compra > Clicou e não comprou > Boas-vindas > Newsletter > Sumido.
- Teste um fator por vez (ex.: só o assunto) e registre no relatório.

## 1. Boas-vindas (E1–E4)
| Item | Definição |
|---|---|
| Gatilho | Cadastro com consentimento (formulário, pop-up, bio, convite no grupo) |
| Dias | D0 (E1), D1 (E2), D3 (E3), D7 (E4) |
| Objetivo | Confiança + 1º clique + entrada no grupo/Telegram |
| Canal | E-mail (HubSpot) |
| Métrica | Abertura, clique por e-mail, % que clicou em algum achado até D7, entrada no grupo |
| Saída | Concluiu E4 → newsletter semanal. Clicou → régua 2 (após E4). Não abriu nenhum dos 4 → régua 4 |
| Textos | Documento do projeto `onboarding-email-papai-achou` (E1–E4); gerados por `robo/emails.py` |

## 2. Clicou e não comprou (PROPOSTA)
| Item | Definição |
|---|---|
| Gatilho | `Último clique` preenchido e sem `Última compra` depois do clique |
| Dias | D1, D3, D7 depois do clique |
| Objetivo | Converter o interesse em compra |
| Canal | E-mail; WhatsApp só individual, texto entregue ao Bruno, só com consentimento |
| Métrica | Clique → compra confirmada (comissão no painel) |
| Saída | Comprou → régua 3. Sem clique após D7 → newsletter |

- **D1 — Assunto:** Ainda pensando naquele achado?
  Texto: "Vi que você deu uma olhada em [categoria]. Conferi de novo hoje: o preço continua bom. Se ainda estiver na dúvida, separei mais 2 opções parecidas, todas checadas." Botão: Ver os achados parecidos.
- **D3 — Assunto:** O que eu olharia antes de comprar
  Texto: "3 coisas que eu confiro antes de indicar: nota da loja, histórico de preço e prazo de entrega. Os achados abaixo passaram nas 3." Botão: Ver achados conferidos.
- **D7 — Assunto:** Último aviso do Papai sobre [categoria]
  Texto: "Promoção boa não dura. Esses são os achados de [categoria] que ainda estão no ar hoje. Se não for o momento, tudo bem: na quinta chega a seleção da semana." Botão: Ver antes que acabe.

## 3. Pós-compra (PROPOSTA)
| Item | Definição |
|---|---|
| Gatilho | Compra confirmada: comissão no painel (Shopee, Awin, Magalu) ou informada pelo Bruno. Clique NÃO é compra |
| Dias | D1, D7, D30 depois da compra |
| Objetivo | Confiança, indicação e recompra |
| Canal | E-mail |
| Métrica | Recompra em 30/60 dias, indicações, respostas |
| Saída | Recomprou → etapa Voltou e reinicia D1. Após D30 → newsletter (candidato à lista VIP com 2+ compras) |

- **D1 — Assunto:** Boa escolha! Uma dica pra aproveitar melhor
  Texto: "Obrigado por comprar por um achado do Papai. Guarde o comprovante da loja e acompanhe a entrega pelo app dela. Qualquer problema, a garantia é da loja."
- **D7 — Assunto:** Chegou tudo certo?
  Texto: "Me conta como foi (responde com uma palavra: amei, ok ou ruim). Sua resposta ajuda a decidir o que eu continuo indicando." + 2 achados que combinam.
- **D30 — Assunto:** Separei achados pensando em você
  Texto: "Faz um mês da sua compra. Separei achados de [categoria favorita] na sua faixa de preço. E se conhece alguém que gosta de achado, o grupo é aberto." Botão: Ver achados.

## 4. Sumido / reativação (PROPOSTA)
| Item | Definição |
|---|---|
| Gatilho | Sem abertura nem clique em 30 dias (ou nenhum dos E1–E4 aberto) |
| Dias | Tentativa 1 (D0) e tentativa 2 (D7) |
| Objetivo | Reativar ou limpar a base |
| Canal | E-mail |
| Métrica | % reativados (abriu/clicou) |
| Saída | Reativou → newsletter. Sem resposta após a 2ª → Segmento = Sumido, lista Sumidos, sai de todas as réguas |

- **T1 — Assunto:** Ainda quer receber os achados do Papai?
  Texto: "Faz um tempo que você não abre meus e-mails. Tudo bem! Se ainda quiser receber só desconto conferido, é só clicar abaixo. Se não, o descadastro está aqui embaixo, sem drama." Botão: Quero continuar.
- **T2 — Assunto:** Vou parar de te mandar e-mail
  Texto: "Pra não lotar sua caixa, esse é o último e-mail por enquanto. Se quiser voltar, clica abaixo e eu te mando a seleção da semana." Botão: Quero voltar.

## Segmentação (regra proposta)
| Pra quem compra / comportamento | Segmento |
|---|---|
| Presente (para outra pessoa) | Presente |
| Filho(s) / criança | Mães e pais |
| Categoria favorita = Casa e cozinha e compra para si/família | Casa |
| Faixa de preço baixa ou só clica em desconto alto | Só promoção |
| 2+ compras confirmadas | VIP |
| Sem abertura/clique após a 2ª reativação | Sumido |

## Canal de entrada — divergência
O campo no HubSpot tem: Instagram, TikTok, Site, Grupo WhatsApp, Telegram, Indicação. O método pede: popup, bio, grupo, formulario. Proposta: manter as opções atuais e preencher via campo oculto com a UTM do link (bio → Instagram; pop-up/formulário → Site). Aguardando aprovação.
