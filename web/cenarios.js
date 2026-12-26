// Cenários dos lugares (specs/MAPA_V2.md): fundo, objetos clicáveis e troca de cena. Os dados estão em cenarios.json.
// Cada caixa é [x, y, largura, altura] num quadro de 360 x 440; a arte é um arquivo de web/arte/.

const QUADRO = [360, 440];

/** Abre um painel na parte de baixo da tela; serve para mostrar o cartão sem tirar o aluno da cena. */
function abrirPainel(...conteudo) {
  const painel = el("dialog", { class: "painel", onclose: () => painel.remove(),
    onclick: (e) => { if (e.target === painel) painel.close(); } }, // toque fora do cartão
    el("div", {}, el("button", { class: "fechar", onclick: () => painel.close() }, "Fechar"), conteudo));
  tela.append(painel);
  painel.showModal();
}

/** Tela de um lugar com cenários. itens: [lema, verbete] do lugar; n: cenário atual, a partir de 1. */
function telaCenario(lugar, cenas, itens, n) {
  const cena = cenas[n - 1];
  // Lema com dois sentidos no lugar (interview, substantivo e verbo): o objeto mostra o substantivo.
  const achar = (palavra) => { const iguais = itens.filter(([lema]) => lema === palavra); return iguais.find(([, v]) => v.p === "n") || iguais[0]; };
  const abrir = ([lema, v]) => abrirPainel(cartao(v, lema));
  const objeto = ({ palavra, arte, caixa: [x, y, w, h] }) => el("button", { class: "objeto", "data-palavra": palavra, "aria-label": palavra, lang: "en",
    style: `left:${(x / QUADRO[0]) * 100}%;top:${(y / QUADRO[1]) * 100}%;width:${(w / QUADRO[0]) * 100}%;height:${(h / QUADRO[1]) * 100}%`,
    onclick: () => abrir(achar(palavra)) }, el("img", { src: `arte/${arte}.svg`, alt: "", draggable: "false" }));
  const desenhados = new Set(cenas.flatMap((c) => c.objetos.map((o) => achar(o.palavra)[1].id)));
  const resto = itens.filter(([, v]) => !desenhados.has(v.id));
  const ir = (alvo) => `#/lugar/${lugar.id}/${alvo}`;
  const anterior = n > 1 ? n - 1 : cenas.length, proxima = n < cenas.length ? n + 1 : 1;
  const quadro = el("div", { class: "quadro" }, el("img", { class: "fundo", src: `arte/${cena.fundo}.svg`, alt: "" }), cena.objetos.map(objeto));
  let inicio;
  quadro.addEventListener("touchstart", (e) => { inicio = e.touches[0].clientX; }, { passive: true });
  quadro.addEventListener("touchend", (e) => {
    const andou = e.changedTouches[0].clientX - inicio;
    if (Math.abs(andou) > 60) location.hash = ir(andou < 0 ? proxima : anterior);
  }, { passive: true });
  return el("section", { class: "cenario" },
    el("div", { class: "trocar" }, el("a", { class: "botao", href: ir(anterior), "aria-label": "cenário anterior" }, "←"),
      el("h2", {}, cena.nome, el("small", {}, ` ${lugar.nome}, ${n} de ${cenas.length}`)),
      el("a", { class: "botao", href: ir(proxima), "aria-label": "próximo cenário" }, "→")),
    quadro,
    el("div", { class: "barra" },
      el("button", { onclick: () => abrirPainel(el("h2", {}, "Mais palavras"), el("div", { class: "barra" },
        resto.map((item) => el("button", { lang: "en", onclick: (e) => { e.target.closest("dialog").close(); abrir(item); } }, item[0])))) }, "Mais palavras"),
      el("a", { class: "botao", href: ir("lista") }, "Ver lista"), el("a", { class: "botao", href: `#/revisar/${lugar.id}` }, "Revisar")));
}
