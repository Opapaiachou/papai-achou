// Bloco de destaques da página inicial: banner e carrossel com 2 produtos de cada marca grande.
// Escolhe sozinho em ofertas.json: produto que sai do site sai daqui também. A escolha gira todo dia.
// Os dois passam sozinhos e param com o mouse em cima (ou o dedo, ou o foco do teclado).
(function () {
  // Ordem pedida pelo Bruno em 28/12: marcas mais buscadas e conhecidas primeiro.
  var MARCAS = ["Nike", "adidas", "Olympikus", "Mizuno", "Lego", "Arno", "Guess", "Oceane"];
  // Só marca própria (Bruno, 29/12): lojas que vendem de tudo (Magalu, Shopee, KaBuM!, Dafiti) ficam na vitrine.
  var ROTULO = { Lego: "LEGO", Oceane: "Océane", Kabum: "KaBuM!" };
  // O que mais se procura em cada marca vem na frente.
  var PROCURA = { Nike: /t[eê]nis|dri-fit|mochila|brasil/i, adidas: /t[eê]nis|chuteira|camiseta|shorts/i, Olympikus: /t[eê]nis/i, Mizuno: /t[eê]nis|chuteira|corrida/i, Magalu: /headset|mochila|electrolux|rel[oó]gio|perfume|air ?fryer|mouse gamer/i, Shopee: /garrafa|utens[ií]lios|liquidificador|jaqueta|conjunto/i, Kabum: /headset|headphone|teclado|caixa de som|fone/i };
  // Marca com menos de 2 ofertas no dia: completa com o catálogo dela (preço normal da loja, sem desconto).
  var CATALOGO = { Olympikus: { url: "https://raw.githubusercontent.com/Opapaiachou/papai-achou/catalogo/marcas/olympikus/1.json", busca: /t[eê]nis olympikus corre (4|5|vento|max|trilha)/i } };
  var NO_BANNER = 5;
  // Campanha do banner pela data (estudio/CAMPANHAS.md). Categorias: o que combina com a época vem primeiro.
  var CAMPANHAS = [
    { ate: "2027-01-03", titulo: "Saldão ou cilada? O Papai conferiu", texto: "Só entra aqui desconto que passou pela lupa, de loja confiável.", foto: "img/papai-recorte.png", cats: [] },
    { ate: "2027-01-10", titulo: "Férias com a criançada em casa", texto: "Brincar, viajar e refrescar, com preço conferido.", foto: "img/papai-recorte.png", cats: ["Crianças", "Moda", "Fitness"] },
    { ate: "2027-02-05", titulo: "Volta às aulas sem susto na lista", texto: "Mochila, estojo, tênis e o que mais faltar, com preço conferido.", foto: "img/papai-recorte.png", cats: ["Escola", "Crianças"] },
    { ate: "9999", titulo: "Achados conferidos por um pai, todo dia", texto: "Preço checado e loja confiável. Se não vale a pena, não entra aqui.", foto: "img/papai-recorte.png", cats: [] }
  ];
  // Não vira vitrine grande: time de futebol, suplemento, bebida, lingerie, item avulso.
  var FORA = /spider|homem.?aranha|clareamento|press[aã]o|capinha|botafogo|internacional|torcedor|mei[aã]o|corinthians|palmeiras|flamengo|vasco|santos fc|são paulo fc|torcedor|suplement|magn[eé]sio|whey|creatina|vinho|cerveja|whisky|gin |calcinha|suti[aã]|lingerie|cueca|t[eé]rmica efeito|ampolas|ghk|s[eé]rum|gertec|refil|pel[ií]cula/i;

  var banner = document.getElementById("banner"), marcas = document.getElementById("marcas-grandes");
  if (!banner || !marcas) return;
  var dia = Math.floor((Date.now() - 3 * 36e5) / 864e5);
  var hoje = new Date(Date.now() - 3 * 36e5).toISOString().slice(0, 10);
  var tema = window.PAPAI_TEMA;  // página de campanha (tema.js): banner e marcas só com o tema dela
  var camp = tema || CAMPANHAS.filter(function (c) { return hoje <= c.ate; })[0];

  function el(tag, classe, texto) { var e = document.createElement(tag); if (classe) e.className = classe; if (texto != null) e.textContent = texto; return e; }
  function moeda(v) { return Number(v).toLocaleString("pt-BR", { style: "currency", currency: "BRL" }); }
  function rotulo(p) { return ROTULO[p] || p; }
  function medir(o, bloco) {
    try { window.gtag("event", "clique_comprar", { loja: o.plataforma, categoria: o.categoria || "", produto: o.nome.slice(0, 90), value: Number(o.preco) || 0, currency: "BRL", desconto: Math.round(o.desconto || 0), pagina: "inicio", bloco: bloco }); } catch (e) {}
  }
  function comprar(o, bloco, classe) {
    var a = el("a", "botao " + classe, "Comprar"); a.href = o.link; a.target = "_blank"; a.rel = "noopener sponsored";
    a.setAttribute("aria-label", "Comprar " + o.nome + " em " + rotulo(o.plataforma));
    a.addEventListener("click", function () { medir(o, bloco); }); return a;
  }
  // Se a foto não abrir, tenta a cópia do robô; se também falhar, tira o item do bloco.
  function foto(o, item) {
    var img = el("img"); img.alt = o.nome; img.src = o.foto_post || o.foto; var tentou = !o.foto_post;
    img.onerror = function () { if (!tentou) { tentou = true; img.src = o.foto; } else { item.remove(); item.dispatchEvent(new Event("saiu")); } };
    return img;
  }

  // Tira o fundo liso (branco ou cinza claro) da foto, no próprio navegador: pinta de transparente o que
  // liga com a borda. Devolve null quando o fundo não é liso ou a loja não deixa ler a imagem.
  // toca = o produto (ou a pessoa) encosta na borda da foto, então o recorte ficaria com um corte reto.
  function recortar(url) {
    return new Promise(function (pronto) {
      var img = new Image(); img.crossOrigin = "anonymous"; img.onerror = function () { pronto(null); };
      img.onload = function () {
        try {
          var k = Math.min(1, 640 / Math.max(img.naturalWidth, img.naturalHeight)), w = Math.round(img.naturalWidth * k), h = Math.round(img.naturalHeight * k);
          var c = el("canvas"); c.width = w; c.height = h; var x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(img, 0, 0, w, h);
          var q = x.getImageData(0, 0, w, h), d = q.data, borda = [], i, j;
          for (i = 0; i < w; i++) borda.push(i, (h - 1) * w + i);
          for (j = 1; j < h - 1; j++) borda.push(j * w, j * w + w - 1);
          function meio(n) { var v = borda.map(function (p) { return d[p * 4 + n]; }).filter(function (z) { return z > 195; }).sort(function (a, b) { return a - b; }); return v.length < borda.length * .3 ? -1 : v[v.length >> 1]; }
          var R = meio(0), G = meio(1), B = meio(2); if (R < 0 || G < 0 || B < 0) return pronto(null);
          function longe(p) { p *= 4; return Math.max(Math.abs(d[p] - R), Math.abs(d[p + 1] - G), Math.abs(d[p + 2] - B)); }
          var tol = Math.min(R, G, B) > 249 ? 7 : 13, fora = new Uint8Array(w * h), fila = [], toca = 0;
          borda.forEach(function (p) { if (longe(p) <= tol) { if (!fora[p]) { fora[p] = 1; fila.push(p); } } else toca++; });
          function ver(p) { if (!fora[p] && longe(p) <= tol) { fora[p] = 1; fila.push(p); } }
          while (fila.length) { i = fila.pop(); j = i % w; if (j) ver(i - 1); if (j < w - 1) ver(i + 1); if (i >= w) ver(i - w); if (i < w * (h - 1)) ver(i + w); }
          // Fundo cinza preso no meio (entre as pernas, dentro da alça) também sai; manchinha pequena fica.
          if (tol > 7) {
            var visto = new Uint8Array(w * h);
            for (var o = 0; o < w * h; o++) {
              if (fora[o] || visto[o] || longe(o) > 6) continue;
              var ilha = [o]; visto[o] = 1;
              for (var n = 0; n < ilha.length; n++) { i = ilha[n]; j = i % w; [j ? i - 1 : -1, j < w - 1 ? i + 1 : -1, i - w, i + w].forEach(function (z) { if (z >= 0 && z < w * h && !visto[z] && !fora[z] && longe(z) <= 6) { visto[z] = 1; ilha.push(z); } }); }
              if (ilha.length > w * h * .004) ilha.forEach(function (z) { fora[z] = 1; });
            }
          }
          var x0 = w, y0 = h, x1 = 0, y1 = 0, fica = 0, contorno = 0;
          for (i = 0; i < w * h; i++) {
            if (fora[i]) { d[i * 4 + 3] = 0; continue; }
            var viz = (i % w && fora[i - 1] ? 1 : 0) + (i % w < w - 1 && fora[i + 1] ? 1 : 0) + (i >= w && fora[i - w] ? 1 : 0) + (i < w * (h - 1) && fora[i + w] ? 1 : 0);
            fica++; if (viz) { contorno++; d[i * 4 + 3] = viz > 1 ? 60 : 130; }
            var a = i % w, b = (i / w) | 0; if (a < x0) x0 = a; if (a > x1) x1 = a; if (b < y0) y0 = b; if (b > y1) y1 = b;
          }
          // Quase tudo sumiu, quase nada sumiu ou contorno esfarelado: melhor a foto original.
          if (fica < w * h * .04 || fica > w * h * .94 || contorno * contorno / fica > 260) return pronto(null);
          x.putImageData(q, 0, 0);
          var s = el("canvas"); toca = toca > borda.length * .03;
          if (toca) { x0 = y0 = 0; x1 = w - 1; y1 = h - 1; }
          s.width = x1 - x0 + 1; s.height = y1 - y0 + 1; s.getContext("2d").drawImage(c, -x0, -y0);
          pronto({ url: s.toDataURL("image/png"), toca: toca });
        } catch (e) { pronto(null); }
      };
      img.src = url;
    });
  }
  // No banner recorta logo (ja); nos cartões, só quando a foto aparece.
  function soltar(o, img, caixa, ja) {
    function fazer() {
      recortar(o.foto_post || o.foto).then(function (r) {
        if (r) { img.onerror = null; img.src = r.url; }
        caixa.classList.add(!r ? "inteira" : r.toca ? "encosta" : "solta");
      });
    }
    if (ja || !("IntersectionObserver" in window)) return fazer();
    var ob = new IntersectionObserver(function (l) { if (l.some(function (e) { return e.isIntersecting; })) { ob.disconnect(); fazer(); } }, { rootMargin: "600px" }); ob.observe(caixa);
  }

  function escolher(ofertas) {
    return MARCAS.map(function (m) {
      var l = ofertas.filter(function (o) { return o.plataforma === m && o.foto && o.preco_antigo > o.preco && o.desconto >= 10 && o.desconto <= 70 && o.preco <= 700 && !FORA.test(o.nome); });
      function peso(o) { return (camp.cats.indexOf(o.categoria) >= 0 ? 200 : 0) + (PROCURA[m] && PROCURA[m].test(o.nome) ? 100 : 0) + o.desconto; }
      l.sort(function (a, b) { return peso(b) - peso(a) || a.preco - b.preco; });
      return { marca: m, lista: l.slice(0, 6) };
    });
  }
  function completar(sel) {
    return Promise.all(sel.map(function (s) {
      var c = CATALOGO[s.marca];
      if (!c || s.lista.length >= 2) return s;
      return fetch(c.url).then(function (r) { return r.json(); }).then(function (l) {
        // Um modelo de cada: o catálogo repete o mesmo tênis em vários números e cores.
        var vistos = {};
        l = l.filter(function (p) {
          var k = p[1].replace(/ \d{2} .*$/, "").toLowerCase();
          if (!c.busca.test(p[1]) || p[2] > 700 || vistos[k]) return false; vistos[k] = 1; return true;
        }).map(function (p) { return { chave: p[0], nome: p[1], preco: p[2], preco_antigo: null, desconto: 0, categoria: p[5], foto: p[6], link: p[7], plataforma: s.marca }; });
        for (var i = 0; l.length && s.lista.length < 2; i++) s.lista.push(l.splice((dia + i) % l.length, 1)[0]);
        return s;
      }).catch(function () { return s; });
    })).then(function (t) { return t.filter(function (s) { return s.lista.length >= 2; }); });
  }
  // Os dois produtos do dia de cada marca (posição 0 e 1); a cada dia anda dois na lista.
  function doDia(s, n) { return s.lista[(dia * 2 + n) % s.lista.length]; }

  // Passa sozinho até o mouse, o dedo ou o foco chegar; volta quando sai. passo(ms) só roda com o bloco na tela.
  var parado = matchMedia("(prefers-reduced-motion:reduce)").matches;
  function vigiar(caixa) {
    var e = { mouse: false, foco: false, toque: 0, visivel: true };
    caixa.addEventListener("mouseenter", function () { e.mouse = matchMedia("(hover:hover)").matches; });
    caixa.addEventListener("mouseleave", function () { e.mouse = false; });
    caixa.addEventListener("focusin", function (ev) { e.foco = ev.target.matches(":focus-visible"); });
    caixa.addEventListener("focusout", function () { e.foco = false; });
    ["touchstart", "touchmove", "touchend", "wheel"].forEach(function (n) { caixa.addEventListener(n, function () { e.toque = Date.now() + 3500; }, { passive: true }); });
    if ("IntersectionObserver" in window) new IntersectionObserver(function (l) { e.visivel = l[l.length - 1].isIntersecting; }).observe(caixa);
    return { anda: function () { return !parado && !document.hidden && e.visivel && !e.mouse && !e.foco && Date.now() > e.toque; }, espera: function (ms) { e.toque = Date.now() + ms; } };
  }

  function montarBanner(sel) {
    var trilho = el("ul", "banner-trilho"); trilho.tabIndex = 0; trilho.setAttribute("aria-label", "Destaques de hoje");
    var li = el("li", "lamina"), f = el("div", "lupa lupa-papai"), img = el("img");
    img.src = camp.foto; img.alt = "O Papai, pensando com a lupa";
    f.appendChild(img); li.appendChild(f);
    var t = el("div", "lamina-texto"); t.appendChild(el("h1", "", camp.titulo)); t.appendChild(el("p", "", camp.texto));
    var a = el("a", "botao limao", "Ver os achados"); a.href = "#vitrine"; t.appendChild(a); li.appendChild(t); trilho.appendChild(li);
    sel.slice(0, NO_BANNER).forEach(function (s) {
      var o = s.lista.filter(function (x) { return x.desconto; })[0] ? doDia(s, 0).desconto ? doDia(s, 0) : s.lista[0] : null; if (!o) return;
      var li = el("li", "lamina"), f = el("div", "lupa"), t = el("div", "lamina-texto"), im = foto(o, li);
      f.appendChild(im); li.appendChild(f); soltar(o, im, f, true);
      // Regra dos 100: até R$ 100 chama pela porcentagem; daí para cima, pelos reais a menos.
      var h = el("h2"); h.appendChild(el("span", "lamina-marca", rotulo(o.plataforma)));
      h.appendChild(document.createTextNode(" ")); h.appendChild(el("span", "lamina-ganho", o.preco < 100 ? Math.round(o.desconto) + "% OFF" : "R$\u00a0" + Math.floor(o.preco_antigo - o.preco).toLocaleString("pt-BR") + " a\u00a0menos")); t.appendChild(h);
      t.appendChild(el("p", "lamina-nome", o.nome));
      var e = el("div", "lamina-preco"); e.appendChild(el("s", "", "de " + moeda(o.preco_antigo)));
      var b = el("b"); b.appendChild(el("small", "", "R$")); b.appendChild(document.createTextNode(Number(o.preco).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 }))); e.appendChild(b); t.appendChild(e);
      t.appendChild(comprar(o, "banner", "limao")); li.appendChild(t); trilho.appendChild(li);
      li.addEventListener("saiu", pontos);
    });
    banner.innerHTML = ""; banner.appendChild(trilho);
    var pe = el("div", "banner-pe"); banner.appendChild(pe);
    function atual() { return Math.round(trilho.scrollLeft / (trilho.clientWidth || 1)); }
    var suave = parado ? "auto" : "smooth", vez = 0;
    function ir(i) { var n = trilho.children.length; trilho.scrollTo({ left: ((i + n) % n) * trilho.clientWidth, behavior: suave }); }
    function marcar() { var i = atual(); Array.prototype.forEach.call(pe.children, function (p, j) { p.setAttribute("aria-current", i === j ? "true" : "false"); }); }
    function pontos() {
      pe.innerHTML = "";
      Array.prototype.forEach.call(trilho.children, function (_, i) { var p = el("button", "ponto"); p.type = "button"; p.setAttribute("aria-label", "Destaque " + (i + 1)); p.addEventListener("click", function () { ir(i); vez = 0; }); pe.appendChild(p); });
      marcar();
    }
    pontos(); trilho.addEventListener("scroll", marcar, { passive: true });
    banner.appendChild(seta("volta", "Destaque anterior", function () { ir(atual() - 1); vez = 0; }));
    banner.appendChild(seta("", "Próximo destaque", function () { ir(atual() + 1); vez = 0; }));
    trilho.addEventListener("keydown", function (e) { if (e.key === "ArrowRight" || e.key === "ArrowLeft") { e.preventDefault(); ir(atual() + (e.key === "ArrowRight" ? 1 : -1)); } });
    var v = vigiar(banner);
    setInterval(function () { if (!v.anda()) return; if (++vez >= 5) { vez = 0; ir(atual() + 1); } }, 1000);
  }
  function seta(classe, nome, acao) {
    var b = el("button", "seta " + classe); b.type = "button"; b.setAttribute("aria-label", nome);
    b.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + (classe === "volta" ? "M15 5l-7 7 7 7" : "M9 5l7 7-7 7") + '"/></svg>';
    b.addEventListener("click", acao); return b;
  }

  function cartaoMarca(s, o, copia) {
    var li = el("li", "marca-grande"), a = el("a", "nome-marca", rotulo(s.marca));
    a.href = "marca.html?m=" + encodeURIComponent(s.marca); a.setAttribute("aria-label", "Ver tudo de " + rotulo(s.marca));
    if (o.desconto) a.appendChild(el("span", "", "-" + Math.round(o.desconto) + "%"));
    li.appendChild(a); var cx = el("div", "marca-foto"), im = foto(o, li); cx.appendChild(im); li.appendChild(cx); soltar(o, im, cx);
    var c = el("div", "corpo"); c.appendChild(el("h3", "", o.nome));
    c.appendChild(o.preco_antigo ? el("s", "", moeda(o.preco_antigo)) : el("span", "da-loja", "Preço da loja"));
    c.appendChild(el("div", "preco", moeda(o.preco))); c.appendChild(comprar(o, "marcas", "violeta")); li.appendChild(c);
    // A segunda volta do carrossel é só visual: leitor de tela e teclado passam uma vez por produto.
    if (copia) { li.setAttribute("aria-hidden", "true"); li.querySelectorAll("a").forEach(function (x) { x.tabIndex = -1; }); }
    return li;
  }
  function montarMarcas(sel) {
    var topo = el("div", "marcas-topo"), trilho = el("ul", "marcas-trilho");
    topo.appendChild(el("h2", "", "Destaques das grandes marcas"));
    // Primeiro um produto de cada marca, depois o segundo: a mesma marca nunca fica colada.
    var itens = []; [0, 1].forEach(function (n) { sel.forEach(function (s) { itens.push([s, doDia(s, n)]); }); });
    [false, true].forEach(function (copia) { itens.forEach(function (i) { trilho.appendChild(cartaoMarca(i[0], i[1], copia)); }); });
    marcas.appendChild(topo); marcas.appendChild(trilho);

    var v = vigiar(trilho), pos = 0, antes = 0;
    function volta() { var c = trilho.querySelector('[aria-hidden="true"]'); return c ? c.offsetLeft - trilho.firstElementChild.offsetLeft : 0; }
    function anda(lado) {
      return function () {
        var t = volta(); if (lado < 0 && trilho.scrollLeft < 300 && t) trilho.scrollLeft += t;
        v.espera(2500); trilho.scrollBy({ left: lado * 276 * Math.max(1, Math.floor(trilho.clientWidth / 276) - 1), behavior: parado ? "auto" : "smooth" });
      };
    }
    topo.appendChild(seta("volta", "Produtos anteriores", anda(-1))); topo.appendChild(seta("", "Próximos produtos", anda(1)));
    function quadro(agora) {
      var ms = Math.min(50, agora - antes); antes = agora;
      if (v.anda()) {
        // Se a pessoa arrastou, continua de onde ela deixou.
        if (Math.abs(trilho.scrollLeft - pos) > 2) pos = trilho.scrollLeft;
        pos += ms * .045; var t = volta(); if (t && pos >= t) pos -= t;
        trilho.scrollLeft = pos;
      }
      requestAnimationFrame(quadro);
    }
    if (!parado) requestAnimationFrame(quadro);
  }

  // Limite da vitrine: a página não carrega mais sozinha ao rolar; quem quer mais toca no botão.
  // O "Ver mais" do app.js fica escondido (destaques.css) e este botão, fora da grade, aciona ele.
  (function () {
    var grade = document.getElementById("grade"); if (!grade) return;
    var b = el("button", "botao violeta mais-achados"); b.type = "button"; b.hidden = true; grade.after(b);
    b.addEventListener("click", function () { var x = grade.querySelector(".ver-mais button"); if (x) x.click(); });
    function olhar() { var x = grade.querySelector(".ver-mais button"); b.hidden = !x; if (x) b.textContent = x.textContent; }
    new MutationObserver(olhar).observe(grade, { childList: true }); olhar();
  })();

  fetch("ofertas.json").then(function (r) { return r.json(); }).then(function (l) {
    l = l || [];
    if (tema) return escolher(l.filter(tema.filtro)).filter(function (s) { return s.lista.length >= 2; });
    return completar(escolher(l));
  }).then(function (sel) { montarBanner(sel); if (sel.length) montarMarcas(sel); }).catch(function () { montarBanner([]); });
})();
