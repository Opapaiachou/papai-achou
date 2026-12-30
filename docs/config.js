// Links do Papai Achou. Troque "#" pelos links reais quando as contas estiverem criadas.
window.PAPAI_ACHOU = {
  whatsapp: "https://chat.whatsapp.com/DjBtUd5zrtuJMhDo0gltvJ",   // grupo de ofertas do WhatsApp
  telegram: "https://t.me/papaiachou",   // link do canal do Telegram
  instagram: "https://www.instagram.com/opapaiachou/",
  tiktok: "https://www.tiktok.com/@opapaiachou",
  // Google Analytics 4: cole aqui o "ID da métrica" (G-XXXXXXX). Vazio = sem medição.
  ga4: "",
  blackFriday: "2026-11-27T00:00:00-03:00",
  natal: "2026-12-25T00:00:00-03:00"
};
// Convite para o grupo do WhatsApp (botão fixo + convite na vitrine).
(function () { var s = document.createElement("script"); s.src = "convite.js?v=2"; s.defer = true; document.head.appendChild(s); })();
// Pop-up de cadastro "Ofertas exclusivas dos achados" (formulário do HubSpot).
(function () { var s = document.createElement("script"); s.src = "popup.js?v=4"; s.defer = true; document.head.appendChild(s); })();
// Eventos do GA4 (clique_whatsapp, busca, filtro).
(function () { var s = document.createElement("script"); s.src = "medicao.js?v=1"; s.defer = true; document.head.appendChild(s); })();
// Cupom da loja inteira no card (item 33).
(function () { var s = document.createElement("script"); s.src = "cupom-loja.js?v=1"; s.defer = true; document.head.appendChild(s); })();
// Código do achado no card e link para a página dele (itens 12 e 19).
(function () { var s = document.createElement("script"); s.src = "codigo-card.js?v=1"; s.defer = true; document.head.appendChild(s); })();
// Fim do Natal (28/12): tira gorro, luzinhas, neve e o link de Natal das páginas que ainda têm.
(function () {
  var s = document.createElement("style");
  s.textContent = ".topo::after,.heroi::before,.heroi::after{content:none!important}";
  document.head.appendChild(s);
  document.querySelectorAll('img[src*="-natal.png"]').forEach(function (i) { i.src = i.src.replace("-natal.png", ".png"); });
  document.querySelectorAll('link[rel="icon"]').forEach(function (l) { l.href = l.href.replace("-natal.png", ".png"); });
  document.querySelectorAll('a[href*="natal.html"]').forEach(function (a) { (a.closest("li") || a).remove(); });
})();
