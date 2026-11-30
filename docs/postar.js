(function () {
  // Central de Postagem: leva as ofertas do robô para o grupo do WhatsApp em 2 toques,
  // pela tela de compartilhar do celular (caminho oficial, sem automação no WhatsApp).
  var CHAVE_FEITOS = "papaiAchouPostados";
  // Botão secundário: copia o texto, salva a foto no celular e abre o grupo: lá é só anexar a última foto e colar.
  var CANAL = "https://chat.whatsapp.com/DjBtUd5zrtuJMhDo0gltvJ";  // grupo de ofertas
  var IOS = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  var fotosProntas = {};
  var feitos = {};
  try { feitos = JSON.parse(localStorage.getItem(CHAVE_FEITOS) || "{}"); } catch (e) { feitos = {}; }
  var estado = { ofertas: [], filtro: "hoje" };
  var HOJE = new Date(Date.now() - 3 * 36e5).toISOString().slice(0, 10);
  function deHoje(o) { return o.data && new Date(new Date(o.data).getTime() - 3 * 36e5).toISOString().slice(0, 10) === HOJE; }
  var lista = document.getElementById("lista");
  var chips = document.getElementById("chips");
  var contagem = document.getElementById("contagem");

  function salvarFeitos() { try { localStorage.setItem(CHAVE_FEITOS, JSON.stringify(feitos)); } catch (e) {} }
  function moeda(v) { return Number(v).toLocaleString("pt-BR", { style: "currency", currency: "BRL" }); }
  function aviso(texto) {
    var t = document.createElement("div"); t.className = "toast"; t.setAttribute("role", "status"); t.textContent = texto;
    document.body.appendChild(t); setTimeout(function () { t.remove(); }, 3500);
  }
  function copiar(texto) {
    if (navigator.clipboard && navigator.clipboard.writeText) return navigator.clipboard.writeText(texto).catch(function () {});
    var ta = document.createElement("textarea"); ta.value = texto; document.body.appendChild(ta); ta.select();
    try { document.execCommand("copy"); } catch (e) {} ta.remove(); return Promise.resolve();
  }
  function marcar(o, valor) {
    if (valor) feitos[o.chave] = new Date().toISOString(); else delete feitos[o.chave];
    salvarFeitos(); montarFiltros(); desenhar();
  }

  function baixarFoto(o) {
    var url = o.foto_post || o.foto;
    if (!url) return Promise.resolve(null);
    if (fotosProntas[o.chave]) return Promise.resolve(fotosProntas[o.chave]);
    return fetch(url, { cache: "force-cache" }).then(function (r) {
      if (!r.ok) throw new Error("foto");
      return r.blob();
    }).then(function (b) {
      var arq = new File([b], "papai-achou.jpg", { type: b.type && b.type.indexOf("image") === 0 ? b.type : "image/jpeg" });
      fotosProntas[o.chave] = arq;
      return arq;
    }).catch(function () { return null; });
  }

  function abrirCanal() { setTimeout(function () { location.href = CANAL; }, 900); }

  // Botão secundário: copia o texto, guarda a foto no celular e abre o grupo.
  function prepararCanal(o, botao) {
    var texto = o.post || o.nome;
    copiar(texto);  // copia já no toque (o celular só deixa copiar durante o toque)
    var pronta = fotosProntas[o.chave];
    if (IOS && pronta && navigator.share && navigator.canShare && navigator.canShare({ files: [pronta] })) {
      // iPhone: abre o compartilhar só com a foto; toque em "Salvar Imagem" e o grupo abre em seguida.
      navigator.share({ files: [pronta] }).then(function () {
        marcar(o, true); aviso("Foto salva e texto copiado. Abrindo o grupo…"); abrirCanal();
      }).catch(function (erro) {
        if (erro && erro.name === "AbortError") return;
        aviso("Texto copiado. Use Baixar foto e depois abra o grupo.");
      });
      return;
    }
    botao.disabled = true; botao.textContent = "Salvando a foto…";
    baixarFoto(o).then(function (arquivo) {
      if (IOS && arquivo) {  // no iPhone o compartilhar precisa de um toque novo depois de baixar
        botao.disabled = false; botao.textContent = "✅ Foto pronta: toque de novo";
        return;
      }
      if (arquivo) {
        var link = document.createElement("a");
        link.href = URL.createObjectURL(arquivo); link.download = "papai-achou-" + Date.now() + ".jpg";
        document.body.appendChild(link); link.click(); link.remove();
        setTimeout(function () { URL.revokeObjectURL(link.href); }, 5000);
      }
      marcar(o, true);
      aviso(arquivo ? "Foto salva e texto copiado. Abrindo o grupo…" : "Texto copiado. Abrindo o grupo…");
      abrirCanal();
    }).finally(function () {
      if (botao.textContent === "Salvando a foto…") { botao.disabled = false; botao.textContent = "Abrir o grupo"; }
    });
  }

  function postar(o, botao) {
    var texto = o.post || o.nome;
    copiar(texto); // segurança: se o WhatsApp não puxar a legenda, é só colar
    botao.disabled = true; botao.textContent = "Preparando…";
    baixarFoto(o).then(function (arquivo) {
      var dados = { text: texto };
      if (arquivo && navigator.canShare && navigator.canShare({ files: [arquivo] })) dados.files = [arquivo];
      if (!navigator.share) {
        aviso("Texto copiado. Neste aparelho não dá para compartilhar direto: use Baixar foto.");
        return;
      }
      return navigator.share(dados).then(function () {
        marcar(o, true); aviso("Enviado! Marcado como postado.");
      }).catch(function (erro) {
        if (erro && erro.name === "AbortError") return;
        aviso("Não abriu o compartilhar. O texto já está copiado.");
      });
    }).finally(function () { botao.disabled = false; botao.textContent = "📲 Postar no grupo"; });
  }

  function cartao(o) {
    var li = document.createElement("li"); li.className = "post" + (feitos[o.chave] ? " feito" : "");
    li.id = "o-" + encodeURIComponent(o.chave);
    var foto = document.createElement("div"); foto.className = "foto";
    var img = document.createElement("img"); img.src = o.foto_post || o.foto; img.alt = ""; img.loading = "lazy";
    foto.appendChild(img);
    var tag = document.createElement("span"); tag.className = "loja-tag"; tag.textContent = o.plataforma || "Shopee"; foto.appendChild(tag);
    li.appendChild(foto);

    var corpo = document.createElement("div"); corpo.className = "corpo";
    var h2 = document.createElement("h2"); h2.textContent = o.nome; corpo.appendChild(h2);
    var linha = document.createElement("div"); linha.className = "linha";
    if (o.preco_antigo) { var ant = document.createElement("span"); ant.className = "antigo"; ant.textContent = moeda(o.preco_antigo); linha.appendChild(ant); }
    var atual = document.createElement("span"); atual.className = "atual"; atual.textContent = moeda(o.preco); linha.appendChild(atual);
    if (o.desconto) { var d = document.createElement("span"); d.textContent = "-" + Math.round(o.desconto) + "%"; linha.appendChild(d); }
    corpo.appendChild(linha);
    if (feitos[o.chave]) { var e = document.createElement("span"); e.className = "estado"; e.textContent = "✓ Postado"; corpo.appendChild(e); }

    var acoes = document.createElement("div"); acoes.className = "acoes";
    var b = document.createElement("button"); b.type = "button"; b.className = "botao principal"; b.textContent = "📲 Postar no grupo";
    b.addEventListener("click", function () { postar(o, b); });
    acoes.appendChild(b);
    var z = document.createElement("button"); z.type = "button"; z.className = "botao mini"; z.textContent = "Abrir o grupo";
    z.addEventListener("click", function () { prepararCanal(o, z); });
    acoes.appendChild(z);
    var c = document.createElement("button"); c.type = "button"; c.className = "botao mini"; c.textContent = "Copiar texto";
    c.addEventListener("click", function () { copiar(o.post || o.nome).then(function () { aviso("Texto copiado."); }); });
    acoes.appendChild(c);
    var f = document.createElement("a"); f.className = "botao mini"; f.textContent = "Baixar foto";
    f.href = o.foto_post || o.foto; f.download = "papai-achou.jpg"; f.target = "_blank"; f.rel = "noopener";
    acoes.appendChild(f);
    var m = document.createElement("button"); m.type = "button"; m.className = "botao mini";
    m.textContent = feitos[o.chave] ? "Desmarcar" : "Já postei";
    m.addEventListener("click", function () { marcar(o, !feitos[o.chave]); });
    acoes.appendChild(m);
    corpo.appendChild(acoes);
    li.appendChild(corpo);
    return li;
  }

  // Filtros: "Novas de hoje", "Para postar", "Todas" e uma por loja que existir nas ofertas (com a quantidade).
  function montarFiltros() {
    var porLoja = {};
    estado.ofertas.forEach(function (o) { var l = o.plataforma || "Shopee"; porLoja[l] = (porLoja[l] || 0) + 1; });
    var lojas = Object.keys(porLoja).sort(function (a, b) { return porLoja[b] - porLoja[a]; });
    var novas = estado.ofertas.filter(function (o) { return deHoje(o) && !feitos[o.chave]; }).length;
    var filtros = [["hoje", "Novas de hoje (" + novas + ")"], ["pendentes", "Para postar"], ["todas", "Todas (" + estado.ofertas.length + ")"]]
      .concat(lojas.map(function (l) { return [l, l + " (" + porLoja[l] + ")"]; }));
    chips.innerHTML = "";
    filtros.forEach(function (par) {
      var bt = document.createElement("button"); bt.type = "button"; bt.className = "chip"; bt.textContent = par[1];
      bt.setAttribute("aria-pressed", par[0] === estado.filtro ? "true" : "false");
      bt.addEventListener("click", function () {
        estado.filtro = par[0];
        chips.querySelectorAll(".chip").forEach(function (x) { x.setAttribute("aria-pressed", x === bt ? "true" : "false"); });
        desenhar();
      });
      chips.appendChild(bt);
    });
  }

  // Mistura (cross) de produtos: os mais novos e melhores primeiro, sem a mesma loja em sequência (quando houver
  // outra) e sem repetir a categoria dos últimos 3 cards.
  function pontos(o) {
    var p = Math.min(o.desconto || 0, 60);
    if (o.nota) p += (o.nota - 4) * 20;
    var prova = (o.avaliacoes || 0) + (o.vendas || 0);
    if (prova) p += Math.min(Math.log10(prova) * 5, 15);
    var dias = o.data ? (Date.now() - new Date(o.data).getTime()) / 864e5 : 3;
    return p - Math.max(dias, 0) * 40;  // mais novas primeiro
  }
  function misturar(lista) {
    var fila = lista.slice().sort(function (a, b) { return pontos(b) - pontos(a); }), resultado = [];
    function loja(o) { return o.plataforma || "Shopee"; }
    while (fila.length) {
      var ant = resultado[resultado.length - 1], rc = resultado.slice(-3), melhor = 0, nota = -1e9;
      var temOutra = ant && fila.some(function (o) { return loja(o) !== loja(ant); });
      for (var j = 0; j < fila.length; j++) {
        var c = fila[j];
        if (temOutra && loja(c) === loja(ant)) continue;
        var v = -j;
        rc.forEach(function (r) { if (r.categoria === c.categoria) v -= 40; });
        if (v > nota) { nota = v; melhor = j; }
      }
      resultado.push(fila.splice(melhor, 1)[0]);
    }
    return resultado;
  }

  function desenhar() {
    var itens = estado.ofertas.filter(function (o) {
      if (estado.filtro === "hoje") return deHoje(o) && !feitos[o.chave];
      if (estado.filtro === "pendentes") return !feitos[o.chave];
      if (estado.filtro === "todas") return true;
      return (o.plataforma || "Shopee") === estado.filtro;
    });
    contagem.textContent = itens.length + (itens.length === 1 ? " oferta" : " ofertas") +
      " · " + Object.keys(feitos).length + " já postadas neste celular";
    lista.innerHTML = "";
    misturar(itens).forEach(function (o) { lista.appendChild(cartao(o)); });
    destacar();
  }

  function destacar() {
    var alvo = decodeURIComponent((location.hash || "").slice(1));
    if (!alvo) return;
    var el = document.getElementById("o-" + encodeURIComponent(alvo));
    if (!el && estado.filtro !== "todas") { estado.filtro = "todas"; montarFiltros(); return desenhar(); }
    if (el) {
      el.classList.add("destaque"); el.scrollIntoView({ block: "center" });
      var o = estado.ofertas.filter(function (x) { return x.chave === alvo; })[0];
      if (o) baixarFoto(o);  // já deixa a foto pronta para o toque
    }
    else if (estado.ofertas.length && !destacar.avisou) {
      destacar.avisou = true;  // o robô manda no Telegram antes de o site atualizar (leva 1 a 2 minutos)
      aviso("Essa oferta ainda está chegando no site. Atualize a página em 2 minutinhos.");
    }
  }
  window.addEventListener("hashchange", desenhar);

  fetch("ofertas.json", { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (dados) {
    estado.ofertas = dados || [];
    if (!estado.ofertas.some(function (o) { return deHoje(o) && !feitos[o.chave]; })) estado.filtro = "pendentes";
    montarFiltros();
    desenhar();
  }).catch(function () { contagem.textContent = "Não consegui carregar as ofertas. Tente de novo em instantes."; });
})();
