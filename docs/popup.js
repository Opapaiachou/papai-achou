// Pop-up "Ofertas exclusivas dos achados" — cadastro direto no HubSpot (formulário "Achados do Papai"),
// com os campos dentro do próprio pop-up: nada de abrir outra página.
// Carregado pelo config.js. Aparece após 25 s na página OU na 2ª visita (o que vier primeiro).
// Fechou: some por 7 dias. Cadastrou: nunca mais. Nenhum dado fica no site: vai direto para o HubSpot
// (API oficial de envio de formulários). Se o HubSpot recusar, mostra o link do formulário como reserva.
(function () {
  var PORTAL = "52453238", FORM = "89df441d-48d3-4c20-a833-3ac005f482c7";
  var API = "https://api.hsforms.com/submissions/v3/integration/submit/" + PORTAL + "/" + FORM;
  var LINK = "https://v896e.share.hsforms.com/2id9EHUjTTCCoMzrABfSCxw";
  var PRA_QUEM = ["Presente", "Filhos", "Família", "Casa", "Ele mesmo"];
  var ROTULO_PRA = { "Ele mesmo": "Pra mim" };
  var CATEGORIAS = ["Crianças", "Casa e cozinha", "Tecnologia", "Moda", "Beleza", "Fitness", "Gamer", "Escola"];
  var TEXTO_CONSENTIMENTO = "Tenho 18 anos ou mais e aceito receber os achados do Papai Achou por e-mail. Posso cancelar quando quiser.";

  var pagina = document.body ? document.body.getAttribute("data-pagina") : "";
  if (pagina === "central" || pagina === "links" || pagina === "privacidade") return;
  if (/^(1|sim)$/.test(new URLSearchParams(location.search).get("sem_popup") || "")) return;

  var DIA = 864e5, agora = Date.now();
  function ler(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function gravar(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  if (ler("papai_popup_cadastrado")) return;
  if (agora - Number(ler("papai_popup_fechado") || 0) < 7 * DIA) return;

  var visitas = Number(ler("papai_visitas") || 0);
  try {
    if (!sessionStorage.getItem("papai_sessao")) {
      sessionStorage.setItem("papai_sessao", "1"); visitas += 1; gravar("papai_visitas", String(visitas));
    }
  } catch (e) {}

  function medir(evento, dados) {
    try { if (window.gtag) window.gtag("event", evento, Object.assign({ pagina: pagina }, dados || {})); } catch (e) {}
  }
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function chips(nome, lista, rotulos) {
    return lista.map(function (v) {
      return '<label class="pp-chip"><input type="radio" name="' + nome + '" value="' + esc(v) + '"><span>' +
        esc((rotulos && rotulos[v]) || v) + "</span></label>";
    }).join("");
  }
  function cookie(n) { var m = document.cookie.match(new RegExp("(?:^|; )" + n + "=([^;]*)")); return m ? m[1] : ""; }

  var aberto = false, fundo, caixa;
  function fechar(motivo) {
    if (!aberto) return;
    aberto = false; fundo.remove(); document.removeEventListener("keydown", tecla);
    document.documentElement.classList.remove("popup-aberto");
    if (motivo !== "cadastro") { gravar("papai_popup_fechado", String(Date.now())); medir("popup_fechado", { como: motivo }); }
  }
  function tecla(e) { if (e.key === "Escape") fechar("esc"); }

  function sucesso(primeiroNome) {
    gravar("papai_popup_cadastrado", "1");
    medir("cadastro_concluido", { origem: "popup" });
    caixa.querySelector(".pp-corpo").innerHTML =
      '<div class="pp-ok"><b>✅ Pronto' + (primeiroNome ? ", " + esc(primeiroNome) : "") + "!</b><br>" +
      "Você vai receber os achados conferidos pelo Papai. Dá uma olhada no seu e-mail: " +
      "a mensagem de boas-vindas chega em alguns minutos (se não aparecer, confira o lixo eletrônico).</div>";
    setTimeout(function () { fechar("cadastro"); }, 6000);
  }

  function reserva(form) {
    medir("popup_envio_falhou");
    var aviso = form.querySelector(".pp-erro");
    aviso.innerHTML = 'Não conseguimos enviar agora. <a href="' + LINK + '" target="_blank" rel="noopener">Toque aqui para se cadastrar</a>.';
    aviso.hidden = false;
  }

  function enviar(form) {
    var d = new FormData(form);
    var erro = form.querySelector(".pp-erro");
    erro.hidden = true;
    if (d.get("site")) return; // armadilha para robô
    var email = String(d.get("email") || "").trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) { erro.textContent = "Confira o seu e-mail."; erro.hidden = false; return; }
    if (!d.get("aceite")) { erro.textContent = "Para receber, marque a caixinha de confirmação."; erro.hidden = false; return; }
    var nome = String(d.get("nome") || "").trim().slice(0, 60);
    var zap = String(d.get("whatsapp") || "").replace(/\D/g, "");
    var campos = [{ objectTypeId: "0-1", name: "email", value: email },
                  { objectTypeId: "0-1", name: "consentimento_ofertas", value: "true" }];
    if (nome) campos.push({ objectTypeId: "0-1", name: "firstname", value: nome });
    if (zap.length >= 10) campos.push({ objectTypeId: "0-1", name: "phone", value: "+55" + zap.replace(/^55/, "") });
    if (d.get("pra")) campos.push({ objectTypeId: "0-1", name: "pra_quem_compra", value: d.get("pra") });
    if (d.get("cat")) campos.push({ objectTypeId: "0-1", name: "categoria_favorita", value: d.get("cat") });
    var ctx = { pageUri: location.href, pageName: document.title };
    if (cookie("hubspotutk")) ctx.hutk = cookie("hubspotutk");
    var botao = form.querySelector("button[type=submit]");
    botao.disabled = true; botao.textContent = "Enviando…";
    fetch(API, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ submittedAt: Date.now(), fields: campos, context: ctx,
        legalConsentOptions: { consent: { consentToProcess: true, text: TEXTO_CONSENTIMENTO } } })
    }).then(function (r) {
      if (r.ok) return sucesso(nome.split(" ")[0]);
      botao.disabled = false; botao.textContent = "Quero receber";
      return r.json().then(function (j) {
        var t = JSON.stringify(j || {});
        if (/INVALID_EMAIL|email/i.test(t) && !/RECAPTCHA/i.test(t)) { erro.textContent = "Confira o seu e-mail."; erro.hidden = false; }
        else reserva(form);
      }).catch(function () { reserva(form); });
    }).catch(function () { botao.disabled = false; botao.textContent = "Quero receber"; reserva(form); });
  }

  function abrir(gatilho) {
    if (aberto || ler("papai_popup_cadastrado")) return;
    aberto = true;
    var css = document.createElement("link"); css.rel = "stylesheet"; css.href = "popup.css?v=2";
    document.head.appendChild(css);
    fundo = document.createElement("div"); fundo.className = "pp-fundo";
    fundo.innerHTML =
      '<div class="pp-caixa" role="dialog" aria-modal="true" aria-labelledby="pp-titulo">' +
        '<button type="button" class="pp-x" aria-label="Fechar">×</button>' +
        '<div class="pp-topo"><img src="img/mascote.png" alt="" width="64" height="64">' +
        '<div><h2 id="pp-titulo">Ofertas exclusivas dos achados</h2>' +
        "<p>Receba os achados conferidos pelo Papai antes de todo mundo. Sem cilada, sem spam.</p></div></div>" +
        '<div class="pp-corpo"><form class="pp-form" novalidate>' +
          '<label class="pp-campo"><span>Seu melhor e-mail*</span><input type="email" name="email" autocomplete="email" inputmode="email" required placeholder="voce@email.com"></label>' +
          '<div class="pp-dupla">' +
            '<label class="pp-campo"><span>Nome</span><input type="text" name="nome" autocomplete="given-name" placeholder="Como te chamo?"></label>' +
            '<label class="pp-campo"><span>WhatsApp <i>(opcional)</i></span><input type="tel" name="whatsapp" autocomplete="tel-national" inputmode="tel" placeholder="(11) 90000-0000"></label>' +
          "</div>" +
          '<fieldset class="pp-grupo"><legend>Pra quem você mais compra?</legend>' + chips("pra", PRA_QUEM, ROTULO_PRA) + "</fieldset>" +
          '<fieldset class="pp-grupo"><legend>O que mais te interessa?</legend>' + chips("cat", CATEGORIAS) + "</fieldset>" +
          '<label class="pp-aceite"><input type="checkbox" name="aceite" value="1"><span>' + esc(TEXTO_CONSENTIMENTO) + "</span></label>" +
          '<input class="pp-armadilha" type="text" name="site" tabindex="-1" autocomplete="off" aria-hidden="true">' +
          '<p class="pp-erro" role="alert" hidden></p>' +
          '<button type="submit" class="pp-botao">Quero receber</button>' +
        "</form></div>" +
        '<p class="pp-legal">🔒 Seus dados ficam só com o Papai Achou e você sai quando quiser. ' +
        '<a href="privacidade.html" target="_blank" rel="noopener">Política de Privacidade</a></p>' +
      "</div>";
    caixa = fundo.querySelector(".pp-caixa");
    fundo.addEventListener("click", function (e) { if (e.target === fundo) fechar("fora"); });
    caixa.querySelector(".pp-x").addEventListener("click", function () { fechar("x"); });
    var form = caixa.querySelector("form");
    form.addEventListener("submit", function (e) { e.preventDefault(); enviar(form); });
    var comecou = false;
    form.addEventListener("input", function () { if (!comecou) { comecou = true; medir("popup_comecou"); } });
    document.addEventListener("keydown", tecla);
    document.body.appendChild(fundo);
    document.documentElement.classList.add("popup-aberto");
    medir("popup_exibido", { gatilho: gatilho, visita: visitas });
  }

  if (visitas >= 2) setTimeout(function () { abrir("segunda_visita"); }, 6000);
  else setTimeout(function () { abrir("25s"); }, 25000);
})();
