// App do Lexicity (specs/MAPA.md): lê os JSON exportados do grafo e desenha mapa, lugares, busca e gramática.
// Sem servidor: o que o aluno marca fica no localStorage do aparelho.

const NIVEIS = ["A1", "A2", "B1", "B2", "C1", "C2"];
const CLASSES = { n: "substantivo", v: "verbo", a: "adjetivo", s: "adjetivo", r: "advérbio", c: "conjunção", p: "preposição" };
const BAIRROS = [
  { nome: "Natureza", cor: "#dcefd4", lugares: ["forest", "park", "beach"] },
  { nome: "Casa", cor: "#fbe8d3", lugares: ["kitchen", "bathroom", "bedroom", "living_room"] },
  { nome: "Estudo e trabalho", cor: "#e2e4f7", lugares: ["classroom", "ai_lab", "software_company", "office"] },
  { nome: "Centro", cor: "#f6e2ea", lugares: ["restaurant", "supermarket", "clothing_store", "cinema", "museum", "stadium"] },
  { nome: "Serviços e viagem", cor: "#dbeef1", lugares: ["hospital", "hotel", "train_station", "airport"] },
];
const ICONES = {
  forest: "🌲", park: "🌳", beach: "🏖️", kitchen: "🍳", bathroom: "🛁", bedroom: "🛏️", living_room: "🛋️",
  classroom: "🏫", ai_lab: "🤖", software_company: "💻", office: "🗂️", restaurant: "🍽️", supermarket: "🛒",
  clothing_store: "👕", cinema: "🎬", museum: "🏛️", stadium: "🏟️", hospital: "🏥", hotel: "🏨",
  train_station: "🚉", airport: "✈️",
};

const tela = document.getElementById("tela");
let lugares, verbetes, notas, indice; // indice: id -> verbete

// ---------- utilidades ----------
/** Cria um elemento; o texto entra como nó de texto, porque o conteúdo vem de LLM e não pode virar HTML. */
function el(tag, attrs = {}, ...filhos) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
    else if (v !== false && v != null) node.setAttribute(k, v === true ? "" : v);
  }
  node.append(...filhos.flat().filter((f) => f != null && f !== false));
  return node;
}

const ler = (chave) => { try { return JSON.parse(localStorage.getItem(chave)) || []; } catch { return []; } };
const gravar = (chave, valor) => localStorage.setItem(chave, JSON.stringify(valor));
const sabe = (id) => ler("lex.sei").includes(id);
const semAcento = (s) => s.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
const nivel = (v) => (v.c && v.c.length ? [...v.c].sort()[0] : null);
/** Traduções do synset mais a usada na frase, que costuma existir quando o WordNet não tem PT. */
const traducoes = (v) => [...new Set([v.ex?.word_pt, ...v.pt].filter(Boolean))];

// ---------- voz ----------
function vozIngles() {
  return window.speechSynthesis?.getVoices().find((v) => v.lang.replace("_", "-").startsWith("en"));
}
function conferirVoz() { document.body.classList.toggle("tem-voz", Boolean(vozIngles())); }
function falar(texto) {
  const fala = new SpeechSynthesisUtterance(texto);
  fala.voice = vozIngles() || null;
  fala.lang = fala.voice?.lang || "en-US";
  speechSynthesis.cancel();
  speechSynthesis.speak(fala);
}
const botaoVoz = (texto, rotulo) => el("button", { class: "voz", "aria-label": rotulo, onclick: () => falar(texto) }, "🔊");

// ---------- cartão de um sentido ----------
function botaoSei(id, aoMudar) {
  const pintar = (b) => { b.textContent = sabe(id) ? "✓ já sei" : "já sei?"; b.setAttribute("aria-pressed", sabe(id)); };
  const botao = el("button", { class: "sei", onclick: () => {
    gravar("lex.sei", sabe(id) ? ler("lex.sei").filter((x) => x !== id) : [...ler("lex.sei"), id]);
    pintar(botao);
    aoMudar?.();
  } });
  pintar(botao);
  return botao;
}

function reportar(verbete) {
  const motivo = el("input", { placeholder: "O que está errado? (opcional)", "aria-label": "motivo" });
  const enviar = el("button", { onclick: () => {
    const outros = ler("lex.reportes").filter((r) => r.sense_id !== verbete.id);
    gravar("lex.reportes", [...outros, { sense_id: verbete.id, text: verbete.ex.text, motivo: motivo.value.trim() }]);
    caixa.replaceChildren(el("summary", {}, "Frase reportada ✓"));
  } }, "Guardar");
  const caixa = el("details", { class: "reportar" }, el("summary", {}, "Reportar frase"), motivo, enviar);
  return caixa;
}

function cartao(v, lema = v.w) {
  const pt = traducoes(v);
  return el("article", { class: "cartao" },
    el("div", { class: "topo" }, el("h3", { lang: "en" }, lema), botaoVoz(lema, "ouvir a palavra"),
      el("span", { class: "etiqueta" }, CLASSES[v.p] || v.p), nivel(v) && el("span", { class: "etiqueta nivel" }, nivel(v))),
    el("p", { class: "pt" }, pt.length ? pt.join(", ") : "sem tradução"),
    el("p", { class: "definicao", lang: "en" }, v.d),
    v.ex && el("div", { class: "frase" },
      el("p", { lang: "en" }, v.ex.text, " ", botaoVoz(v.ex.text, "ouvir a frase")), el("p", { class: "pt" }, v.ex.pt)),
    el("div", { class: "acoes" }, botaoSei(v.id), v.ex && reportar(v)));
}

// ---------- mapa ----------
const SVG = "http://www.w3.org/2000/svg";
function s(tag, attrs, ...filhos) {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  node.append(...filhos);
  return node;
}

function predio(lugar, x, y, largura, i) {
  const meio = x + largura / 2;
  const telhado = ["#c8553d", "#3d6f8e", "#7a5c99", "#4f8a5b"][i % 4];
  const natureza = ["forest", "park", "beach"].includes(lugar.id);
  const desenho = natureza
    ? [s("ellipse", { cx: meio, cy: y + 46, rx: 44, ry: 26, fill: lugar.id === "beach" ? "#f2dc9b" : "#9cc98a" })]
    : [s("rect", { x: meio - 34, y: y + 30, width: 68, height: 44, rx: 3, fill: "#fffdf8", stroke: "#5b4b3a" }),
       s("polygon", { points: `${meio - 40},${y + 32} ${meio},${y + 6} ${meio + 40},${y + 32}`, fill: telhado })];
  return s("a", { href: `#/lugar/${lugar.id}`, class: "lugar", "aria-label": `${lugar.nome} (${lugar.name})` },
    s("rect", { x: x + 3, y, width: largura - 6, height: 100, rx: 10, fill: "transparent" }),
    ...desenho,
    s("text", { x: meio, y: y + 60, class: "icone" }, ICONES[lugar.id] || "📍"),
    s("text", { x: meio, y: y + 92, class: "rotulo" }, lugar.nome));
}

function mapa() {
  const porId = new Map(lugares.map((l) => [l.id, l]));
  const partes = [];
  let y = 0;
  BAIRROS.forEach((bairro) => {
    const colunas = bairro.lugares.length === 4 ? 2 : 3;
    const linhas = Math.ceil(bairro.lugares.length / colunas);
    const altura = 30 + linhas * 104;
    partes.push(s("rect", { x: 4, y, width: 352, height: altura, rx: 16, fill: bairro.cor }),
      s("text", { x: 16, y: y + 20, class: "bairro" }, bairro.nome));
    bairro.lugares.forEach((id, i) => {
      const largura = 344 / colunas;
      partes.push(predio(porId.get(id), 8 + (i % colunas) * largura, y + 28 + Math.floor(i / colunas) * 104, largura, i));
    });
    // rua entre um bairro e o seguinte
    partes.push(s("rect", { x: 0, y: y + altura + 4, width: 360, height: 16, fill: "#8d9399" }),
      s("line", { x1: 8, x2: 352, y1: y + altura + 12, y2: y + altura + 12, stroke: "#fff", "stroke-width": 2, "stroke-dasharray": "12 10" }));
    y += altura + 24;
  });
  return el("section", {}, el("p", { class: "aviso" }, "Toque num lugar para ver as palavras."),
    s("svg", { viewBox: `0 0 360 ${y}`, class: "mapa", role: "group", "aria-label": "Mapa da cidade" }, ...partes));
}

// ---------- lugar e revisão ----------
const itensDe = (lugar) => lugar.itens.map(([lema, id]) => [lema, indice.get(id)]);

function telaLugar(id) {
  const lugar = lugares.find((l) => l.id === id);
  if (!lugar) return mapa();
  const lista = el("div", {});
  const filtro = el("select", { "aria-label": "nível máximo", onchange: () => desenhar() },
    el("option", { value: "" }, "todos os níveis"), NIVEIS.map((n) => el("option", { value: n }, `até ${n}`)));
  // Palavra sem nível CEFR aparece sempre, como em queries.scene: a fonte omite palavras básicas.
  const desenhar = () => lista.replaceChildren(...itensDe(lugar)
    .filter(([, v]) => !filtro.value || !nivel(v) || nivel(v) <= filtro.value).map(([lema, v]) => cartao(v, lema)));
  desenhar();
  return el("section", {}, el("h2", {}, `${ICONES[id]} ${lugar.nome}`, el("small", { lang: "en" }, ` ${lugar.name}`)),
    el("div", { class: "barra" }, el("a", { class: "botao", href: `#/revisar/${id}` }, "Revisar"), filtro), lista);
}

function telaRevisar(id) {
  const lugar = lugares.find((l) => l.id === id);
  if (!lugar) return mapa();
  const fila = itensDe(lugar).filter(([, v]) => !sabe(v.id)).sort(() => Math.random() - 0.5);
  const palco = el("div", {});
  let i = 0;
  const mostrar = () => {
    if (i >= fila.length) {
      const resta = fila.filter(([, v]) => !sabe(v.id)).length;
      palco.replaceChildren(el("p", { class: "aviso" },
        resta ? `Fim da volta: ${resta} ainda para rever.` : "Você marcou tudo deste lugar. 🎉"));
      return;
    }
    const [lema, v] = fila[i];
    const resposta = el("button", { class: "botao", onclick: () => resposta.replaceWith(cartao(v, lema)) }, "Mostrar resposta");
    palco.replaceChildren(el("p", { class: "conta" }, `${i + 1} de ${fila.length}`),
      el("p", { class: "pergunta", lang: "en" }, lema, " ", botaoVoz(lema, "ouvir a palavra")), resposta,
      el("button", { class: "botao proximo", onclick: () => { i += 1; mostrar(); } }, "Próxima →"));
  };
  mostrar();
  return el("section", {}, el("h2", {}, `Revisar: ${lugar.nome}`), el("a", { href: `#/lugar/${id}` }, "← voltar ao lugar"), palco);
}

// ---------- busca ----------
let chaves; // [verbete, [lema e traduções sem acento]], montado na primeira busca

/** Sentidos cujo lema ou tradução contém o termo; os que começam por ele vêm primeiro. */
function buscar(termo) {
  const t = semAcento(termo.trim());
  if (t.length < 2) return null;
  chaves ??= verbetes.map((v) => [v, [v.w, ...traducoes(v)].map(semAcento)]);
  const achados = [];
  for (const [v, textos] of chaves) {
    const posicao = textos.some((x) => x === t) ? 0 : textos.some((x) => x.startsWith(t)) ? 1 : textos.some((x) => x.includes(t)) ? 2 : null;
    if (posicao !== null) achados.push([posicao, v]);
  }
  return achados.sort((a, b) => a[0] - b[0]).slice(0, 50).map(([, v]) => v);
}

let ultimaBusca = "";
function telaBusca() {
  const saida = el("div", {});
  const campo = el("input", { type: "search", placeholder: "palavra em inglês ou português", "aria-label": "buscar", value: ultimaBusca });
  const atualizar = () => {
    ultimaBusca = campo.value;
    const achados = buscar(campo.value);
    saida.replaceChildren(...(achados === null ? [el("p", { class: "aviso" }, "Digite ao menos 2 letras.")]
      : achados.length ? achados.map((v) => cartao(v)) : [el("p", { class: "aviso" }, "Nada encontrado.")]));
  };
  let espera;
  campo.addEventListener("input", () => { clearTimeout(espera); espera = setTimeout(atualizar, 200); });
  atualizar();
  return el("section", {}, el("h2", {}, "Busca"), campo, saida);
}

// ---------- livro de gramática ----------
/** Troca `termo` por um elemento em destaque, para a palavra em inglês não se misturar à explicação. */
const realcar = (texto) => texto.split("`").map((t, i) => (i % 2 ? el("b", { class: "termo", lang: "en" }, t) : t));

function telaGramatica(pagina) {
  const nota = notas[pagina - 1];
  if (!nota) {
    const temas = Map.groupBy ? Map.groupBy(notas, (n) => n.tema)
      : notas.reduce((m, n) => m.set(n.tema, [...(m.get(n.tema) || []), n]), new Map());
    return el("section", { class: "livro" }, el("h2", {}, "Gramática"),
      [...temas].map(([tema, lista]) => el("div", { class: "tema" }, el("h3", {}, tema),
        lista.map((n) => el("a", { class: "linha", href: `#/gramatica/${notas.indexOf(n) + 1}` },
          el("span", {}, n.title), el("span", { class: "etiqueta" }, n.level_est))))));
  }
  const ir = (alvo, texto) => el("a", { class: "botao", href: `#/gramatica/${alvo}` }, texto);
  return el("section", { class: "livro" },
    el("a", { class: "voltar", href: "#/gramatica" }, "← Índice"),
    el("p", { class: "tema-nota" }, nota.tema, el("span", { class: "etiqueta" }, nota.level_est)),
    el("h2", {}, nota.title), el("p", { class: "resumo" }, realcar(nota.rule)),
    nota.usos.map(([quando, exemplo, traducao]) => el("div", { class: "uso" }, el("p", { class: "quando" }, realcar(quando)),
      el("p", { class: "exemplo", lang: "en" }, realcar(exemplo), " ", botaoVoz(exemplo.replaceAll("`", ""), "ouvir o exemplo")),
      el("p", { class: "traducao" }, traducao))),
    el("div", { class: "comparar" }, el("h3", {}, "Erro comum"),
      el("p", { class: "errado", lang: "en" }, "✗ ", realcar(nota.wrong)),
      el("p", { class: "certo", lang: "en" }, "✓ ", realcar(nota.right)), el("p", {}, realcar(nota.why))),
    el("p", { class: "fontes" }, "Fontes: ", nota.sources.map((u, i) => el("a", { href: u, rel: "noopener", target: "_blank" }, `[${i + 1}] `))),
    el("div", { class: "paginas" }, pagina > 1 ? ir(pagina - 1, "← Anterior") : el("span"),
      el("span", {}, `${pagina} de ${notas.length}`), pagina < notas.length ? ir(pagina + 1, "Próxima →") : el("span")));
}

// ---------- reportes e créditos ----------
function telaMais() {
  const reportes = ler("lex.reportes");
  const jsonl = reportes.map((r) => JSON.stringify(r)).join("\n") + "\n";
  return el("section", {}, el("h2", {}, "Frases reportadas"),
    el("p", {}, `${reportes.length} neste aparelho.`),
    reportes.map((r) => el("p", { class: "frase", lang: "en" }, r.text, el("small", {}, r.motivo ? ` — ${r.motivo}` : ""))),
    reportes.length > 0 && el("a", { class: "botao", download: "reportes.jsonl",
      href: URL.createObjectURL(new Blob([jsonl], { type: "application/jsonl" })) }, "Baixar reportes"),
    el("h2", {}, "Créditos e licenças"),
    el("p", {}, "As frases foram escritas por um modelo de linguagem aberto e podem ter erros."),
    el("ul", {},
      el("li", {}, "WordNet 3.0, via OMW English Wordnet (omw-en:1.4). Copyright 2006 by Princeton University. ",
        el("a", { href: "https://wordnet.princeton.edu/license-and-commercial-use" }, "Licença"), ". “WordNet” é marca da Princeton University; nenhum endosso é implícito."),
      el("li", {}, "CEFR-Annotated WordNet (Kikuchi, Ono, Soga, Tanabe e Ozono, LREC 2026), doi:10.5281/zenodo.17395388, ",
        el("a", { href: "https://creativecommons.org/licenses/by/4.0/" }, "CC BY 4.0"), "."),
      el("li", {}, "OpenWN-PT, via omw-pt:1.4, ", el("a", { href: "https://creativecommons.org/licenses/by-sa/4.0/" }, "CC BY-SA"),
        ". O dicionário deste app, que inclui lemas em português, é distribuído sob a mesma licença."),
      el("li", {}, "CMU Pronouncing Dictionary, Copyright 1993-2015 Carnegie Mellon University, BSD de 2 cláusulas."),
      el("li", {}, "Notas de gramática reescritas a partir da Wikipédia e do Wiktionary, ",
        el("a", { href: "https://creativecommons.org/licenses/by-sa/4.0/" }, "CC BY-SA 4.0"), "; fontes em cada nota.")),
    el("p", {}, el("a", { href: "https://github.com/Roberto207/lexicity" }, "Código no GitHub")));
}

// ---------- rotas e partida ----------
function desenharRota() {
  const [rota = "", arg] = location.hash.replace(/^#\/?/, "").split("/");
  const telas = { lugar: () => telaLugar(arg), revisar: () => telaRevisar(arg), busca: telaBusca,
    gramatica: () => telaGramatica(Number(arg)), mais: telaMais };
  tela.replaceChildren((telas[rota] || mapa)());
  const aba = ["busca", "gramatica", "mais"].includes(rota) ? rota : "mapa";
  for (const a of document.querySelectorAll("nav a")) a.toggleAttribute("aria-current", a.dataset.aba === aba);
  window.scrollTo(0, 0);
}

async function partir() {
  const json = async (nome) => {
    const r = await fetch(`data/${nome}.json`);
    if (!r.ok) throw new Error(`${nome}: ${r.status}`);
    return r.json();
  };
  try {
    [lugares, verbetes, notas] = await Promise.all(["lugares", "dicionario", "gramatica"].map(json));
  } catch (erro) {
    console.error(erro);
    tela.replaceChildren(el("p", { class: "aviso" }, "Não foi possível carregar os dados. Verifique a conexão e recarregue."));
    return;
  }
  indice = new Map(verbetes.map((v) => [v.id, v]));
  window.addEventListener("hashchange", desenharRota);
  desenharRota();
}

if (window.speechSynthesis) {
  conferirVoz();
  speechSynthesis.addEventListener("voiceschanged", conferirVoz);
}
if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("sw.js");
  // Só avisa quando o worker terminou de guardar tudo o que o app precisa sem rede.
  navigator.serviceWorker.ready.then(() => { document.getElementById("offline").hidden = false; });
}
partir();
