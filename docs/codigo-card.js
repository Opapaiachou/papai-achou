// Itens 12 e 19: código do achado no card (o mesmo de /o/<código>) e título levando à página do achado.
// Carregado pelo config.js. Acha a oferta pelo link do botão Comprar.
(function () {
  var grade = document.getElementById("grade"), busca = document.getElementById("busca");
  if (!grade || document.body.getAttribute("data-pagina") === "achado") return;
  fetch("ofertas.json", { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (lista) {
    var porLink = {}, porCodigo = {};
    lista.forEach(function (o) { if (o.curto) porLink[o.link] = porCodigo[o.curto] = o; });
    function pagina(o) { return "achado.html?c=" + encodeURIComponent(o.curto); }
    function marcar() {
      grade.querySelectorAll(".cartao").forEach(function (card) {
        var comprar = card.querySelector(".acoes a.botao"), h3 = card.querySelector("h3"), acoes = card.querySelector(".acoes");
        var o = comprar && porLink[comprar.getAttribute("href")];
        if (!o || !h3 || card.querySelector(".codigo")) return;
        var a = document.createElement("a"); a.href = pagina(o); a.textContent = h3.textContent;
        a.style.cssText = "color:inherit;text-decoration:none";
        h3.textContent = ""; h3.appendChild(a);
        var p = document.createElement("p"); p.className = "codigo";
        p.style.cssText = "margin:0;font-size:12px;color:#4B5563";
        p.textContent = "Código " + o.curto;
        acoes.parentNode.insertBefore(p, acoes);
      });
    }
    new MutationObserver(marcar).observe(grade, { childList: true });
    marcar();
    // Quem digita o código inteiro na busca ganha o atalho para o achado.
    if (!busca) return;
    var atalho = document.createElement("a"); atalho.className = "botao violeta"; atalho.hidden = true;
    atalho.style.alignSelf = "flex-start";
    busca.parentNode.insertBefore(atalho, busca.nextSibling);
    busca.addEventListener("input", function () {
      var o = porCodigo[busca.value.trim().toLowerCase()];
      atalho.hidden = !o; atalho.style.display = o ? "" : "none";
      if (o) { atalho.href = pagina(o); atalho.textContent = "Abrir o achado " + o.curto; }
    });
    atalho.style.display = "none";
  }).catch(function () {});
})();
