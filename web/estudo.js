// Aba Estudo: revisão espaçada (caixas de Leitner) com lacuna, e a sincronização com api/sync.js.
// Usa el, ler, gravar e cartao de app.js, só dentro de funções (app.js carrega depois).

const INTERVALOS = [1, 2, 4, 8, 16, 32]; // dias de cada caixa
const NOVAS_POR_DIA = 10;

// ---------- agendamento e junção (sem tela, testados em tests/web) ----------
/** Número do dia no fuso do aparelho, para "amanhã" virar à meia-noite local. */
const diaDe = (ms) => Math.floor((ms - new Date(ms).getTimezoneOffset() * 60000) / 864e5);

/** Novo registro da palavra após estudá-la: decide quando ela volta. Acerto sobe de caixa; erro volta à primeira. */
function agendar(reg, certo, agora) {
  const hoje = diaDe(agora);
  const c = reg && certo ? Math.min(reg.c + 1, INTERVALOS.length - 1) : 0;
  return { c, d: hoje + INTERVALOS[c], n: reg ? reg.n : hoje, t: agora };
}

/** Separa o que estudar hoje: vencidas (mais atrasadas primeiro) e as novas que ainda cabem na cota do dia. */
function montarFila(estudo, sei, candidatos, hoje) {
  const fora = new Set(sei);
  const vencidas = Object.keys(estudo).filter((id) => estudo[id].d <= hoje && !fora.has(id)).sort((a, b) => estudo[a].d - estudo[b].d);
  const cabem = Math.max(0, NOVAS_POR_DIA - Object.values(estudo).filter((r) => r.n === hoje).length);
  const novas = [...new Set(candidatos)].filter((id) => !estudo[id] && !fora.has(id)).slice(0, cabem);
  return { vencidas, novas };
}

/** Junta o progresso de dois aparelhos pelo registro mais recente de cada palavra, para nenhum apagar o outro. */
function juntar(local, remoto) {
  const unir = (a, b, quando) => {
    const saida = { ...a };
    for (const [id, r] of Object.entries(b || {})) if (!Object.hasOwn(saida, id) || quando(r) > quando(saida[id])) saida[id] = r;
    return saida;
  };
  return { e: unir(local.e, remoto?.e, (r) => r.t), s: unir(local.s, remoto?.s, (r) => r[1]) };
}

/** Frase com a palavra escondida e o que preenche os buracos; `gap` são pares [início, fim] em ex.text. */
function lacuna(texto, gap) {
  let frase = "", fim = 0;
  for (const [a, b] of gap) { frase += `${texto.slice(fim, a)}_____`; fim = b; }
  return { frase: frase + texto.slice(fim), resposta: gap.map(([a, b]) => texto.slice(a, b)).join(" ") };
}

/** Esconde as respostas dentro de uma dica (tradução, frase em PT, definição), para ela não entregar a palavra. */
function mascarar(texto, aceitas) {
  return aceitas.reduce((saida, a) => {
    const partes = a.split(/[\s-]+/).map((p) => p.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
    return saida.replace(new RegExp(`(?<![\\p{L}\\p{N}])${partes.join("[\\s-]*")}(?![\\p{L}\\p{N}])`, "giu"), "_____");
  }, texto);
}

/** Compara o digitado com as respostas aceitas, sem cobrar maiúscula, acento, apóstrofo tipográfico ou espaço a mais. */
function acertou(digitado, aceitas) {
  const limpo = (s) => s.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase().replaceAll("’", "'").replace(/[\s-]+/g, " ").trim();
  return aceitas.some((a) => limpo(a) === limpo(digitado));
}

// ---------- estado local ----------
/** Objeto guardado no aparelho; existe porque `ler` devolve lista quando a chave não existe. */
const lerObjeto = (chave) => { const v = ler(chave); return Array.isArray(v) ? {} : v; };

/** Progresso no formato que vai ao servidor: agenda (e) e "já sei" com a hora da última mudança (s). */
function progressoLocal() {
  const sei = new Set(ler("lex.sei")), horas = lerObjeto("lex.seiT");
  const s = Object.fromEntries([...new Set([...sei, ...Object.keys(horas)])].map((id) => [id, [sei.has(id) ? 1 : 0, horas[id] || 0]]));
  return { e: lerObjeto("lex.estudo"), s };
}

function guardarProgresso({ e, s }) {
  gravar("lex.estudo", e);
  gravar("lex.sei", Object.keys(s).filter((id) => s[id][0]));
  gravar("lex.seiT", Object.fromEntries(Object.entries(s).map(([id, r]) => [id, r[1]])));
}

// ---------- servidor ----------
const codigoAtual = () => { const c = ler("lex.codigo"); return typeof c === "string" ? c : null; };

/** Busca o progresso remoto, junta com o local e devolve o resultado; falha de rede só vira aviso. */
async function sincronizar() {
  const codigo = codigoAtual();
  if (!codigo) return "";
  const cabecalhos = { "x-lex-codigo": codigo };
  try {
    const r = await fetch("api/sync", { headers: cabecalhos });
    if (!r.ok) throw new Error(r.status);
    const { progresso } = await r.json();
    const junto = juntar(progressoLocal(), progresso); // lê o local depois da espera, para não perder respostas
    guardarProgresso(junto);
    const p = await fetch("api/sync", { method: "PUT", headers: cabecalhos, body: JSON.stringify(junto) });
    if (!p.ok) throw new Error(p.status);
    return "Sincronizado ✓";
  } catch (erro) {
    console.warn("sincronização", erro);
    return "Não sincronizou agora; o progresso continua neste aparelho.";
  }
}

let esperaSync;
/** Sincroniza alguns segundos após a última mudança, para não fazer um pedido por resposta. */
function agendarSync() {
  clearTimeout(esperaSync);
  if (codigoAtual()) esperaSync = setTimeout(sincronizar, 5000);
}

let enviando = false;
/** Envia os reportes pendentes; os que falharem por rede ou servidor ficam para a próxima tentativa. */
async function enviarReportes() {
  if (enviando) return;
  enviando = true;
  try {
    for (const item of ler("lex.reportes").filter((r) => r.pendente)) {
      const { sense_id, text, motivo } = item;
      const r = await fetch("api/sync", { method: "POST", body: JSON.stringify({ sense_id, text, motivo }) });
      if (!r.ok && r.status !== 400 && r.status !== 413) break; // recusado de vez não adianta repetir
      gravar("lex.reportes", ler("lex.reportes").map((x) => (x.sense_id === sense_id ? { ...x, pendente: false } : x)));
    }
  } catch { /* sem rede */ } finally { enviando = false; }
}

// ---------- tela ----------
/** Painel do código de sincronização: gerar, colar, sincronizar ou esquecer. */
function painelSync() {
  const codigo = codigoAtual();
  const aviso = el("p", { class: "aviso" });
  const usar = async (novo) => {
    gravar("lex.codigo", novo);
    await sincronizar();
    desenharRota();
  };
  const campo = el("input", { "aria-label": "código de sincronização", placeholder: "cole um código", value: codigo, readonly: Boolean(codigo) });
  const botoes = codigo
    ? [el("button", { onclick: async () => { aviso.textContent = await sincronizar(); } }, "Sincronizar agora"),
      el("button", { onclick: () => { localStorage.removeItem("lex.codigo"); desenharRota(); } }, "Esquecer neste aparelho")]
    : [el("button", { onclick: () => usar([...crypto.getRandomValues(new Uint8Array(16))].map((b) => b.toString(16).padStart(2, "0")).join("")) }, "Gerar código"),
      el("button", { onclick: () => {
        const novo = campo.value.replace(/[\s-]/g, "").toLowerCase();
        if (/^[0-9a-f]{32}$/.test(novo)) usar(novo);
        else aviso.textContent = "Código inválido: são 32 letras e números.";
      } }, "Usar código colado")];
  return el("details", { class: "sync" }, el("summary", {}, codigo ? "Sincronização ligada ▾" : "Sincronizar entre aparelhos ▾"),
    el("p", {}, "Sem login: quem tem o código vê e altera o progresso. Guarde-o; se perder, não há como recuperar."),
    campo, el("div", { class: "barra" }, botoes), aviso);
}

/** Uma sessão: palavra nova mostra o cartão; revisão pede a palavra em inglês e diz quando ela volta. */
function sessao(palco, fila) {
  let i = 0;
  const registrar = (id, certo) => {
    const reg = agendar(lerObjeto("lex.estudo")[id], certo, Date.now());
    gravar("lex.estudo", { ...lerObjeto("lex.estudo"), [id]: reg });
    agendarSync();
    const dias = reg.d - diaDe(Date.now());
    return `Volta em ${dias} dia${dias > 1 ? "s" : ""}.`;
  };
  const mostrar = () => {
    if (i >= fila.length) return palco.replaceChildren(el("p", { class: "aviso" }, "Fim por agora. 🎉"),
      el("button", { class: "botao", onclick: desenharRota }, "Voltar ao Estudo"));
    const v = indice.get(fila[i]);
    const conta = el("p", { class: "conta" }, `${i + 1} de ${fila.length}`);
    const seguir = el("button", { class: "botao proximo", onclick: () => { i += 1; mostrar(); } }, "Próxima →");
    if (!lerObjeto("lex.estudo")[v.id]) {
      seguir.addEventListener("click", () => { if (!sabe(v.id)) registrar(v.id); });
      return palco.replaceChildren(conta, el("p", { class: "aviso" }, "Palavra nova: volta amanhã."), cartao(v), seguir);
    }
    const buracos = v.ex?.gap?.length ? lacuna(v.ex.text, v.ex.gap) : null;
    // Empréstimos (air fryer) também constam como PT: mostrá-los na dica entregaria a resposta.
    const aceitas = [v.w, buracos?.resposta].filter(Boolean);
    const pt = traducoes(v).filter((t) => mascarar(t, aceitas) === t).join(", ");
    const definicao = mascarar(v.dp || v.d, aceitas);
    const dicas = buracos ? [el("p", { class: "pergunta-frase", lang: "en" }, buracos.frase),
      v.ex.pt && el("p", {}, mascarar(v.ex.pt, aceitas)), el("p", { class: "pt" }, pt || definicao)]
      : [el("p", { class: "aviso" }, pt ? "Como se diz em inglês?" : "Que palavra é esta?"), el("p", { class: "pergunta-frase" }, pt || definicao)];
    const campo = el("input", { "aria-label": "sua resposta", lang: "en", autocomplete: "off", autocapitalize: "off", spellcheck: "false" });
    const form = el("form", { onsubmit: (e) => {
      e.preventDefault();
      const certo = acertou(campo.value, aceitas);
      const volta = registrar(v.id, certo);
      form.replaceWith(el("p", { class: certo ? "certo" : "errado" },
        certo ? "✓ Certo! " : `✗ Era “${buracos?.resposta || v.w}”. `, volta), cartao(v), seguir);
    } }, campo, el("button", { class: "botao proximo" }, "Conferir"));
    palco.replaceChildren(conta, ...dicas.filter(Boolean), form);
    campo.focus();
  };
  mostrar();
}

/** Tela inicial do Estudo: escolha de lugares e níveis, contagem do dia e painel de sincronização. */
function telaEstudo() {
  const salvo = lerObjeto("lex.escolha");
  const escolha = { l: salvo.l || [], n: salvo.n || ["A1", "A2"] };
  const palco = el("div", {});
  const resumo = () => {
    // Com lugar escolhido, palavra sem nível CEFR entra, como na lista do lugar; no dicionário inteiro, não.
    const base = escolha.l.length ? lugares.filter((l) => escolha.l.includes(l.id)).flatMap((l) => itensDe(l).map(([, v]) => v)) : verbetes;
    const candidatos = base.filter((v) => (nivel(v) ? escolha.n.includes(nivel(v)) : escolha.l.length > 0))
      .map((v) => [nivel(v) || "A0", Math.random(), v.id]).sort((a, b) => a[0].localeCompare(b[0]) || a[1] - b[1]).map((x) => x[2]);
    const { vencidas, novas } = montarFila(lerObjeto("lex.estudo"), ler("lex.sei"), candidatos, diaDe(Date.now()));
    const fila = [...vencidas.filter((id) => indice.has(id)), ...novas];
    const proxima = Math.min(...Object.entries(lerObjeto("lex.estudo")).filter(([id]) => !sabe(id)).map(([, r]) => r.d));
    palco.replaceChildren(el("p", { class: "conta" }, `${fila.length - novas.length} para revisar e ${novas.length} novas hoje.`),
      fila.length ? el("button", { class: "botao", onclick: () => { palco.className = "sessao"; escolhas.hidden = true; sessao(palco, fila); } }, "Estudar")
        : el("p", { class: "aviso" }, Number.isFinite(proxima)
          ? `Nada para hoje. Próxima revisão em ${Math.max(1, proxima - diaDe(Date.now()))} dia(s).` : "Marque ao menos um nível."));
  };
  const marcar = (lista, valor, rotulo) => el("label", {}, el("input", { type: "checkbox", checked: lista.includes(valor), onchange: (e) => {
    if (e.target.checked) lista.push(valor); else lista.splice(lista.indexOf(valor), 1);
    gravar("lex.escolha", escolha);
    resumo();
  } }), rotulo);
  const escolhas = el("div", {}, el("div", { class: "opcoes" }, NIVEIS.map((n) => marcar(escolha.n, n, n))),
    el("details", {}, el("summary", {}, "Lugares (nenhum = dicionário inteiro) ▾"),
      el("div", { class: "opcoes" }, lugares.map((l) => marcar(escolha.l, l.id, `${ICONES[l.id]} ${l.nome}`)))),
    painelSync());
  resumo();
  return el("section", { class: "estudo" }, el("h2", {}, "Estudo"), escolhas, palco);
}

if (typeof module !== "undefined") module.exports = { diaDe, agendar, montarFila, juntar, lacuna, acertou, mascarar };
