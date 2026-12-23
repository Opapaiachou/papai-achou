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
  var css = document.createElement("link"); css.rel = "stylesheet"; css.href = "convite.css?v=2";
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
    semCobrir(f);
  }, 4000);

  // Item 8: o botão flutuante some enquanto estaria por cima de um "Comprar" (ou do compartilhar) e volta em seguida.
  function semCobrir(f) {
    var pendente = false;
    function conferir() {
      pendente = false;
      // offset* ignora a animação de entrada: é a posição final do botão na tela.
      var topo = f.offsetTop - 6, base = f.offsetTop + f.offsetHeight + 6;
      var esq = f.offsetLeft - 6, dir = f.offsetLeft + f.offsetWidth + 6;
      var cobre = Array.prototype.some.call(document.querySelectorAll(".acoes .botao, .acoes .compartilhar"), function (b) {
        var r = b.getBoundingClientRect();
        return r.bottom > topo && r.top < base && r.right > esq && r.left < dir;
      });
      f.classList.toggle("escondido", cobre);
    }
    function agendar() { if (!pendente) { pendente = true; requestAnimationFrame(conferir); } }
    window.addEventListener("scroll", agendar, { passive: true });
    window.addEventListener("resize", agendar);
    // Cards redesenhados (busca, filtros) ou fotos carregando mudam a posição dos botões.
    if (window.ResizeObserver) new ResizeObserver(agendar).observe(document.body);
    var grade = document.getElementById("grade");
    if (grade) new MutationObserver(agendar).observe(grade, { childList: true });
    conferir();
  }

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
