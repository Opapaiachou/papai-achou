// Item 12: página de um achado (achado.html?c=<código>). Só usa dados do ofertas.json: nada de motivo inventado.
(function () {
  function $(id) { return document.getElementById(id); }
  function el(tag, classe, texto) { var e = document.createElement(tag); if (classe) e.className = classe; if (texto != null) e.textContent = texto; return e; }
  function moeda(v) { return Number(v).toLocaleString("pt-BR", { style: "currency", currency: "BRL" }); }
  function data(o) { var d = new Date(o.data || ""); return isNaN(d) ? "" : d.toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit" }); }
  function medir(evento, d) { try { window.gtag("event", evento, d); } catch (e) {} }
  function nota(o) {
    var n = Number(o.nota), c = Math.round(Number(o.avaliacoes));
    if (!(n > 0 && n <= 5) || !(c >= 1)) return "";
    return "★ " + n.toLocaleString("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + " · " +
      c.toLocaleString("pt-BR") + (c === 1 ? " avaliação" : " avaliações") + " na " + o.plataforma;
  }
  function cartao(o, principal) {
    var li = el("li", "cartao"), foto = el("div", "foto"), info = el("div", "info");
    var destino = "achado.html?c=" + encodeURIComponent(o.curto);
    if (o.foto) {
      var img = el("img"); img.src = o.foto; img.alt = o.nome; if (!principal) img.loading = "lazy";
      img.onerror = function () { img.remove(); foto.appendChild(el("span", "sem-foto", "papai achou")); };
      foto.appendChild(img);
    }
    foto.appendChild(el("span", "loja-tag", o.plataforma));
    if (!principal) { var h3 = el("h3"), t = el("a", "", o.nome); t.href = destino; h3.appendChild(t); info.appendChild(h3); }
    var precos = el("div", "precos");
    if (o.preco_antigo) precos.appendChild(el("span", "antigo", moeda(o.preco_antigo)));
    precos.appendChild(el("span", "atual", moeda(o.preco)));
    if (o.desconto >= 5) precos.appendChild(el("span", "selo", "-" + Math.round(o.desconto) + "%"));
    info.appendChild(precos);
    if (data(o)) info.appendChild(el("p", "checado", "✓ Checado em " + data(o)));
    info.appendChild(el("p", "codigo", "Código " + o.curto));
    var acoes = el("div", "acoes"), a = el("a", "botao violeta", "Comprar");
    a.href = o.link; a.target = "_blank"; a.rel = "noopener sponsored";
    a.setAttribute("aria-label", "Comprar " + o.nome + " em " + o.plataforma);
    a.addEventListener("click", function () {
      medir("clique_comprar", { loja: o.plataforma, categoria: o.categoria || "", produto: o.nome.slice(0, 90),
        value: Number(o.preco) || 0, currency: "BRL", desconto: Math.round(o.desconto || 0), pagina: "achado" });
    });
    acoes.appendChild(a); info.appendChild(acoes);
    li.appendChild(foto); li.appendChild(info);
    return li;
  }
  function motivos(o) {
    var r = [];
    if (o.preco_antigo && o.desconto >= 5) r.push(Math.round(o.desconto) + "% abaixo do preço \"de\" informado pela loja (" + moeda(o.preco_antigo) + ").");
    if (o.preco_mercado && o.preco_mercado - o.preco >= 1) r.push("Mais barato que na " + (o.loja_mercado || "outra loja") + ", onde o preço visto foi " + moeda(o.preco_mercado) + ".");
    if (nota(o)) r.push("Avaliação de quem comprou: " + nota(o) + ".");
    if (o.vendas) r.push(Number(o.vendas).toLocaleString("pt-BR") + " vendidos na " + o.plataforma + ".");
    r.push("Preço conferido" + (data(o) ? " em " + data(o) : "") + ". Pode mudar na loja, confira antes de pagar.");
    return r;
  }
  fetch("ofertas.json", { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (lista) {
    // Mesma regra da vitrine: desconto acima de 70% em marca da Awin não aparece.
    lista = lista.filter(function (o) { return o.curto && !(/awin1\.com/.test(o.link || "") && o.desconto > 70); });
    var cod = (new URLSearchParams(location.search).get("c") || "").trim().toLowerCase();
    var o = lista.filter(function (x) { return x.curto === cod; })[0];
    var outros = lista.filter(function (x) { return x !== o; });
    medir("ver_achado", { codigo: cod.slice(0, 12), encontrado: !!o, loja: o ? o.plataforma : "" });
    if (o) {
      document.title = o.nome.slice(0, 60) + " | Papai Achou";
      $("titulo-achado").textContent = o.nome;
      $("principal").appendChild(cartao(o, true));
      motivos(o).forEach(function (t) { $("motivos").appendChild(el("li", "", t)); });
      $("porque").hidden = false;
      // Parecidos: mesma categoria, preço mais próximo primeiro.
      outros = outros.filter(function (x) { return x.categoria === o.categoria; })
        .sort(function (a, b) { return Math.abs(a.preco - o.preco) - Math.abs(b.preco - o.preco); });
    } else {
      $("titulo-achado").textContent = "Esse achado já saiu";
      $("saiu").hidden = false;
      $("titulo-parecidos").textContent = "Achados de hoje";
      outros.sort(function (a, b) { return (b.data || "").localeCompare(a.data || ""); });
    }
    outros.slice(0, 8).forEach(function (x) { $("grade").appendChild(cartao(x, false)); });
    $("titulo-parecidos").hidden = !outros.length;
  }).catch(function () {
    $("titulo-achado").textContent = "Não deu para abrir o achado";
  });
})();
