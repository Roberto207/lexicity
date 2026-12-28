// Função da Vercel: guarda o progresso de quem tem um código e recebe reportes, na Upstash pela API REST.
// Qualquer visitante chama, então tudo que entra é limitado e validado. Sem npm: só fetch.
import { createHash } from "node:crypto";

const ANO = 60 * 60 * 24 * 365;
const MAX_PROGRESSO = 300_000, MAX_REPORTE = 2048; // bytes; o progresso cabe uns 4 mil palavras
const MAX_REPORTES = 1000, NOVOS_POR_DIA = 5; // lista de reportes; códigos novos por IP
const POR_MINUTO = { progresso: 30, reporte: 10 };

const sha = (s) => createHash("sha256").update(s).digest("hex");
const resposta = (status, corpo) => Response.json(corpo, { status, headers: { "cache-control": "no-store" } });
const texto = (v, min, max) => typeof v === "string" && v.length >= min && v.length <= max;
const inteiro = (v) => Number.isInteger(v) && v >= 0;
const objeto = (v) => v !== null && typeof v === "object" && !Array.isArray(v);
const idValido = (id) => /^[\p{L}\p{N}._-]{1,80}$/u.test(id);

/** Manda comandos à Upstash e devolve os resultados; lança se o Redis falhar ou a cota acabar, para virar 503. */
async function redis(...comandos) {
  const r = await fetch(`${process.env.KV_REST_API_URL.replace(/\/$/, "")}/pipeline`, { method: "POST",
    headers: { Authorization: `Bearer ${process.env.KV_REST_API_TOKEN}` }, body: JSON.stringify(comandos),
    signal: AbortSignal.timeout(8000) });
  const itens = await r.json();
  if (!r.ok || itens.some((i) => i.error)) throw new Error(`upstash ${r.status}`);
  return itens.map((i) => i.result);
}

/** Confere o formato do progresso, para a chave não virar depósito de dados arbitrários. */
function progressoValido(p) {
  return objeto(p) && objeto(p.e) && objeto(p.s) && Object.keys(p).length === 2
    && Object.entries(p.e).every(([id, r]) => idValido(id) && objeto(r) && Object.keys(r).length === 4
      && inteiro(r.c) && r.c <= 5 && inteiro(r.d) && inteiro(r.n) && inteiro(r.t))
    && Object.entries(p.s).every(([id, r]) => idValido(id) && Array.isArray(r) && r.length === 2
      && (r[0] === 0 || r[0] === 1) && inteiro(r[1]));
}

/** GET e PUT do progresso (código no cabeçalho) e POST de reporte; é a única porta do app para o servidor. */
async function atender(request) {
  const tipo = request.method === "POST" ? "reporte" : "progresso";
  if (!["GET", "PUT", "POST"].includes(request.method)) return resposta(405, { erro: "método" });
  if (!process.env.KV_REST_API_URL || !process.env.KV_REST_API_TOKEN) return resposta(503, { erro: "sem banco" });
  const codigo = request.headers.get("x-lex-codigo") || "";
  if (tipo === "progresso" && !/^[0-9a-f]{32}$/.test(codigo)) return resposta(400, { erro: "código" });

  const ip = request.headers.get("x-real-ip") || (request.headers.get("x-forwarded-for") || "").split(",")[0];
  const limite = `lex:lim:${tipo}:${sha(ip)}`;
  const [pedidos] = await redis(["INCR", limite], ["EXPIRE", limite, 60, "NX"]);
  if (pedidos > POR_MINUTO[tipo]) return resposta(429, { erro: "muitos pedidos" });

  const chave = `lex:prog:${sha(codigo)}`;
  if (request.method === "GET") {
    const [guardado] = await redis(["GET", chave]);
    return resposta(200, { progresso: guardado ? JSON.parse(guardado) : null });
  }

  const max = tipo === "reporte" ? MAX_REPORTE : MAX_PROGRESSO;
  if (Number(request.headers.get("content-length")) > max) return resposta(413, { erro: "grande demais" });
  const bruto = await request.text();
  if (Buffer.byteLength(bruto) > max) return resposta(413, { erro: "grande demais" });
  let dado;
  try { dado = JSON.parse(bruto); } catch { return resposta(400, { erro: "json" }); }

  if (tipo === "progresso") {
    if (!progressoValido(dado)) return resposta(400, { erro: "formato" });
    // Código novo cria uma chave que dura um ano: sem este teto, um visitante só encheria o banco.
    const [existe] = await redis(["EXISTS", chave]);
    if (!existe) {
      const novos = `lex:novo:${sha(ip)}`;
      const [criados] = await redis(["INCR", novos], ["EXPIRE", novos, 86400, "NX"]);
      if (criados > NOVOS_POR_DIA) return resposta(429, { erro: "muitos códigos novos" });
    }
    await redis(["SET", chave, JSON.stringify(dado), "EX", ANO]);
  } else {
    const { sense_id, text, motivo = "" } = dado || {};
    if (!texto(sense_id, 1, 200) || !texto(text, 1, 1000) || !texto(motivo, 0, 500)) return resposta(400, { erro: "formato" });
    const item = JSON.stringify({ sense_id, text, motivo, at: new Date().toISOString() });
    // Cheia, a lista recusa o novo em vez de apagar os antigos; o app guarda o reporte e tenta depois.
    const [quantos] = await redis(["LLEN", "lex:reportes"]);
    if (quantos >= MAX_REPORTES) return resposta(503, { erro: "lista cheia" });
    await redis(["LPUSH", "lex:reportes", item]);
  }
  return resposta(200, { ok: true });
}

export default {
  async fetch(request) {
    try { return await atender(request); } catch (erro) {
      console.error(erro.message);
      return resposta(503, { erro: "indisponível" });
    }
  },
};
