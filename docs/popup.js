// Pop-up "Ofertas exclusivas dos achados" — cadastro no HubSpot (formulário "Achados do Papai").
// Carregado pelo config.js. Aparece após 25 s na página OU na 2ª visita (o que vier primeiro).
// Fechou: some por 7 dias. Cadastrou: nunca mais. Nenhum dado fica no site: o formulário é do HubSpot.
(function () {
  var HS = { region: "na1", portalId: "52453238", formId: "89df441d-48d3-4c20-a833-3ac005f482c7" };
  var LINK = "https://v896e.share.hsforms.com/2id9EHUjTTCCoMzrABfSCxw";
  var pagina = document.body ? document.body.getAttribute("data-pagina") : "";
  if (pagina === "central" || pagina === "links" || pagina === "privacidade") return;
  if (/^(1|sim)$/.test(new URLSearchParams(location.search).get("sem_popup") || "")) return;

  var DIA = 864e5, agora = Date.now();
  function ler(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function gravar(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  if (ler("papai_popup_cadastrado")) return;
  if (agora - Number(ler("papai_popup_fechado") || 0) < 7 * DIA) return;

  // Conta visitas (uma por sessão do navegador).
  var visitas = Number(ler("papai_visitas") || 0);
  try {
    if (!sessionStorage.getItem("papai_sessao")) {
      sessionStorage.setItem("papai_sessao", "1"); visitas += 1; gravar("papai_visitas", String(visitas));
    }
  } catch (e) {}

  function medir(evento, dados) {
    try { if (window.gtag) window.gtag("event", evento, Object.assign({ pagina: pagina }, dados || {})); } catch (e) {}
  }

  var aberto = false, fundo, caixa;
  function fechar(motivo) {
    if (!aberto) return;
    aberto = false; fundo.remove(); document.removeEventListener("keydown", tecla);
    document.documentElement.classList.remove("popup-aberto");
    if (motivo !== "cadastro") { gravar("papai_popup_fechado", String(Date.now())); medir("popup_fechado", { como: motivo }); }
  }
  function tecla(e) { if (e.key === "Escape") fechar("esc"); }

  function cadastrou() {
    gravar("papai_popup_cadastrado", "1");
    medir("cadastro_concluido", { origem: "popup" });
    caixa.querySelector(".pp-form").innerHTML =
      '<p class="pp-ok">✅ Pronto! Você vai receber os achados conferidos pelo Papai.</p>';
    setTimeout(function () { fechar("cadastro"); }, 3500);
  }

  function linkReserva() {
    var alvo = caixa.querySelector(".pp-form");
    alvo.innerHTML = '<a class="botao limao pp-botao" target="_blank" rel="noopener" href="' + LINK + '">Quero receber</a>';
    alvo.querySelector("a").addEventListener("click", function () {
      medir("popup_link_formulario"); gravar("papai_popup_fechado", String(Date.now()));
    });
  }

  function montarForm() {
    var alvo = caixa.querySelector(".pp-form");
    var feito = false;
    var tempo = setTimeout(function () { if (!feito) { medir("popup_embed_falhou"); linkReserva(); } }, 8000);
    function criar() {
      try {
        window.hbspt.forms.create({
          region: HS.region, portalId: HS.portalId, formId: HS.formId, target: "#pp-hs",
          submitText: "Quero receber",
          onFormReady: function () { feito = true; clearTimeout(tempo); },
          onFormSubmitted: cadastrou
        });
      } catch (e) { clearTimeout(tempo); linkReserva(); }
    }
    alvo.innerHTML = '<div id="pp-hs"><p class="pp-carregando">Carregando…</p></div>';
    if (window.hbspt && window.hbspt.forms) return criar();
    var s = document.createElement("script");
    s.src = "https://js.hsforms.net/forms/embed/v2.js"; s.charset = "utf-8";
    s.onload = criar; s.onerror = function () { clearTimeout(tempo); linkReserva(); };
    document.head.appendChild(s);
  }

  function abrir(gatilho) {
    if (aberto || ler("papai_popup_cadastrado")) return;
    aberto = true;
    var css = document.createElement("link"); css.rel = "stylesheet"; css.href = "popup.css?v=1";
    document.head.appendChild(css);
    fundo = document.createElement("div"); fundo.className = "pp-fundo";
    fundo.innerHTML =
      '<div class="pp-caixa" role="dialog" aria-modal="true" aria-labelledby="pp-titulo">' +
        '<button type="button" class="pp-x" aria-label="Fechar">×</button>' +
        '<div class="pp-topo"><img src="img/mascote.png" alt="" width="64" height="64">' +
        '<div><h2 id="pp-titulo">Ofertas exclusivas dos achados</h2>' +
        '<p>Receba os achados conferidos pelo Papai antes de todo mundo. Sem cilada, sem spam.</p></div></div>' +
        '<div class="pp-acao"><button type="button" class="botao limao pp-botao">Quero receber</button></div>' +
        '<div class="pp-form" hidden></div>' +
        '<p class="pp-legal">Só para maiores de 18 anos. Você pode se descadastrar quando quiser. ' +
        '<a href="privacidade.html" target="_blank" rel="noopener">Política de Privacidade</a></p>' +
      '</div>';
    caixa = fundo.querySelector(".pp-caixa");
    fundo.addEventListener("click", function (e) { if (e.target === fundo) fechar("fora"); });
    caixa.querySelector(".pp-x").addEventListener("click", function () { fechar("x"); });
    caixa.querySelector(".pp-botao").addEventListener("click", function () {
      medir("popup_quero_receber");
      caixa.querySelector(".pp-acao").remove();
      caixa.querySelector(".pp-form").hidden = false;
      montarForm();
    });
    document.addEventListener("keydown", tecla);
    document.body.appendChild(fundo);
    document.documentElement.classList.add("popup-aberto");
    caixa.querySelector(".pp-x").focus({ preventScroll: true });
    medir("popup_exibido", { gatilho: gatilho, visita: visitas });
  }

  if (visitas >= 2) setTimeout(function () { abrir("segunda_visita"); }, 6000);
  else setTimeout(function () { abrir("25s"); }, 25000);
})();
