// Item 33: cupom da loja inteira no card. Carregado pelo config.js.
// Vale só o cupom sem restrição: título com "em todo o site" (ou parecido) ou "geral": true no cupons.json.
// Card que já tem cupom do próprio produto (app.js) fica como está.
(function () {
  var grade = document.getElementById("grade");
  if (!grade) return;
  var LOJA_TODA = /\b(todo o site|site todo|toda a loja|loja toda|em qualquer (produto|compra)|em todos os produtos)\b/i;
  fetch("cupons.json", { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (lista) {
    var hoje = new Date(Date.now() - 3 * 36e5).toISOString().slice(0, 10), porLoja = {}, tem = false;
    lista.forEach(function (c) {
      if (c.cupom && (!c.ate || c.ate >= hoje) && (c.geral === true || LOJA_TODA.test(c.titulo || "")) && !porLoja[c.marca]) { porLoja[c.marca] = c; tem = true; }
    });
    if (!tem) return;
    function marcar() {
      grade.querySelectorAll(".cartao").forEach(function (card) {
        var tag = card.querySelector(".loja-tag"), acoes = card.querySelector(".acoes");
        var c = tag && porLoja[tag.textContent];
        if (!c || !acoes || card.querySelector(".cupom-produto")) return;
        var p = document.createElement("p"); p.className = "cupom-produto";
        p.style.cssText = "margin:.25rem 0 .5rem;font-size:.85rem;font-weight:700;color:#5B2EFF";
        p.textContent = "🎟️ Cupom da loja: " + c.cupom + (c.ate ? " (até " + c.ate.slice(8, 10) + "/" + c.ate.slice(5, 7) + ")" : "");
        acoes.parentNode.insertBefore(p, acoes);
        acoes.querySelector("a.botao").addEventListener("click", function () {
          try { navigator.clipboard.writeText(c.cupom).then(function () { p.textContent = "🎟️ Cupom " + c.cupom + " copiado ✓"; }, function () {}); } catch (e) {}
        });
      });
    }
    new MutationObserver(marcar).observe(grade, { childList: true });
    marcar();
  }).catch(function () {});
})();
