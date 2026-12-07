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
    salvarFeitos(); montarFiltros(); desenhar(); desenharFila();
  }

  // Imagem do post: SEMPRE o CARTÃO do Papai Achou (logo, loja, selo, de/por). Padrão de 07/12: produto sem
  // cartão não aparece aqui (nada é compartilhado com a foto crua do produto).
  function imagemDe(o) { return o.foto_card; }
  function temCartao(o) { return !!(o && o.foto_card); }
  function baixarFoto(o) {
    var urls = [o.foto_card].filter(Boolean);
    if (!urls.length) return Promise.resolve(null);
    if (fotosProntas[o.chave]) return Promise.resolve(fotosProntas[o.chave]);
    function tenta(i) {
      if (i >= urls.length) return Promise.resolve(null);
      return fetch(urls[i], { cache: "force-cache" }).then(function (r) {
        if (!r.ok) throw new Error("foto");
        return r.blob();
      }).then(function (b) {
        var arq = new File([b], "papai-achou.jpg", { type: b.type && b.type.indexOf("image") === 0 ? b.type : "image/jpeg" });
        fotosProntas[o.chave] = arq;
        return arq;
      }).catch(function () { return tenta(i + 1); });
    }
    return tenta(0);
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

  function cartao(o, prefixo) {
    var li = document.createElement("li"); li.className = "post" + (feitos[o.chave] ? " feito" : "");
    li.id = (prefixo || "o-") + encodeURIComponent(o.chave);
    var foto = document.createElement("div"); foto.className = "foto";
    var img = document.createElement("img"); img.src = imagemDe(o); img.alt = ""; img.loading = "lazy";
    foto.appendChild(img);
    var tag = document.createElement("span"); tag.className = "loja-tag"; tag.textContent = o.plataforma || "Shopee"; foto.appendChild(tag);
    li.appendChild(foto);

    var corpo = document.createElement("div"); corpo.className = "corpo";
    var h2 = document.createElement("h2"); h2.textContent = o.nome; corpo.appendChild(h2);
    var linha = document.createElement("div"); linha.className = "linha";
    if (o.preco_antigo) { var ant = document.createElement("span"); ant.className = "antigo"; ant.textContent = moeda(o.preco_antigo); linha.appendChild(ant); }
    var atual = document.createElement("span"); atual.className = "atual"; atual.textContent = moeda(o.preco); linha.appendChild(atual);
    if (o.preco_cheio) { var oc = document.createElement("span"); oc.className = "original"; oc.textContent = "Original de marca"; linha.appendChild(oc); }
    if (o.desconto && !o.preco_cheio) { var d = document.createElement("span"); d.textContent = "-" + Math.round(o.desconto) + "%"; linha.appendChild(d); }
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
    f.href = imagemDe(o); f.download = "papai-achou.jpg"; f.target = "_blank"; f.rel = "noopener";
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
    var comDesc = estado.ofertas.filter(function (o) { return !o.preco_cheio && (o.desconto || 0) > 0; }).length;
    var cheios = estado.ofertas.filter(function (o) { return o.preco_cheio; }).length;
    var filtros = [["hoje", "Novas de hoje (" + novas + ")"], ["pendentes", "Para postar"], ["todas", "Todas (" + estado.ofertas.length + ")"],
      ["desconto", "🔥 Com desconto (" + comDesc + ")"], ["cheio", "🏷️ Preço cheio (" + cheios + ")"]]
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
    var p = o.preco_cheio ? 30 : Math.min(o.desconto || 0, 60);  // preço cheio entra no meio, para variar
    if (o.nota) p += (o.nota - 4) * 20;
    var prova = (o.avaliacoes || 0) + (o.vendas || 0);
    if (prova) p += Math.min(Math.log10(prova) * 5, 15);
    var dias = o.data ? (Date.now() - new Date(o.data).getTime()) / 864e5 : 3;
    return p - Math.max(dias, 0) * 40;  // mais novas primeiro
  }
  // Rodízio de lojas: a próxima vaga vai para a melhor oferta de uma loja que não apareceu nos últimos cards
  // (até 12 lojas para trás), assim todas as marcas aparecem logo no começo da lista.
  function misturar(lista) {
    var fila = lista.slice().sort(function (a, b) { return pontos(b) - pontos(a); }), resultado = [];
    function loja(o) { return o.plataforma || "Shopee"; }
    while (fila.length) {
      var restantes = {};
      fila.forEach(function (o) { restantes[loja(o)] = true; });
      var janela = Math.min(12, Object.keys(restantes).length - 1), recentes = {};
      resultado.slice(-Math.max(janela, 0) || resultado.length + 1).forEach(function (o) { recentes[loja(o)] = true; });
      if (janela <= 0) recentes = {};
      var rc = resultado.slice(-3), melhor = -1, nota = -1e9;
      for (var j = 0; j < fila.length; j++) {
        var c = fila[j];
        if (recentes[loja(c)]) continue;
        var v = -j;
        rc.forEach(function (r) { if (r.categoria === c.categoria) v -= 40; });
        if (v > nota) { nota = v; melhor = j; }
      }
      resultado.push(fila.splice(melhor < 0 ? 0 : melhor, 1)[0]);
    }
    return resultado;
  }

  function desenhar() {
    var itens = estado.ofertas.filter(function (o) {
      if (estado.filtro === "hoje") return deHoje(o) && !feitos[o.chave];
      if (estado.filtro === "pendentes") return !feitos[o.chave];
      if (estado.filtro === "todas") return true;
      if (estado.filtro === "desconto") return !o.preco_cheio && (o.desconto || 0) > 0;
      if (estado.filtro === "cheio") return !!o.preco_cheio;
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
  // ---------- Fila do grupo (dados/grupo.json, montada pelo robô) ----------
  var FILA_URL = "https://raw.githubusercontent.com/Opapaiachou/papai-achou/main/dados/grupo.json?t=";
  var fila = null;
  var blocoPedido = new URLSearchParams(location.search).get("bloco");
  var caixaBlocos = document.getElementById("fila-blocos");
  var resumo = document.getElementById("fila-resumo");
  var DIAS = ["dom", "seg", "ter", "qua", "qui", "sex", "sáb"];

  function trocarAba(qual) {
    ["fila", "todas"].forEach(function (n) {
      document.getElementById(n).hidden = n !== qual;
      document.getElementById("aba-" + n).setAttribute("aria-selected", n === qual ? "true" : "false");
    });
  }
  document.getElementById("aba-fila").addEventListener("click", function () { trocarAba("fila"); });
  document.getElementById("aba-todas").addEventListener("click", function () { trocarAba("todas"); });

  function horaBloco(b) { return new Date(fila.data + "T" + b.hora + ":00-03:00"); }
  function situacao(b) {
    var min = (Date.now() - horaBloco(b).getTime()) / 6e4;
    if (min < -30) return "depois";
    if (min <= 90) return "agora";
    return "passou";
  }
  function chaveLista(b) { return "lista-" + fila.data + "-" + b.id; }
  function contarFeitos(b) {
    if (b.tipo === "lista") return { feitos: feitos[chaveLista(b)] ? 1 : 0, total: b.itens.length ? 1 : 0 };
    return { feitos: b.itens.filter(function (o) { return feitos[o.chave]; }).length, total: b.itens.length };
  }
  function faltaTexto(ms) {
    var m = Math.round(ms / 6e4), h = Math.floor(m / 60);
    return h ? h + "h" + String(m % 60).padStart(2, "0") : m + " min";
  }

  function postarLista(b, botao) {
    copiar(b.texto);
    if (!navigator.share) { aviso("Texto copiado. Abra o grupo e cole."); return; }
    botao.disabled = true;
    navigator.share({ text: b.texto }).then(function () {
      feitos[chaveLista(b)] = new Date().toISOString(); salvarFeitos(); desenharFila(); aviso("Lista enviada! Marcada como postada.");
    }).catch(function (erro) {
      if (!erro || erro.name !== "AbortError") aviso("Não abriu o compartilhar. O texto já está copiado.");
    }).finally(function () { botao.disabled = false; });
  }

  function corpoLista(b, dentro) {
    var mini = document.createElement("div"); mini.className = "miniaturas";
    b.itens.forEach(function (o) { var i = document.createElement("img"); i.src = imagemDe(o); i.alt = ""; i.loading = "lazy"; mini.appendChild(i); });
    dentro.appendChild(mini);
    var pre = document.createElement("div"); pre.className = "lista-texto"; pre.textContent = b.texto; dentro.appendChild(pre);
    var acoes = document.createElement("div"); acoes.className = "acoes-lista";
    var p = document.createElement("button"); p.type = "button"; p.className = "botao principal"; p.textContent = "📲 Postar lista no grupo";
    p.addEventListener("click", function () { postarLista(b, p); }); acoes.appendChild(p);
    var c = document.createElement("button"); c.type = "button"; c.className = "botao mini"; c.textContent = "Copiar texto";
    c.addEventListener("click", function () { copiar(b.texto).then(function () { aviso("Texto copiado."); }); }); acoes.appendChild(c);
    var g = document.createElement("button"); g.type = "button"; g.className = "botao mini"; g.textContent = "Abrir o grupo";
    g.addEventListener("click", function () { copiar(b.texto); aviso("Texto copiado. Abrindo o grupo…"); abrirCanal(); }); acoes.appendChild(g);
    var k = chaveLista(b), m = document.createElement("button"); m.type = "button"; m.className = "botao mini";
    m.textContent = feitos[k] ? "Desmarcar" : "Já postei";
    m.addEventListener("click", function () { if (feitos[k]) delete feitos[k]; else feitos[k] = new Date().toISOString(); salvarFeitos(); desenharFila(); });
    acoes.appendChild(m);
    dentro.appendChild(acoes);
  }

  function desenharFila() {
    if (!fila) return;
    var abertos = {};
    caixaBlocos.querySelectorAll("details").forEach(function (d) { abertos[d.id] = d.open; });
    caixaBlocos.innerHTML = "";
    var total = 0, prontos = 0, proximo = null;
    fila.blocos.forEach(function (b) {
      var c = contarFeitos(b); total += c.total; prontos += c.feitos;
      var sit = situacao(b), completo = c.total && c.feitos >= c.total;
      if (!proximo && sit !== "passou" && !completo && b.itens.length) proximo = b;
      var d = document.createElement("details"); d.id = "bloco-" + b.id;
      d.className = "bloco" + (sit === "agora" ? " agora" : "");
      d.open = abertos.hasOwnProperty(d.id) ? abertos[d.id] : (blocoPedido ? blocoPedido === b.id : sit !== "passou" && !completo);
      var s = document.createElement("summary");
      var h = document.createElement("span"); h.className = "hora"; h.textContent = b.id; s.appendChild(h);
      var t = document.createElement("span"); t.className = "tit"; t.textContent = b.titulo; s.appendChild(t);
      var se = document.createElement("span"); se.className = "situacao";
      se.textContent = sit === "agora" ? "É agora" : sit === "depois" ? "Mais tarde" : "Horário passou"; s.appendChild(se);
      var f = document.createElement("span"); f.className = "feitos" + (completo ? " ok" : "");
      f.textContent = completo ? "✓ Postado" : c.total ? c.feitos + "/" + c.total : "—"; s.appendChild(f);
      d.appendChild(s);
      var dentro = document.createElement("div"); dentro.className = "dentro-bloco";
      if (!b.itens.length) {
        var v = document.createElement("p"); v.className = "vazio-bloco";
        v.textContent = sit === "passou" ? "Este bloco começou antes da fila existir hoje." : "Sem produtos novos para este bloco. Pode pular."; dentro.appendChild(v);
      } else if (b.tipo === "lista") corpoLista(b, dentro);
      else {
        var ul = document.createElement("ul"); ul.className = "lista-post";
        b.itens.forEach(function (o) { ul.appendChild(cartao(o, "f-")); });
        dentro.appendChild(ul);
        d.addEventListener("toggle", function () { if (d.open) b.itens.forEach(baixarFoto); });
      }
      d.appendChild(dentro);
      caixaBlocos.appendChild(d);
    });
    var hoje = new Date(fila.data + "T12:00:00-03:00");
    resumo.innerHTML = "";
    var tt = document.createElement("b");
    tt.textContent = "Hoje · " + DIAS[hoje.getUTCDay()] + ", " + fila.data.slice(8, 10) + "/" + fila.data.slice(5, 7) + " · " + prontos + " de " + total + " postados";
    resumo.appendChild(tt);
    var barra = document.createElement("div"); barra.className = "barra";
    var i = document.createElement("i"); i.style.width = (total ? Math.round(prontos / total * 100) : 0) + "%"; barra.appendChild(i); resumo.appendChild(barra);
    var px = document.createElement("div"); px.className = "prox";
    if (proximo) {
      var falta = horaBloco(proximo).getTime() - Date.now();
      px.textContent = (falta > 0 ? "Próximo: " + proximo.id + " · " + proximo.titulo + " (em " + faltaTexto(falta) + ") " : "Agora: " + proximo.id + " · " + proximo.titulo + " ");
      var a = document.createElement("a"); a.href = "#bloco-" + proximo.id; a.textContent = "Abrir →";
      a.addEventListener("click", function (e) { e.preventDefault(); var el = document.getElementById("bloco-" + proximo.id); el.open = true; el.scrollIntoView({ block: "start" }); });
      px.appendChild(a);
    } else px.textContent = total ? "Fila de hoje concluída. Amanhã tem mais! 🎉" : "A fila de hoje está sendo montada.";
    resumo.appendChild(px);
  }

  function irParaBloco() {
    if (!blocoPedido || !fila) return;
    var el = document.getElementById("bloco-" + blocoPedido);
    if (!el) return;
    el.open = true; el.classList.add("destaque"); el.scrollIntoView({ block: "start" });
    var b = fila.blocos.filter(function (x) { return x.id === blocoPedido; })[0];
    if (b && b.tipo !== "lista") b.itens.forEach(baixarFoto);  // fotos prontas para o toque
  }

  fetch(FILA_URL + Date.now(), { cache: "no-store" }).then(function (r) { return r.ok ? r.json() : null; }).then(function (dados) {
    if (!dados || !dados.blocos || dados.data !== HOJE) {
      resumo.textContent = "A fila de hoje ainda não foi montada. Ela sai na primeira rodada do dia; enquanto isso, use Todas as ofertas.";
      if (!blocoPedido) trocarAba(location.hash ? "todas" : "fila");
      return;
    }
    fila = dados;
    fila.blocos.forEach(function (b) { if (b.tipo !== "lista") b.itens = (b.itens || []).filter(temCartao); });
    trocarAba(location.hash && !blocoPedido ? "todas" : "fila");
    desenharFila();
    irParaBloco();
    setInterval(desenharFila, 60000);  // atualiza "É agora" e o tempo até o próximo bloco
  }).catch(function () { resumo.textContent = "Não consegui carregar a fila. Tente de novo em instantes."; trocarAba(location.hash ? "todas" : "fila"); });

  window.addEventListener("hashchange", desenhar);

  // Ofertas da vitrine (com desconto) + variedade de TODAS as marcas, com e sem desconto (dados/compartilhar.json,
  // montado por robo/compartilhar.py a partir do catálogo completo das marcas).
  function json(url) { return fetch(url, { cache: "no-store" }).then(function (r) { return r.ok ? r.json() : []; }).catch(function () { return []; }); }
  Promise.all([json("ofertas.json"), json("https://raw.githubusercontent.com/Opapaiachou/papai-achou/main/dados/compartilhar.json?t=" + Date.now())]).then(function (res) {
    var vistos = {}, dados = [];
    (res[0] || []).concat(res[1] || []).forEach(function (o) { if (temCartao(o) && o.chave && !vistos[o.chave]) { vistos[o.chave] = true; dados.push(o); } });
    if (!dados.length) throw new Error("vazio");
    estado.ofertas = dados;
    if (!estado.ofertas.some(function (o) { return deHoje(o) && !feitos[o.chave]; })) estado.filtro = "pendentes";
    montarFiltros();
    desenhar();
  }).catch(function () { contagem.textContent = "Não consegui carregar as ofertas. Tente de novo em instantes."; });
})();
