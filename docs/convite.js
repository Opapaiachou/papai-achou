// Convite para o grupo do WhatsApp: botão fixo e convite no meio da vitrine.
// Carregado pelo config.js em todas as páginas. Quem veio do grupo (utm_source=whatsapp) não vê.
(function () {
  var cfg = window.PAPAI_ACHOU || {};
  var link = cfg.whatsapp && cfg.whatsapp !== "#" ? cfg.whatsapp : "";
  var pagina = document.body ? document.body.getAttribute("data-pagina") : "";
  var veio = /whatsapp/i.test(new URLSearchParams(location.search).get("utm_source") || "");
  if (!link || veio || pagina === "central" || pagina === "links") return;
  var hoje = new Date(Date.now() - 3 * 36e5).toISOString().slice(0, 10);
  function medir(local) {
    try { if (window.gtag) window.gtag("event", "clique_rede", { rede: "whatsapp", local: local, pagina: pagina }); } catch (e) {}
  }
  var css = document.createElement("link"); css.rel = "stylesheet"; css.href = "convite.css?v=1";
  document.head.appendChild(css);

  var fechado = false;
  try { fechado = localStorage.getItem("papai_convite_fechado") === hoje; } catch (e) {}
  if (!fechado) setTimeout(function () {
    var f = document.createElement("div"); f.className = "grupo-flutuante";
    f.innerHTML = '<a target="_blank" rel="noopener" href="' + link + '"><span aria-hidden="true">💬</span> Grupo de ofertas no WhatsApp</a>' +
      '<button type="button" aria-label="Fechar convite">×</button>';
    f.querySelector("a").addEventListener("click", function () { medir("flutuante"); });
    f.querySelector("button").addEventListener("click", function () {
      f.remove(); try { localStorage.setItem("papai_convite_fechado", hoje); } catch (e) {}
    });
    document.body.appendChild(f);
  }, 4000);

  function noMeio() {
    var grade = document.getElementById("grade");
    if (!grade || grade.querySelector(".convite-grupo")) return;
    var cartoes = grade.querySelectorAll("li.cartao");
    if (cartoes.length < 12) return;
    var el = document.createElement("li"); el.className = "convite-grupo";
    el.innerHTML = '<span class="ic" aria-hidden="true">💬</span><div><h2>Receba os achados no seu WhatsApp</h2>' +
      '<p>O Papai manda as melhores ofertas do dia no grupo. É de graça e você sai quando quiser.</p></div>' +
      '<a class="botao limao" target="_blank" rel="noopener" href="' + link + '">Entrar no grupo</a>';
    el.querySelector("a").addEventListener("click", function () { medir("vitrine"); });
    cartoes[7].after(el);
  }
  function iniciar() {
    var grade = document.getElementById("grade");
    if (!grade) return;
    new MutationObserver(function () { noMeio(); }).observe(grade, { childList: true });
    noMeio();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", iniciar); else iniciar();
})();
