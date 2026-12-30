(function () {
  var CATEGORIAS = ["Todos", "Fitness", "Casa e cozinha", "Escola", "Crianças", "Moda", "Maquiagem e beleza", "Tecnologia útil", "Gamer", "Presentes"];
  var pagina = document.body.getAttribute("data-pagina");
  var cfg = window.PAPAI_ACHOU || {};
  var estado = { ofertas: [], categoria: "Todos", busca: "", ordem: "melhores", teto: 0, pessoa: "todos" };
  // Faixa de preço pelo link (?de=30&ate=60), usada pelas listas "Escala de valor" do grupo do WhatsApp.
  var paramsFaixa = new URLSearchParams(location.search);
  estado.piso = Number(paramsFaixa.get("de")) || 0;
  if (Number(paramsFaixa.get("ate"))) estado.teto = Number(paramsFaixa.get("ate"));
  estado.faixaLink = !!(estado.piso || Number(paramsFaixa.get("ate")));

  // ---------- Medição (Google Analytics 4) ----------
  // Liga sozinho quando o config.js tiver o código ga4 ("G-..."). Sem código, nada é enviado.
  // As campanhas são lidas dos parâmetros utm_ do link (ex.: ?utm_source=instagram&utm_medium=bio).
  if (/^G-[A-Z0-9]+$/.test(cfg.ga4 || "")) {
    var tag = document.createElement("script");
    tag.async = true; tag.src = "https://www.googletagmanager.com/gtag/js?id=" + cfg.ga4;
    document.head.appendChild(tag);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", cfg.ga4);
  }
  function medir(evento, dados) {
    try { if (window.gtag) window.gtag("event", evento, dados || {}); } catch (e) {}
  }

  // Links das redes (vêm do config.js)
  document.querySelectorAll("[data-link]").forEach(function (a) {
    var url = cfg[a.getAttribute("data-link")];
    if (url && url !== "#") { a.href = url; a.target = "_blank"; a.rel = "noopener"; }
    a.addEventListener("click", function () { medir("clique_rede", { rede: a.getAttribute("data-link"), pagina: pagina }); });
  });
  // Faixas de campanha aparecem e somem sozinhas pela data (horário de Brasília).
  var hoje = new Date(Date.now() - 3 * 36e5).toISOString().slice(0, 10);
  document.querySelectorAll("[data-ate],[data-de]").forEach(function (el) {
    var ate = el.getAttribute("data-ate"), de = el.getAttribute("data-de");
    if ((ate && hoje > ate) || (de && hoje < de)) el.remove();
  });
  var ano = document.getElementById("ano");
  if (ano) ano.textContent = new Date().getFullYear();

  if (pagina === "black-friday") iniciarContagem();
  if (pagina === "natal") iniciarContagem(cfg.natal || "2026-12-25T00:00:00-03:00", "É Natal!", "Feliz Natal");
  if (pagina !== "inicio" && pagina !== "black-friday" && pagina !== "natal" && pagina !== "marca") return;
  // Estilo do menu "Marca" e da página de marca.
  var estiloMarca = document.createElement("style");
  estiloMarca.textContent = ".linha-ordem{display:flex;flex-wrap:wrap;align-items:center;gap:10px 20px}.linha-ordem select{max-width:100%}" +
    ".divisoria-marca{grid-column:1/-1;list-style:none;padding:18px 4px 4px;border-top:2px dashed var(--borda)}" +
    ".divisoria-marca h2{font-family:Outfit,sans-serif;font-size:22px;margin:0 0 4px;color:var(--violeta-escuro)}" +
    ".divisoria-marca p{margin:0;color:var(--cinza);font-size:15px}.heroi-marca{padding:28px 0 8px}.heroi-marca h1{margin:0}.heroi-marca a{font-weight:600}.ver-mais{border-top:0;text-align:center;padding:8px 0 24px}" +
    // Item 4: selo "✓ Checado em DD/MM" e comparação entre lojas.
    ".detalhes{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;margin:0}" +
    ".checado{display:inline-block;background:var(--lilas);color:var(--violeta);border:1px solid var(--borda);font-weight:700;font-size:12px;line-height:1.4;padding:2px 8px;border-radius:999px;white-space:nowrap}" +
    ".comparacao{margin:0;font-size:13px;color:var(--cinza)}" +
    ".avaliacao{margin:0;font-size:13px;color:var(--cinza)}" +
    "@media (max-width:640px){.checado{font-size:11px;padding:1px 6px}.comparacao{font-size:12px}.avaliacao{font-size:12px}}";
  document.head.appendChild(estiloMarca);
  // Página de marca (marca.html?m=Nike): ofertas da marca primeiro + catálogo completo com preço cheio (ramo "catalogo").
  var marcaAtual = pagina === "marca" ? (new URLSearchParams(location.search).get("m") || "") : "";
  if (pagina === "marca") {
    if (!marcaAtual) { location.replace("index.html"); return; }
    document.title = marcaAtual + " | Papai Achou";
    var tituloMarca = document.getElementById("titulo-marca");
    if (tituloMarca) tituloMarca.textContent = marcaAtual;
  }

  var grade = document.getElementById("grade");
  var contagem = document.getElementById("contagem");
  var chips = document.getElementById("chips");
  var busca = document.getElementById("busca");

  function semAcento(t) { return (t || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase(); }
  function moeda(v) { return Number(v).toLocaleString("pt-BR", { style: "currency", currency: "BRL" }); }
  function dataCurta(iso) {
    var d = new Date(/^\d{4}-\d{2}-\d{2}$/.test(iso) ? iso + "T12:00:00" : iso);
    return isNaN(d) ? "" : d.toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit" });
  }

  function lerCSV(texto) {
    var linhas = [], linha = [], campo = "", aspas = false;
    for (var i = 0; i < texto.length; i++) {
      var c = texto[i];
      if (aspas) {
        if (c === '"' && texto[i + 1] === '"') { campo += '"'; i++; }
        else if (c === '"') aspas = false;
        else campo += c;
      } else if (c === '"') aspas = true;
      else if (c === ",") { linha.push(campo); campo = ""; }
      else if (c === "\n" || c === "\r") {
        if (c === "\r" && texto[i + 1] === "\n") i++;
        linha.push(campo); linhas.push(linha); linha = []; campo = "";
      } else campo += c;
    }
    if (campo || linha.length) { linha.push(campo); linhas.push(linha); }
    var cab = linhas.shift() || [];
    return linhas.filter(function (l) { return l.join("").trim(); }).map(function (l) {
      var o = {}; cab.forEach(function (k, j) { o[k.trim()] = (l[j] || "").trim(); }); return o;
    });
  }

  function manualParaOferta(m) {
    var preco = parseFloat((m.preco || "").replace(",", "."));
    var antigo = parseFloat((m.preco_antigo || "").replace(",", "."));
    if (!m.nome || !m.link || !preco) return null;
    return {
      chave: "manual-" + m.link, nome: m.nome, preco: preco,
      preco_antigo: antigo || null,
      desconto: antigo > preco ? Math.round((1 - preco / antigo) * 100) : 0,
      categoria: m.categoria || "Presentes", plataforma: m.loja || "Loja",
      loja: "", foto: m.foto || "", link: m.link, data: m.data || ""
    };
  }

  function carregar(url, tipo) {
    return fetch(url, { cache: "no-store" }).then(function (r) {
      if (!r.ok) return tipo === "json" ? [] : "";
      return tipo === "json" ? r.json() : r.text();
    }).catch(function () { return tipo === "json" ? [] : ""; });
  }

  // Cupons das marcas (docs/cupons.json): o código aparece na descrição do produto a que se refere.
  // Some sozinho depois da data de validade. Ao tocar em Comprar, o cupom também é copiado.
  var GENERICAS = /^(off|produtos?|selecionad[oa]s?|campanha|participantes|marca|maga|na|no|nos|nas|em|da|de|do|dos|das|com|e|a|o|r|para|lista|leve|pague)$/;
  var cupons = [];
  function palavras(t) { return semAcento(t).replace(/[^a-z0-9 ]/g, " ").split(/\s+/).filter(function (w) { return w.length > 1 && !/^\d+$/.test(w) && !GENERICAS.test(w); }); }
  function cupomDo(o) {
    var nome = " " + palavras(o.nome).join(" ") + " ";
    for (var i = 0; i < cupons.length; i++) {
      var c = cupons[i];
      if (c.marca !== o.plataforma) continue;
      var achou = c.palavras.filter(function (w) { return nome.indexOf(" " + w + " ") >= 0; }).length;
      // Se o cupom cita um modelo (ex.: L4360, DDR4), o produto precisa ter esse modelo no nome.
      var modelos = c.palavras.filter(function (w) { return /\d/.test(w) && /[a-z]/.test(w) && !/^\d+(v|gb|tb|mhz|hz|cm|mm|ml|w)$/.test(w); });
      var temModelo = !modelos.length || modelos.some(function (w) { return nome.indexOf(" " + w + " ") >= 0; });
      if (achou && temModelo && achou >= Math.min(3, c.palavras.length)) return c;
    }
    return null;
  }
  var pedidoCupons = carregar("cupons.json", "json").then(function (lista) {
    var hoje = new Date().toISOString().slice(0, 10);
    cupons = (lista || []).filter(function (c) { return c.cupom && (!c.ate || c.ate >= hoje); })
      .map(function (c) { c.palavras = palavras(c.titulo.replace(/^.*?\b(OFF|off)\b/, "")); return c; })
      .filter(function (c) { return c.palavras.length; });
  });

  // Catálogo completo das marcas (todos os produtos da Awin): o robô publica no ramo "catalogo" do GitHub,
  // um índice leve + arquivos de até 2.000 produtos por marca. Só a página da marca baixa os produtos.
  var DADOS = "https://raw.githubusercontent.com/Opapaiachou/papai-achou/main/dados/";
  var CATALOGO = "https://raw.githubusercontent.com/Opapaiachou/papai-achou/catalogo/marcas/";
  function carregarCatalogo(indice) {
    var info = pagina === "marca" && indice && indice.marcas && indice.marcas[marcaAtual];
    if (!info) return Promise.resolve([]);
    var pedidos = [];
    for (var n = 1; n <= info.partes; n++) pedidos.push(carregar(CATALOGO + encodeURIComponent(info.slug) + "/" + n + ".json", "json"));
    return Promise.all(pedidos).then(function (partes) {
      var itens = [];
      partes.forEach(function (lista) {
        (lista || []).forEach(function (l) {
          itens.push({ chave: l[0], nome: l[1], preco: l[2], preco_antigo: l[3], desconto: l[4], categoria: l[5],
            foto: l[6], link: l[7], plataforma: marcaAtual, data: indice.atualizado, catalogo: true });
        });
      });
      return itens;
    });
  }
  var pedidoIndice = carregar(CATALOGO + "indice.json", "json");
  Promise.all([carregar("ofertas.json", "json"), carregar("manuais.csv", "texto"), pedidoCupons,
    pedidoIndice.then(carregarCatalogo),
    carregar(DADOS + "marcas-lista.json", "json"), pedidoIndice]).then(function (res) {
    var manuais = lerCSV(res[1] || "").map(manualParaOferta).filter(Boolean);
    estado.ofertas = (res[0] || []).concat(manuais);
    montarMenuMarcas((res[4] || []).concat(Object.keys((res[5] && res[5].marcas) || {})));
    // "Novo" vale pela rodada mais recente do site inteiro (calculado antes de filtrar a marca).
    estado.maisRecente = estado.ofertas.reduce(function (m, o) { var t = new Date(o.data || 0).getTime(); return t > m ? t : m; }, 0);
    if (pagina === "marca") {
      estado.ofertas = estado.ofertas.filter(function (o) { return (o.plataforma || "Shopee") === marcaAtual; });
      var jaTem = {};
      estado.ofertas.forEach(function (o) { jaTem[o.chave] = true; });
      // Catálogo: entra o que não está nas ofertas. Fica marcado para não ganhar "Novo" nem passar à frente das ofertas.
      (res[3] || []).forEach(function (o) { if (!jaTem[o.chave]) estado.ofertas.push(o); });
      if (estado.ofertas.some(function (o) { return o.categoria === "Outros"; })) CATEGORIAS.push("Outros");
    }
    // Produtos gamer (Kabum e outras lojas) ficam na categoria Gamer, mesmo os que já estavam no site.
    var gamer = /\b(gamer|gaming|headset|xbox|playstation|ps4|ps5|nintendo|dualsense|joystick|console|controle sem fio|placa de v[ií]deo|rtx|radeon|geforce|ddr4|ddr5|mem[oó]ria ram|ssd|nvme|water ?cooler|mousepad|teclado mec[aâ]nico|cadeira gamer|hyperx|redragon|razer)\b/i;
    estado.ofertas.forEach(function (o) { if (gamer.test(o.nome || "")) o.categoria = "Gamer"; });
    // Marcas da Awin com desconto acima de 70% costumam ter "preço de" inflado: não aparecem.
    estado.ofertas = estado.ofertas.filter(function (o) { return !(/awin1\.com/.test(o.link || "") && (o.desconto || 0) > 70); });
    // Página de campanha (tema.js): só os achados do tema.
    if (window.PAPAI_TEMA) estado.ofertas = estado.ofertas.filter(window.PAPAI_TEMA.filtro);
    // Natal: só o que serve de presente, e cada presente ganha "pra quem" (mãe, pai, criança).
    if (pagina === "natal") {
      estado.ofertas = estado.ofertas.filter(ehPresente);
      estado.ofertas.forEach(function (o) { o.pessoa = pessoaDo(o); });
    }
    // Achado aberto por um link compartilhado (?achado=...): vai para o topo, em destaque.
    var pedido = new URLSearchParams(location.search).get("achado");
    if (pedido) {
      estado.destaque = estado.ofertas.filter(function (o) { return idDo(o) === pedido; })[0] || null;
      estado.destaquePerdido = !estado.destaque;
      medir("abriu_compartilhado", { encontrado: !!estado.destaque });
    }
    if (pagina === "black-friday") estado.ofertas.sort(function (a, b) { return (b.desconto || 0) - (a.desconto || 0); });
    else estado.ofertas.sort(function (a, b) { return (b.data || "").localeCompare(a.data || ""); });
    montarChips();
    montarFaixasPreco();
    desenhar();
  });

  // ---------- Natal com curadoria ----------
  // Fora do Natal: suplemento, higiene, peça de PC, capinha, material escolar, utilidade sem cara de presente.
  var NAO_PRESENTE = /\b(whey|creatina|suplement\w*|vitamina\w*|col[aá]geno|termog\w*|pr[eé]-treino|prote[ií]na|pasta de amendoim|desodorante|antitranspirante|sabonete|shampoo|condicionador|tonalizante|matizador|esfoliante|limpeza facial|corretivo|cinta modeladora|calcinha|capa|capinha|case|pel[ií]cula|cabo|carregador|fonte|gabinete|placa m[aã]e|placa de v[ií]deo|cooler|parafusos?|suporte|base para teclado|mousepad|caderno|marca texto|frascos|tubos|recipiente|potes?|mop|term[oô]metro|assadeira|ampolas|tampa protetora|fibra de prote[ií]na|meia p[eé]rola|c[aâ]mera de seguran[cç]a|webcam|ferro a (seco|vapor)|body tule|advento 2025|teclado (multim[ií]dia|slim))\b/i;
  function ehPresente(o) {
    if (o.categoria === "Escola") return false;  // volta às aulas é outra página
    return !NAO_PRESENTE.test(o.nome || "");
  }
  var PESSOAS = [["todos", "Todos"], ["mae", "Pra mãe"], ["pai", "Pro pai"], ["crianca", "Pra criança"]];
  var TITULOS = { mae: "🎁 Pra mãe", pai: "🎁 Pro pai", crianca: "🧸 Pra criança", amigo: "🤫 Amigo secreto até R$ 50", mais: "🎄 Mais presentes" };
  function pessoaDo(o) {
    var n = o.nome || "";
    if (o.categoria === "Crianças" || /\b(infantil|kids|crian[cç]as?|brinquedos?|bonecas?|barbie|lego|duplo|carrinhos?|pel[uú]cia|quebra-cabe[cç]a|menin[oa]s?|montessori)\b/i.test(n) || /beb[eê]/i.test(n)) return "crianca";
    if (/\b(feminin[oa]s?|mulher|namorada|amiga)\b/i.test(n)) return "mae";
    if (/\b(masculin[oa]s?|homem|men)\b/i.test(n)) return "pai";
    if (/\b(colar|brincos?|pulseira|vestido|saia|blusa|cropped|bolsa|legging|meia-cal[cç]a|chapinha|prancha|secador|paleta|sombras?|blush|batom|lip|labial|gloss|esmalte|perfume|massageador|velas?|air ?fryer|fritadeira|panelas?|cafeteira|liquidificador|mixer|ta[cç]as|copos)\b/i.test(n) || o.categoria === "Maquiagem e beleza") return "mae";
    if (/\b(churrasco|vinho|cerveja|stanley|rel[oó]gio|carteira|automotiv\w*|chuteira|futebol|corinthians|barcelona|bucks|headset|mouse|teclado|controle|dualsense|joystick|jogo|game|console|smartwatch|fone|caixa de som|echo dot|fire tv|power bank|projetor|bermuda)\b/i.test(n) || o.categoria === "Gamer" || o.categoria === "Tecnologia útil") return "pai";
    return "";
  }
  // Rola até as ferramentas e aplica "pra quem" ou a faixa (botões "Ver todos" das seções).
  function escolherNatal(pessoa, teto) {
    estado.pessoa = pessoa; estado.teto = teto;
    document.querySelectorAll("#chips .chip").forEach(function (x) { x.setAttribute("aria-pressed", x.getAttribute("data-valor") === pessoa ? "true" : "false"); });
    document.querySelectorAll("#faixas-preco .chip").forEach(function (x) { x.setAttribute("aria-pressed", Number(x.getAttribute("data-valor")) === teto ? "true" : "false"); });
    desenhar();
    var alvo = document.querySelector(".ferramentas"); if (alvo) alvo.scrollIntoView({ block: "start" });
  }
  function cabecalhoSecao(chave, qtd, acao) {
    var li = document.createElement("li"); li.className = "divisoria-marca secao-natal"; li.id = "secao-" + chave;
    var h2 = document.createElement("h2"); h2.textContent = TITULOS[chave]; li.appendChild(h2);
    if (acao && qtd > 8) {
      var b = document.createElement("button"); b.type = "button"; b.className = "chip";
      b.textContent = "Ver todos (" + qtd + ")";
      b.addEventListener("click", function () { medir("filtro_natal", { secao: chave }); acao(); });
      li.appendChild(b);
    }
    return li;
  }
  // Vitrine do Natal sem filtro: seções de até 8 presentes, sem repetir, e depois o resto.
  function desenharSecoesNatal(lista) {
    var usados = [];
    function pega(filtro, max) {
      var r = lista.filter(function (o) { return usados.indexOf(o) < 0 && filtro(o); });
      var total = r.length; r = r.slice(0, max || r.length);
      usados = usados.concat(r); return { itens: r, total: total };
    }
    var secoes = [
      ["mae", function (o) { return o.pessoa === "mae"; }, function () { escolherNatal("mae", 0); }],
      ["pai", function (o) { return o.pessoa === "pai"; }, function () { escolherNatal("pai", 0); }],
      ["crianca", function (o) { return o.pessoa === "crianca"; }, function () { escolherNatal("crianca", 0); }],
      ["amigo", function (o) { return (Number(o.preco) || 0) <= 50; }, function () { escolherNatal("todos", 50); }]
    ];
    var totais = {};
    secoes.forEach(function (s) { totais[s[0]] = lista.filter(s[1]).length; });
    secoes.forEach(function (s) {
      var r = pega(s[1], 8);
      if (!r.itens.length) return;
      grade.appendChild(cabecalhoSecao(s[0], totais[s[0]], s[2]));
      r.itens.forEach(function (o) { grade.appendChild(cartao(o)); });
    });
    var resto = pega(function () { return true; });
    if (resto.itens.length) {
      grade.appendChild(cabecalhoSecao("mais", 0));
      // Item 6: "Mais presentes" também carrega aos poucos.
      resto.itens.slice(0, estado.limite).forEach(function (o) { grade.appendChild(cartao(o)); });
      if (resto.itens.length > estado.limite) verMais(resto.itens.length - estado.limite);
    }
  }

  function montarChips() {
    if (!chips) return;
    if (pagina === "natal") {
      chips.setAttribute("aria-label", "Pra quem é o presente");
      PESSOAS.forEach(function (p) {
        var b = document.createElement("button");
        b.type = "button"; b.className = "chip"; b.textContent = p[1]; b.setAttribute("data-valor", p[0]);
        b.setAttribute("aria-pressed", p[0] === estado.pessoa ? "true" : "false");
        b.addEventListener("click", function () {
          estado.pessoa = p[0];
          chips.querySelectorAll(".chip").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
          medir("filtro_categoria", { categoria: p[1], pagina: pagina });
          desenhar();
        });
        chips.appendChild(b);
      });
      return;
    }
    CATEGORIAS.forEach(function (cat) {
      var b = document.createElement("button");
      b.type = "button"; b.className = "chip"; b.textContent = cat;
      b.setAttribute("aria-pressed", cat === estado.categoria ? "true" : "false");
      b.addEventListener("click", function () {
        estado.categoria = cat;
        chips.querySelectorAll(".chip").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        medir("filtro_categoria", { categoria: cat, pagina: pagina });
        desenhar();
      });
      chips.appendChild(b);
    });
  }

  // Aviso da faixa que veio pelo link do grupo, com o botão para ver todos os preços.
  function mostrarFaixaLink() {
    var caixa = document.getElementById("faixa-link");
    if (!estado.faixaLink) { if (caixa) caixa.remove(); return; }
    if (!caixa) {
      caixa = document.createElement("div"); caixa.id = "faixa-link"; caixa.className = "faixa-link";
      caixa.style.cssText = "display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px;background:#fff;border:2px solid var(--limao);border-radius:var(--raio);padding:10px 14px;margin:0 0 12px;font-weight:600;color:var(--violeta-escuro)";
      grade.parentNode.insertBefore(caixa, grade);
    }
    var rot = estado.piso && estado.teto ? "de R$ " + estado.piso + " a R$ " + estado.teto
      : estado.teto ? "até R$ " + estado.teto : "acima de R$ " + estado.piso;
    caixa.innerHTML = "";
    var t = document.createElement("span"); t.textContent = "💰 Achados " + rot; caixa.appendChild(t);
    var b = document.createElement("button"); b.type = "button"; b.className = "chip"; b.textContent = "Ver todos os preços";
    b.addEventListener("click", function () {
      estado.piso = 0; estado.teto = 0; estado.faixaLink = false;
      try { history.replaceState(null, "", location.pathname); } catch (e) {}
      medir("filtro_preco", { teto: 0, pagina: pagina });
      desenhar();
    });
    caixa.appendChild(b);
  }

  // Natal: atalhos por faixa de preço ("presente até R$ 50", etc.).
  function montarFaixasPreco() {
    var caixa = document.getElementById("faixas-preco");
    if (!caixa) return;
    var faixas = pagina === "natal"
      ? [[0, "Todos os preços"], [50, "Amigo secreto até R$ 50"], [100, "Até R$ 100"], [200, "Até R$ 200"]]
      : [[0, "Todos os preços"], [50, "Até R$ 50"], [100, "Até R$ 100"], [200, "Até R$ 200"]];
    faixas.forEach(function (f) {
      var b = document.createElement("button");
      b.type = "button"; b.className = "chip"; b.textContent = f[1]; b.setAttribute("data-valor", f[0]);
      b.setAttribute("aria-pressed", f[0] === estado.teto ? "true" : "false");
      b.addEventListener("click", function () {
        estado.teto = f[0];
        caixa.querySelectorAll(".chip").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        medir("filtro_preco", { teto: f[0], pagina: pagina });
        desenhar();
      });
      caixa.appendChild(b);
    });
  }

  // Menu "Marca": leva para a página da marca (marca.html?m=...). "Todas as marcas" volta para a vitrine.
  function montarMenuMarcas(nomes) {
    var menu = document.getElementById("menu-marca");
    if (!menu) return;
    var lista = {};
    (nomes || []).forEach(function (n) { if (n) lista[n] = true; });
    estado.ofertas.forEach(function (o) { lista[o.plataforma || "Shopee"] = true; });
    if (marcaAtual) lista[marcaAtual] = true;
    Object.keys(lista).sort(function (a, b) { return semAcento(a).localeCompare(semAcento(b)); }).forEach(function (n) {
      var op = document.createElement("option"); op.value = n; op.textContent = n === "Lego" ? "LEGO" : n;
      menu.appendChild(op);
    });
    menu.value = marcaAtual;
    menu.addEventListener("change", function () {
      medir("filtro_marca", { marca: menu.value || "todas", pagina: pagina });
      location.href = menu.value ? "marca.html?m=" + encodeURIComponent(menu.value) : "index.html";
    });
  }

  var seletor = document.getElementById("ordem");
  if (pagina === "black-friday") estado.ordem = "desconto";
  if (seletor) {
    seletor.value = estado.ordem;
    seletor.addEventListener("change", function () { estado.ordem = seletor.value; medir("ordenar", { ordem: seletor.value }); desenhar(); });
  }
  if (busca) busca.addEventListener("input", function () {
    estado.busca = semAcento(busca.value); desenhar();
    clearTimeout(busca.tempo);
    busca.tempo = setTimeout(function () { if (busca.value.trim().length > 2) medir("search", { search_term: busca.value.trim().slice(0, 60) }); }, 1500);
  });

  // Identificador curto e estável de cada achado, usado no link de compartilhar.
  function idDo(o) {
    var t = o.chave || o.link || o.nome || "", h = 5381;
    for (var i = 0; i < t.length; i++) h = ((h * 33) ^ t.charCodeAt(i)) >>> 0;
    return h.toString(36);
  }
  function linkDoAchado(o) {
    return location.origin + location.pathname + "?" + (marcaAtual ? "m=" + encodeURIComponent(marcaAtual) + "&" : "") +
      "achado=" + idDo(o) + "&utm_source=compartilhar&utm_medium=social";
  }
  function avisar(texto) {
    var t = document.getElementById("aviso");
    if (!t) { t = document.createElement("div"); t.id = "aviso"; t.className = "aviso"; t.setAttribute("role", "status"); document.body.appendChild(t); }
    t.textContent = texto; t.classList.add("ver");
    clearTimeout(avisar.tempo); avisar.tempo = setTimeout(function () { t.classList.remove("ver"); }, 2500);
  }
  function copiar(texto) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(texto);
    var c = document.createElement("textarea"); c.value = texto; c.setAttribute("readonly", ""); c.style.position = "fixed"; c.style.opacity = "0";
    document.body.appendChild(c); c.select();
    try { document.execCommand("copy"); } catch (e) {}
    document.body.removeChild(c);
    return Promise.resolve();
  }
  function compartilhar(o, botao) {
    var url = linkDoAchado(o);
    var texto = "Olha esse achado do Papai Achou: " + o.nome + " por " + moeda(o.preco) + (o.desconto >= 5 ? " (-" + Math.round(o.desconto) + "%)" : "");
    var dados = { produto: o.nome.slice(0, 90), loja: o.plataforma || "", categoria: o.categoria || "" };
    if (navigator.share) {
      navigator.share({ title: "Papai Achou", text: texto, url: url }).then(function () {
        dados.metodo = "nativo"; medir("compartilhar", dados);
      }).catch(function () {});
      return;
    }
    // Computador: menu simples com WhatsApp e copiar link.
    var aberto = document.querySelector(".menu-compartilhar");
    if (aberto) { var era = aberto.parentNode === botao.parentNode; aberto.remove(); if (era) return; }
    var menu = document.createElement("div"); menu.className = "menu-compartilhar";
    var zap = document.createElement("a");
    zap.href = "https://wa.me/?text=" + encodeURIComponent(texto + "\n" + url); zap.target = "_blank"; zap.rel = "noopener";
    zap.textContent = "Enviar no WhatsApp";
    zap.addEventListener("click", function () { dados.metodo = "whatsapp"; medir("compartilhar", dados); menu.remove(); });
    var cop = document.createElement("button"); cop.type = "button"; cop.textContent = "Copiar link";
    cop.addEventListener("click", function () {
      copiar(url).then(function () { avisar("Link copiado ✓"); });
      dados.metodo = "copiar"; medir("compartilhar", dados); menu.remove();
    });
    menu.appendChild(zap); menu.appendChild(cop);
    botao.parentNode.appendChild(menu);
  }
  document.addEventListener("click", function (e) {
    var m = document.querySelector(".menu-compartilhar");
    if (m && !m.contains(e.target) && !e.target.closest(".compartilhar")) m.remove();
  });
  document.addEventListener("keydown", function (e) {
    var m = document.querySelector(".menu-compartilhar"); if (e.key === "Escape" && m) m.remove();
  });

  function cartao(o) {
    var li = document.createElement("li"); li.className = "cartao";
    var foto = document.createElement("div"); foto.className = "foto";
    if (o.foto) {
      var img = document.createElement("img");
      img.src = o.foto; img.alt = o.nome; img.loading = "lazy";
      img.onerror = function () { foto.removeChild(img); semFoto(foto); };
      foto.appendChild(img);
    } else semFoto(foto);
    var tag = document.createElement("span"); tag.className = "loja-tag"; tag.textContent = o.plataforma || "Shopee";
    foto.appendChild(tag);
    li.appendChild(foto);

    var info = document.createElement("div"); info.className = "info";
    var h3 = document.createElement("h3"); h3.textContent = o.nome; info.appendChild(h3);
    var precos = document.createElement("div"); precos.className = "precos";
    if (o.preco_antigo) { var ant = document.createElement("span"); ant.className = "antigo"; ant.textContent = moeda(o.preco_antigo); ant.setAttribute("aria-label", "Antes " + moeda(o.preco_antigo)); precos.appendChild(ant); }
    var atual = document.createElement("span"); atual.className = "atual"; atual.textContent = moeda(o.preco); precos.appendChild(atual);
    // Selo de desconto pequeno ao lado do preço, fora da foto do produto.
    if (o.desconto >= 5) {
      var selo = document.createElement("span"); selo.className = "selo"; selo.textContent = "-" + Math.round(o.desconto) + "%";
      precos.appendChild(selo);
    } else if (o.preco_mercado && !o.preco_antigo) {
      var bom = document.createElement("span"); bom.className = "selo selo-bom"; bom.textContent = "Preço bom";
      precos.appendChild(bom);
    }
    info.appendChild(precos);
    if (o.preco_antigo && o.preco_antigo - o.preco >= 1) {
      var eco = document.createElement("p"); eco.className = "economia";
      eco.textContent = "Economize " + moeda(o.preco_antigo - o.preco) + (o.forma_preco ? " " + o.forma_preco : "");
      info.appendChild(eco);
    }
    // Comparação entre lojas (preco_mercado/loja_mercado do robô): só quando a outra loja cobra mais.
    if (!o.catalogo && o.preco_mercado && o.preco_mercado - o.preco >= 1) {
      var cmp = document.createElement("p"); cmp.className = "comparacao";
      cmp.textContent = "Na " + (o.loja_mercado || "outra loja") + ": " + moeda(o.preco_mercado);
      info.appendChild(cmp);
    }
    var det = document.createElement("p"); det.className = "detalhes";
    var partes = [];
    // "Novo" só para o que entrou na última rodada do robô (até 3h antes da mais recente).
    if (!o.catalogo && o.data && estado.maisRecente && estado.maisRecente - new Date(o.data).getTime() < 3 * 36e5) { var novo = document.createElement("span"); novo.className = "novo"; novo.textContent = "Novo"; foto.appendChild(novo); }
    // Item 7: avaliação em padrão único "★ 4,8 · 1.582 avaliações na Magalu".
    // Sem contagem de avaliações a nota fica de fora (nada de "★ 5" sem contexto).
    var av = avaliacao(o);
    if (o.vendas) partes.push(Number(o.vendas).toLocaleString("pt-BR") + " vendidos");
    if (o.catalogo) partes.push(o.desconto >= 5 ? "promoção da loja" : "preço da loja");
    // Selo de confiança: data em que o robô conferiu o preço (campo "data" do ofertas.json).
    // O catálogo da marca é preço da loja, sem conferência, e fica sem selo.
    var quando = !o.catalogo && o.data ? dataCurta(o.data) : "";
    if (quando) {
      var chk = document.createElement("span"); chk.className = "checado";
      chk.textContent = "✓ Checado em " + quando;
      chk.title = "Preço conferido pelo Papai em " + quando + ". Pode mudar na loja.";
      det.appendChild(chk);
    }
    if (partes.length) det.appendChild(document.createTextNode(partes.join(" · ")));
    info.appendChild(det);
    if (av) {
      var nota = document.createElement("p"); nota.className = "avaliacao";
      nota.textContent = av.texto; nota.title = av.titulo;
      info.insertBefore(nota, det);
    }
    var cp = cupomDo(o);
    if (cp) {
      var cod = document.createElement("p"); cod.className = "cupom-produto";
      cod.style.cssText = "margin:.25rem 0 .5rem;font-size:.85rem;font-weight:700;color:#5B2EFF";
      cod.textContent = "🎟️ Use o cupom " + cp.cupom + (cp.ate ? " (até " + dataCurta(cp.ate) + ")" : "");
      info.appendChild(cod);
    }
    var a = document.createElement("a");
    a.className = "botao violeta"; a.href = o.link; a.target = "_blank"; a.rel = "noopener sponsored";
    var loja = o.plataforma || "Shopee";
    a.textContent = "Comprar";
    a.setAttribute("aria-label", "Comprar " + o.nome + " em " + loja);
    a.addEventListener("click", function () {
      medir("clique_comprar", { loja: loja, categoria: o.categoria || "", produto: o.nome.slice(0, 90),
        value: Number(o.preco) || 0, currency: "BRL", desconto: Math.round(o.desconto || 0), pagina: pagina });
      if (cp) { copiar(cp.cupom); cod.textContent = "🎟️ Cupom " + cp.cupom + " copiado ✓"; }
    });
    var acoes = document.createElement("div"); acoes.className = "acoes";
    var sh = document.createElement("button"); sh.type = "button"; sh.className = "compartilhar";
    sh.setAttribute("aria-label", "Compartilhar " + o.nome);
    sh.innerHTML = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M18 16.1c-.8 0-1.5.3-2 .8l-7.1-4.1c.1-.3.1-.5.1-.8s0-.5-.1-.8l7-4.1c.5.5 1.3.8 2.1.8 1.7 0 3-1.3 3-3s-1.3-3-3-3-3 1.3-3 3c0 .3 0 .5.1.8l-7 4.1C8.5 9.3 7.8 9 7 9c-1.7 0-3 1.3-3 3s1.3 3 3 3c.8 0 1.5-.3 2-.8l7.1 4.2c-.1.2-.1.4-.1.7 0 1.6 1.3 2.9 2.9 2.9s2.9-1.3 2.9-2.9-1.2-3-2.8-3z"/></svg>';
    sh.addEventListener("click", function () { compartilhar(o, sh); });
    acoes.appendChild(a); acoes.appendChild(sh);
    info.appendChild(acoes);
    li.appendChild(info);
    return li;
  }

  function avaliacao(o) {
    var n = Number(o.nota), c = Math.round(Number(o.avaliacoes));
    if (!(n > 0 && n <= 5) || !(c >= 1)) return null;
    var loja = o.plataforma || o.loja || "loja";
    var nota = n.toLocaleString("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
    var qtd = c.toLocaleString("pt-BR") + (c === 1 ? " avaliação" : " avaliações");
    return { texto: "★ " + nota + " · " + qtd + " na " + loja,
      titulo: "Nota média " + nota + " de 5, de " + qtd + " de compradores na " + loja + "." };
  }

  function semFoto(el) {
    var s = document.createElement("span"); s.className = "sem-foto"; s.textContent = "papai achou"; el.insertBefore(s, el.firstChild);
  }

  // Ordem da vitrine. "Melhores achados" pontua desconto (até 60%), nota, avaliações/vendas e quão recente é.
  // Depois mistura lojas e categorias (veja intercalar).
  function pontos(o) {
    var p = Math.min(o.desconto || 0, 60);
    if (o.nota) p += (o.nota - 4) * 20;
    var prova = (o.avaliacoes || 0) + (o.vendas || 0);
    if (prova) p += Math.min(Math.log10(prova) * 5, 15);
    var dias = o.data ? (Date.now() - new Date(o.data).getTime()) / 864e5 : 3;
    p -= Math.max(dias, 0) * 4;
    return o.catalogo ? p - 1000 : p;  // página de marca: as ofertas conferidas vêm sempre antes do catálogo
  }
  var COMPARAR = {
    melhores: function (a, b) { return pontos(b) - pontos(a); },
    desconto: function (a, b) { return (b.desconto || 0) - (a.desconto || 0) || (a.catalogo ? 1 : 0) - (b.catalogo ? 1 : 0); },
    menor: function (a, b) { return a.preco - b.preco; },
    recentes: function (a, b) { return (b.data || "").localeCompare(a.data || ""); }
  };
  function intercalar(lista) {
    var fila = lista.slice().sort(COMPARAR[estado.ordem] || COMPARAR.melhores);
    if (estado.ordem === "menor") return fila;  // por preço, a ordem é a ordem
    // Variedade (pedido do Bruno: a vitrine mistura TODAS as lojas e marcas, não só Shopee e Magalu):
    // - rodízio de lojas: uma loja que apareceu nos últimos N cards (N = nº de lojas disponíveis - 1, até 8)
    //   só volta se nenhuma outra loja tiver achado sobrando;
    // - repetir uma categoria dos últimos 4 cards custa 60 posições (categorias misturadas).
    var resultado = [];
    function k(o) { return o.plataforma || "Shopee"; }
    while (fila.length) {
      var rc = resultado.slice(-4);
      var lojas = {};
      fila.forEach(function (o) { lojas[k(o)] = 1; });
      var janela = Math.min(Object.keys(lojas).length - 1, 8);
      var recentes = janela > 0 ? resultado.slice(-janela).map(k) : [];
      var melhor = -1, nota = -1e9;
      for (var j = 0; j < fila.length; j++) {
        var c = fila[j];
        var v = -j;
        if (recentes.indexOf(k(c)) >= 0) v -= 1e6;
        rc.forEach(function (r) { if (r.categoria === c.categoria) v -= 60; });
        if (v > nota) { nota = v; melhor = j; }
      }
      resultado.push(fila.splice(melhor, 1)[0]);
    }
    return resultado;
  }
  // Item 6: carregamento progressivo. Mostra POR_VEZ cards e o resto entra ao rolar (ou no botão "Ver mais").
  // Busca, filtros e ordem valem sempre para o catálogo inteiro; só o desenho é em partes.
  // Página de marca: 60 por vez (o catálogo pode ter milhares). Vitrine: 24 no celular, 36 em tela larga.
  var POR_VEZ = pagina === "marca" ? 60 : (window.innerWidth >= 900 ? 36 : 24);
  estado.limite = POR_VEZ;
  var observador = null;
  function carregarMais(metodo) {
    if (observador) { observador.disconnect(); observador = null; }
    var y = window.scrollY;
    estado.limite += POR_VEZ; desenhar(true);
    if (Math.abs(window.scrollY - y) > 2) window.scrollTo(0, y);
    if (pagina === "marca") medir("ver_mais_marca", { marca: marcaAtual, metodo: metodo });
    else medir("ver_mais", { pagina: pagina, metodo: metodo, mostrando: estado.limite });
  }
  function verMais(restantes) {
    var maisLi = document.createElement("li"); maisLi.className = "divisoria-marca ver-mais";
    var botaoMais = document.createElement("button"); botaoMais.type = "button"; botaoMais.className = "botao violeta";
    botaoMais.textContent = (pagina === "marca" ? "Ver mais produtos (" : pagina === "natal" ? "Ver mais presentes (" : "Ver mais achados (") +
      restantes.toLocaleString("pt-BR") + " restantes)";
    botaoMais.addEventListener("click", function () { carregarMais("botao"); });
    maisLi.appendChild(botaoMais); grade.appendChild(maisLi);
    // Ao chegar perto do fim da grade, carrega a próxima parte sozinho.
    if ("IntersectionObserver" in window) {
      observador = new IntersectionObserver(function (ent) {
        if (ent.some(function (e) { return e.isIntersecting; })) carregarMais("rolagem");
      }, { rootMargin: "0px 0px 600px 0px" });
      observador.observe(maisLi);
    }
  }
  function desenhar(mais) {
    if (mais !== true) estado.limite = POR_VEZ;
    if (observador) { observador.disconnect(); observador = null; }
    var filtrados = estado.ofertas.filter(function (o) {
      var okCat = pagina === "natal" ? (estado.pessoa === "todos" || o.pessoa === estado.pessoa)
        : (estado.categoria === "Todos" || o.categoria === estado.categoria);
      var okBusca = !estado.busca || semAcento(o.nome + " " + o.categoria).indexOf(estado.busca) >= 0;
      var okPreco = (!estado.teto || (Number(o.preco) || 0) <= estado.teto) && (!estado.piso || (Number(o.preco) || 0) > estado.piso);
      return okCat && okBusca && okPreco;
    });
    var lista;
    if (pagina === "marca") {
      var doCatalogo = filtrados.filter(function (o) { return o.catalogo; })
        .sort(COMPARAR[estado.ordem] || COMPARAR.melhores);
      lista = intercalar(filtrados.filter(function (o) { return !o.catalogo; }));
      lista = estado.ordem === "menor" ? lista.concat(doCatalogo).sort(COMPARAR.menor) : lista.concat(doCatalogo);
    } else lista = intercalar(filtrados);
    mostrarFaixaLink();
    grade.innerHTML = "";
    if (!estado.ofertas.length) {
      grade.innerHTML = '<li class="vazio"><h2>Os primeiros achados estão chegando</h2><p>Enquanto isso, entre no canal para receber as ofertas assim que o papai achar.</p></li>';
      contagem.textContent = "";
      return;
    }
    var ultima = estado.ofertas.reduce(function (m, o) { return (o.data || "") > m ? o.data : m; }, "");
    var hora = ultima ? new Date(ultima) : null;
    var emOferta = lista.filter(function (o) { return !o.catalogo; }).length;
    contagem.textContent = (pagina === "marca"
      ? (emOferta ? (emOferta === 1 ? "1 oferta conferida" : emOferta + " ofertas conferidas") + (lista.length > emOferta ? " · " : "") : "") +
        (lista.length > emOferta ? (lista.length === 1 ? "1 produto" : lista.length.toLocaleString("pt-BR") + " produtos") : "")
      : pagina === "natal" ? (lista.length === 1 ? "1 presente" : lista.length + " presentes")
      : (lista.length === 1 ? "1 achado" : lista.length + " achados")) +
      (hora && !isNaN(hora) ? " · atualizado " + (hora.toDateString() === new Date().toDateString() ? "hoje às " : "em " + dataCurta(ultima) + " às ") +
        hora.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" }) : "");
    if (!lista.length) {
      grade.innerHTML = '<li class="vazio"><h2>Nada por aqui ainda</h2><p>Tente outra palavra ou outra categoria.</p></li>';
      return;
    }
    if (estado.destaquePerdido) {
      var sumiu = document.createElement("li"); sumiu.className = "vazio destaque-aviso";
      sumiu.innerHTML = "<h2>Esse achado já saiu</h2><p>O preço mudou ou acabou o estoque. Olha os achados de hoje aqui embaixo 👇</p>";
      grade.appendChild(sumiu);
    }
    var d = estado.destaque;
    if (d && lista.indexOf(d) >= 0) { lista.splice(lista.indexOf(d), 1); lista.unshift(d); }
    if (pagina === "natal" && !d && !estado.destaquePerdido && estado.pessoa === "todos" && !estado.teto && !estado.piso && !estado.busca) {
      desenharSecoesNatal(lista);
      return;
    }
    var divisoria = false, total = lista.length;
    if (total > estado.limite) lista = lista.slice(0, estado.limite);
    lista.forEach(function (o) {
      // Página de marca: separa as ofertas conferidas do resto do catálogo (preço cheio da loja).
      if (pagina === "marca" && o.catalogo && !divisoria && emOferta && estado.ordem !== "menor") {
        divisoria = true;
        var sep = document.createElement("li"); sep.className = "divisoria-marca";
        sep.innerHTML = "<h2>Mais produtos " + (marcaAtual === "Lego" ? "LEGO" : marcaAtual).replace(/[<>&]/g, "") + "</h2><p>Preço da própria loja, sem desconto conferido pelo Papai.</p>";
        grade.appendChild(sep);
      }
      var c = cartao(o);
      if (o === d) c.classList.add("destaque");
      grade.appendChild(c);
    });
    if (total > lista.length) verMais(total - lista.length);
    if (d && !desenhar.rolou) { desenhar.rolou = true; var alvo = grade.querySelector(".destaque"); if (alvo) alvo.scrollIntoView({ block: "center" }); }
  }

  function iniciarContagem(data, textoDia, rotulo) {
    var alvo = new Date(data || cfg.blackFriday || "2026-11-27T00:00:00-03:00").getTime();
    var caixa = document.getElementById("regressiva");
    if (!caixa) return;
    function tick() {
      var falta = alvo - Date.now();
      if (falta <= 0) { caixa.innerHTML = "<div><b>" + (textoDia || "É hoje!") + "</b>" + (rotulo || "Black Friday") + "</div>"; return; }
      var d = Math.floor(falta / 864e5), h = Math.floor(falta / 36e5) % 24, m = Math.floor(falta / 6e4) % 60;
      caixa.innerHTML = "<div><b>" + d + "</b>dias</div><div><b>" + h + "</b>horas</div><div><b>" + m + "</b>min</div>";
    }
    tick(); setInterval(tick, 30000);
  }
})();
