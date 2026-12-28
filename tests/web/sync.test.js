// web/api/sync.js com um Redis simulado no lugar do fetch.
const test = require("node:test");
const assert = require("node:assert/strict");

process.env.KV_REST_API_URL = "https://redis.teste";
process.env.KV_REST_API_TOKEN = "t";

const banco = new Map();
let fora = false;
global.fetch = async (url, { body }) => {
  if (fora) throw new Error("fora do ar");
  return Response.json(JSON.parse(body).map(([cmd, chave, a, ...resto]) => {
    if (cmd === "INCR") banco.set(chave, (banco.get(chave) || 0) + 1);
    if (cmd === "SET") banco.set(chave, a);
    if (cmd === "LPUSH") banco.set(chave, [a, ...(banco.get(chave) || [])]);
    if (cmd === "EXISTS") return { result: banco.has(chave) ? 1 : 0 };
    if (cmd === "LLEN") return { result: (banco.get(chave) || []).length };
    return { result: banco.get(chave) ?? null };
  }));
};

const CODIGO = "0123456789abcdef0123456789abcdef";
const PROGRESSO = { e: { "id-1": { c: 1, d: 20000, n: 19999, t: 5 } }, s: { "id-2": [1, 7] } };

async function pedir(method, { codigo = CODIGO, corpo, ip = "1.1.1.1" } = {}) {
  const { default: api } = await import("../../web/api/sync.js");
  const r = await api.fetch(new Request("https://app.teste/api/sync", { method, body: corpo,
    headers: { "x-lex-codigo": codigo, "x-real-ip": ip } }));
  return [r.status, await r.json()];
}

test("guarda e devolve o progresso sob o hash do código", async () => {
  assert.equal((await pedir("PUT", { corpo: JSON.stringify(PROGRESSO) }))[0], 200);
  assert.deepEqual((await pedir("GET"))[1], { progresso: PROGRESSO });
  assert.ok(![...banco.keys()].some((k) => k.includes(CODIGO) || k.includes("1.1.1.1")));
});

test("recusa código, formato e tamanho inválidos", async () => {
  assert.equal((await pedir("GET", { codigo: "abc" }))[0], 400);
  assert.equal((await pedir("PUT", { corpo: '{"e":{"a":"lixo"},"s":{}}' }))[0], 400);
  assert.equal((await pedir("PUT", { corpo: "x".repeat(300_001) }))[0], 413);
  assert.equal((await pedir("POST", { corpo: "x".repeat(2049) }))[0], 413);
});

test("reporte guarda só os campos esperados e há limite por IP", async () => {
  const corpo = JSON.stringify({ sense_id: "s", text: "frase", motivo: "erro", extra: "não" });
  assert.equal((await pedir("POST", { corpo, ip: "2.2.2.2" }))[0], 200);
  assert.deepEqual(Object.keys(JSON.parse(banco.get("lex:reportes")[0])), ["sense_id", "text", "motivo", "at"]);
  for (let i = 0; i < 9; i += 1) await pedir("POST", { corpo, ip: "2.2.2.2" });
  assert.equal((await pedir("POST", { corpo, ip: "2.2.2.2" }))[0], 429);
});

test("um IP não cria códigos sem fim nem apaga reportes antigos", async () => {
  const status = [];
  for (let i = 0; i < 7; i += 1) status.push((await pedir("PUT", { codigo: `${i}`.repeat(32), corpo: JSON.stringify(PROGRESSO), ip: "4.4.4.4" }))[0]);
  assert.deepEqual(status, [200, 200, 200, 200, 200, 429, 429]);
  banco.set("lex:reportes", Array(1000).fill("antigo"));
  assert.equal((await pedir("POST", { corpo: JSON.stringify({ sense_id: "s", text: "f" }), ip: "5.5.5.5" }))[0], 503);
  assert.equal(banco.get("lex:reportes")[999], "antigo");
});

test("Redis fora do ar vira 503", async () => {
  fora = true;
  assert.equal((await pedir("GET", { ip: "3.3.3.3" }))[0], 503);
});
