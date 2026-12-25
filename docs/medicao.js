// Item 41: nomes padrão de eventos no GA4, sem mexer nos eventos antigos.
// Carregado pelo config.js. Envolve o gtag e, a partir do evento que o site já manda, envia também:
//   clique_rede (whatsapp) -> clique_whatsapp {posicao: flutuante | vitrine | topo | rodape | lista_links | texto}
//   search                 -> busca {termo}
//   filtro_*               -> filtro {tipo, valor}
// clique_comprar ganha "preco" (igual ao value). compartilhar e clique_oferta seguem como estão.
(function () {
  var original = window.gtag;
  if (!original) return;
  var pagina = document.body ? document.body.getAttribute("data-pagina") || "" : "";

  // Guarda de onde veio o último toque num link do WhatsApp (roda antes do clique_rede).
  var posicao = "texto";
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[data-link="whatsapp"]');
    if (a) posicao = a.closest("footer") ? "rodape" : a.closest(".heroi") ? "topo" : pagina === "links" ? "lista_links" : "texto";
  }, true);

  // E-mail ou telefone digitado na busca não vai para o Analytics.
  function limpar(t) {
    t = String(t || "");
    return /@|(\d[\s().-]*){8,}/.test(t) ? "(removido)" : t;
  }

  window.gtag = function (comando, evento, dados) {
    if (comando !== "event") return original.apply(this, arguments);
    var d = Object.assign({}, dados || {});
    if (evento === "search") d.search_term = limpar(d.search_term);
    if (evento === "clique_comprar") d.preco = d.value;
    original("event", evento, d);
    try {
      if (evento === "clique_rede" && d.rede === "whatsapp") {
        original("event", "clique_whatsapp", { posicao: d.local || posicao, pagina: d.pagina || pagina, origem: "site", destino: "grupo" });
      } else if (evento === "search") {
        original("event", "busca", { termo: d.search_term, pagina: pagina });
      } else if (/^filtro_/.test(evento)) {
        var tipo = evento.slice(7);
        var valor = tipo === "categoria" ? d.categoria : tipo === "preco" ? d.teto : tipo === "marca" ? d.marca : d.secao;
        original("event", "filtro", { tipo: tipo, valor: String(valor), pagina: d.pagina || pagina });
      }
    } catch (e) {}
  };
})();
