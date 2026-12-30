// Páginas de campanha (saldao.html, ferias.html, voltaasaulas.html): escolhem os achados do tema em ofertas.json.
// Lido antes de app.js e destaques.js. O banner usa titulo/texto/foto/cats, no mesmo formato de CAMPANHAS (destaques.js).
(function () {
  var AULA = /mochila|lancheira|estojo|caderno|l[aá]pis|lapiseira|caneta|canetinha|marca[- ]?texto|apontador|borracha|\bcola\b|r[eé]gua|fich[aá]rio|material escolar|garrafa|squeeze|escolar|\bgiz\b|massinha|guache/i;
  var FORA_AULA = /caf[eé]|cozinha|delineador|carregamento|iphone|vestido|panela|\b2 ?l\b/i;
  var FERIAS = /praia|piscina|biqu[ií]ni|mai[oô]\b|sunga|b[oó]ia\b|chinelo|sand[aá]lia|papete|\bmala\b|viagem|mochila|cooler|t[eé]rmic|[oó]culos de sol|protetor solar|shorts?\b|bermuda|regata|brinquedo|boneca|carrinho|\bjogos?\b|quebra-cabe|\bbola\b|bon[eé]\b|camping|barraca|\blego\b|patins|patinete|bicicleta|skate|pel[uú]cia|saia|vestido/i;
  var FORA_FERIAS = /panela|\bfacas?\b|faqueiro|potes?\b|caf[eé]|legging|top t[eé]rmico|cal[cç]a|muay|p[aá]scoa|corinthians|palmeiras|flamengo|vasco|botafogo|pr[eé]-jogo|manga longa|escolar/i;
  var TEMAS = {
    saldao: { titulo: "Saldão ou cilada? O Papai conferiu", texto: "Só os maiores descontos de hoje, a partir de 40% OFF.", cats: [],
      filtro: function (o) { return o.preco_antigo > o.preco && (o.desconto || 0) >= 40; } },
    ferias: { titulo: "Férias com a criançada em casa", texto: "Brincar, viajar e refrescar. Confira o prazo no seu CEP.", cats: ["Crianças", "Moda", "Fitness"],
      filtro: function (o) { return o.categoria !== "Escola" && FERIAS.test(o.nome || "") && !FORA_FERIAS.test(o.nome); } },
    voltaasaulas: { titulo: "Volta às aulas sem susto na lista", texto: "Mochila, estojo, tênis e o que mais faltar. Confira o prazo no seu CEP.", cats: ["Escola", "Crianças"],
      filtro: function (o) { var n = o.nome || ""; return !FORA_AULA.test(n) && (o.categoria === "Escola" || AULA.test(n) || (/t[eê]nis/i.test(n) && /infantil|kids|junior|menin/i.test(n))); } }
  };
  var t = TEMAS[document.body.getAttribute("data-tema")];
  if (t) { t.foto = "img/papai-recorte.png"; window.PAPAI_TEMA = t; }
})();
