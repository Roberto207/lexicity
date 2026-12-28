// App do Lexicity (specs/MAPA.md): lê os JSON exportados do grafo e desenha mapa, lugares, busca e gramática.
// Sem servidor: o que o aluno marca fica no localStorage do aparelho.

const NIVEIS = ["A1", "A2", "B1", "B2", "C1", "C2"];
const CLASSES = { n: "substantivo", v: "verbo", a: "adjetivo", s: "adjetivo", r: "advérbio", c: "conjunção", p: "preposição" };
const ICONES = {
  forest: "🌲", park: "🌳", beach: "🏖️", kitchen: "🍳", bathroom: "🛁", bedroom: "🛏️", living_room: "🛋️",
  classroom: "🏫", ai_lab: "🤖", software_company: "💻", office: "🗂️", restaurant: "🍽️", supermarket: "🛒",
  clothing_store: "👕", cinema: "🎬", museum: "🏛️", stadium: "🏟️", hospital: "🏥", hotel: "🏨",
  train_station: "🚉", airport: "✈️",
};

const tela = document.getElementById("tela");
let lugares, verbetes, notas, cenarios, indice; // indice: id -> verbete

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
    gravar("lex.seiT", { ...lerObjeto("lex.seiT"), [id]: Date.now() }); // a hora faz o desmarcar também sincronizar
    agendarSync();
    pintar(botao);
    aoMudar?.();
  } });
  pintar(botao);
  return botao;
}

function reportar(verbete) {
  const motivo = el("input", { placeholder: "O que está errado? (opcional)", maxlength: 300, "aria-label": "motivo" });
  const enviar = el("button", { onclick: () => {
    const outros = ler("lex.reportes").filter((r) => r.sense_id !== verbete.id);
    gravar("lex.reportes", [...outros, { sense_id: verbete.id, text: verbete.ex.text, motivo: motivo.value.trim(), pendente: true }]);
    enviarReportes();
    caixa.replaceChildren(el("summary", {}, "Frase reportada ✓"));
  } }, "Guardar");
  const caixa = el("details", { class: "reportar" }, el("summary", {}, "Reportar frase"), motivo, enviar);
  return caixa;
}

/** Cartão de um sentido; `outros` são os demais [sentido, traduções novas] da palavra, recolhidos para a busca não repetir cartões. */
function cartao(v, lema = v.w, outros = []) {
  const pt = traducoes(v);
  return el("article", { class: "cartao" },
    el("div", { class: "topo" }, el("h3", { lang: "en" }, lema), botaoVoz(lema, "ouvir a palavra"),
      el("span", { class: "etiqueta" }, CLASSES[v.p] || v.p), nivel(v) && el("span", { class: "etiqueta nivel" }, nivel(v))),
    el("p", { class: "pt" }, pt.length ? pt.join(", ") : "sem tradução"),
    el("p", { class: "definicao", lang: "en" }, v.d),
    v.dp && el("p", { class: "definicao" }, v.dp),
    v.ex && el("div", { class: "frase" },
      el("p", { lang: "en" }, v.ex.text, " ", botaoVoz(v.ex.text, "ouvir a frase")), el("p", { class: "pt" }, v.ex.pt)),
    el("div", { class: "acoes" }, botaoSei(v.id), v.ex && reportar(v)),
    outros.length > 0 && el("details", { class: "outros" }, el("summary", {}, `Outros sentidos (${outros.length}) ▾`),
      outros.map(([o, novas]) => el("div", { class: "frase" }, el("p", { class: "pt" }, novas.join(", ")),
        el("p", { class: "definicao", lang: "en" }, o.d), o.dp && el("p", { class: "definicao" }, o.dp), o.ex && el("p", { lang: "en" }, o.ex.text)))));
}

// ---------- mapa ----------
const mapa = () => telaCidade(new Map(lugares.map((l) => [l.id, l.nome]))); // desenho em cidade.js

// ---------- lugar e revisão ----------
const itensDe = (lugar) => lugar.itens.map(([lema, id]) => [lema, indice.get(id)]);

function telaLugar(id, parte) {
  const lugar = lugares.find((l) => l.id === id);
  if (!lugar) return mapa();
  const cenas = cenarios[id];
  if (cenas && parte !== "lista") return telaCenario(lugar, cenas, itensDe(lugar), cenas[parte - 1] ? Number(parte) : 1); // cenarios.js
  const lista = el("div", {});
  const filtro = el("select", { "aria-label": "nível máximo", onchange: () => desenhar() },
    el("option", { value: "" }, "todos os níveis"), NIVEIS.map((n) => el("option", { value: n }, `até ${n}`)));
  // Palavra sem nível CEFR aparece sempre, como em queries.scene: a fonte omite palavras básicas.
  const desenhar = () => lista.replaceChildren(...itensDe(lugar)
    .filter(([, v]) => !filtro.value || !nivel(v) || nivel(v) <= filtro.value).map(([lema, v]) => cartao(v, lema)));
  desenhar();
  return el("section", {}, el("h2", {}, `${ICONES[id]} ${lugar.nome}`, el("small", { lang: "en" }, ` ${lugar.name}`)),
    el("div", { class: "barra" }, cenas && el("a", { class: "botao", href: `#/lugar/${id}` }, "← Cenários"),
      el("a", { class: "botao", href: `#/revisar/${id}` }, "Revisar"), filtro), lista);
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
let grupos; // [[verbete, [lema e traduções sem acento]], ...] por palavra e classe, montado na primeira busca

/** Uma entrada [sentido principal, outros sentidos] por palavra e classe em que o termo inicia uma palavra do lema ou da
 *  tradução. Agrupa porque o WordNet separa sentidos quase iguais (`take` verbo tem 20) e a lista ficava repetida. */
function buscar(termo) {
  const t = semAcento(termo.trim());
  if (t.length < 2) return null;
  if (!grupos) {
    grupos = new Map();
    for (const v of verbetes) {
      const chave = `${v.w}|${CLASSES[v.p]}`;
      if (!grupos.has(chave)) grupos.set(chave, []);
      grupos.get(chave).push([v, [v.w, ...traducoes(v)].map(semAcento)]);
    }
  }
  // 0: é o lema ou a primeira tradução; 1: é outra tradução; 2: inicia uma palavra; 3: não casa.
  const posicao = (textos) => (textos.slice(0, 2).includes(t) ? 0 : textos.includes(t) ? 1 : textos.some((x) => ` ${x}`.includes(` ${t}`)) ? 2 : 3);
  // Principal: o que casa melhor com o termo, depois o que tem tradução, frase e nível mais baixo.
  const ordem = ([v, textos]) => `${posicao(textos)}${traducoes(v).length ? 0 : 1}${v.ex ? 0 : 1}${nivel(v) || "Z"}`;
  const achados = [];
  for (const grupo of grupos.values()) {
    const [[principal, textos], ...resto] = grupo.map((g) => [ordem(g), g]).sort((a, b) => a[0].localeCompare(b[0])).map(([, g]) => g);
    if (posicao(textos) === 3) continue;
    // Cada outro sentido leva só as traduções ainda não mostradas; sem nenhuma, não acrescenta nada e fica fora.
    const base = (x) => semAcento(x).replace(/-se$/, "");
    const vistas = new Set(traducoes(principal).map(base));
    const outros = [];
    for (const [v] of resto) {
      const novas = traducoes(v).filter((x) => !vistas.has(base(x)));
      novas.forEach((x) => vistas.add(base(x)));
      if (novas.length) outros.push([v, novas]);
    }
    achados.push([posicao(textos), principal, outros]);
  }
  return achados.sort((a, b) => a[0] - b[0]).slice(0, 50).map(([, v, outros]) => [v, outros]);
}

let ultimaBusca = "";
function telaBusca() {
  const saida = el("div", {});
  const campo = el("input", { type: "search", placeholder: "palavra em inglês ou português", "aria-label": "buscar", value: ultimaBusca });
  const atualizar = () => {
    ultimaBusca = campo.value;
    const achados = buscar(campo.value);
    saida.replaceChildren(...(achados === null ? [el("p", { class: "aviso" }, "Digite ao menos 2 letras.")]
      : achados.length ? achados.map(([v, outros]) => cartao(v, v.w, outros)) : [el("p", { class: "aviso" }, "Nada encontrado.")]));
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
    el("p", {}, "As frases foram escritas por um modelo de linguagem aberto e podem ter erros. ",
      "A definição em português é tradução de máquina."),
    el("p", {}, "Sem código de sincronização, o progresso fica só neste aparelho. Com código, vão para o servidor os ids das palavras e as datas. ",
      "Os reportes (frase, palavra e motivo) também são enviados. O endereço IP é usado por cerca de um minuto para limitar abuso."),
    el("ul", {},
      el("li", {}, "WordNet 3.0, via OMW English Wordnet (omw-en:1.4). Copyright 2006 by Princeton University. ",
        el("a", { href: "https://wordnet.princeton.edu/license-and-commercial-use" }, "Licença"), ". “WordNet” é marca da Princeton University; nenhum endosso é implícito."),
      el("li", {}, "CEFR-Annotated WordNet (Kikuchi, Ono, Soga, Tanabe e Ozono, LREC 2026), doi:10.5281/zenodo.17395388, ",
        el("a", { href: "https://creativecommons.org/licenses/by/4.0/" }, "CC BY 4.0"), "."),
      el("li", {}, "OpenWN-PT, via omw-pt:1.4, ", el("a", { href: "https://creativecommons.org/licenses/by-sa/4.0/" }, "CC BY-SA"),
        ". O dicionário deste app, que inclui lemas em português, é distribuído sob a mesma licença."),
      el("li", {}, "CMU Pronouncing Dictionary, Copyright 1993-2015 Carnegie Mellon University, BSD de 2 cláusulas."),
      el("li", {}, "Notas de gramática reescritas a partir da Wikipédia e do Wiktionary, ",
        el("a", { href: "https://creativecommons.org/licenses/by-sa/4.0/" }, "CC BY-SA 4.0"), "; fontes em cada nota."),
      el("li", {}, "Parte dos objetos dos cenários: Fluent Emoji, Copyright (c) Microsoft Corporation, ",
        el("a", { href: "arte/fluent/LICENSE" }, "licença MIT"), ". O resto da arte é do Lexicity.")),
    el("p", {}, el("a", { href: "https://github.com/Roberto207/lexicity" }, "Código no GitHub")));
}

// ---------- rotas e partida ----------
function desenharRota() {
  const [rota = "", arg, parte] = location.hash.replace(/^#\/?/, "").split("/");
  const telas = { lugar: () => telaLugar(arg, parte), revisar: () => telaRevisar(arg), busca: telaBusca, estudo: telaEstudo,
    gramatica: () => telaGramatica(Number(arg)), mais: telaMais };
  const conteudo = (telas[rota] || mapa)();
  tela.replaceChildren(conteudo);
  document.body.classList.toggle("na-cidade", conteudo.className === "cidade");
  const aba = ["estudo", "busca", "gramatica", "mais"].includes(rota) ? rota : "mapa";
  for (const a of document.querySelectorAll("nav a")) a.toggleAttribute("aria-current", a.dataset.aba === aba);
  window.scrollTo(0, 0);
}

async function partir() {
  const json = async (nome) => {
    const r = await fetch(`${nome}.json`);
    if (!r.ok) throw new Error(`${nome}: ${r.status}`);
    return r.json();
  };
  try {
    [lugares, verbetes, notas, cenarios] = await Promise.all(["data/lugares", "data/dicionario", "data/gramatica", "cenarios"].map(json));
  } catch (erro) {
    console.error(erro);
    tela.replaceChildren(el("p", { class: "aviso" }, "Não foi possível carregar os dados. Verifique a conexão e recarregue."));
    return;
  }
  indice = new Map(verbetes.map((v) => [v.id, v]));
  window.addEventListener("hashchange", desenharRota);
  desenharRota();
  enviarReportes();
  window.addEventListener("online", () => { enviarReportes(); agendarSync(); });
  // Redesenha o Estudo com o que veio do servidor, sem interromper uma sessão em andamento.
  sincronizar().then(() => { if (location.hash.startsWith("#/estudo") && !document.querySelector(".sessao")) desenharRota(); });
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
