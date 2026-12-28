// Agendamento, junção de progresso e lacuna de web/estudo.js.
const test = require("node:test");
const assert = require("node:assert/strict");
const { diaDe, agendar, montarFila, juntar, lacuna, acertou } = require("../../web/estudo.js");

const AGORA = Date.UTC(2026, 11, 27, 15);

test("acerto sobe de caixa até 32 dias e erro volta à primeira", () => {
  let reg = agendar(undefined, undefined, AGORA);
  const dias = [reg.d - diaDe(AGORA)];
  for (let i = 0; i < 6; i += 1) { reg = agendar(reg, true, AGORA); dias.push(reg.d - diaDe(AGORA)); }
  assert.deepEqual(dias, [1, 2, 4, 8, 16, 32, 32]);
  assert.equal(agendar(reg, false, AGORA).d - diaDe(AGORA), 1);
});

test("fila: vencidas primeiro, 10 novas por dia, sem as marcadas como já sei", () => {
  const hoje = diaDe(AGORA);
  const estudo = { a: { d: hoje, n: hoje - 3 }, b: { d: hoje - 2, n: hoje - 3 }, c: { d: hoje + 1, n: hoje }, x: { d: hoje, n: 0 } };
  const candidatos = ["a", "x", "s", ...Array.from({ length: 20 }, (_, i) => `n${i}`)];
  const fila = montarFila(estudo, ["x", "s"], candidatos, hoje);
  assert.deepEqual(fila.vencidas, ["b", "a"]);
  assert.equal(fila.novas.length, 9); // "c" já gastou uma vaga de hoje
  assert.equal(fila.novas[0], "n0");
});

test("junção fica com o registro mais recente, inclusive ao desmarcar o já sei", () => {
  const local = { e: { a: { t: 2 }, b: { t: 1 } }, s: { x: [0, 5], y: [1, 1] } };
  const remoto = { e: { a: { t: 1 }, b: { t: 3 }, c: { t: 1 } }, s: { x: [1, 4], y: [0, 2] } };
  assert.deepEqual(juntar(local, remoto), { e: { a: { t: 2 }, b: { t: 3 }, c: { t: 1 } }, s: { x: [0, 5], y: [0, 2] } });
  assert.deepEqual(juntar(local, null), local);
});

test("lacuna com verbo separado e resposta sem cobrar caixa", () => {
  const { frase, resposta } = lacuna("Turn the light off.", [[0, 4], [15, 18]]);
  assert.equal(frase, "_____ the light _____.");
  assert.ok(acertou("  turn  OFF ", [resposta]));
  assert.ok(!acertou("turn", [resposta]));
});

test("a dica esconde a resposta, com hífen, espaço ou maiúscula", () => {
  const { mascarar } = require("../../web/estudo.js");
  assert.equal(mascarar("O Show foi crucial.", ["show", "crucial"]), "O _____ foi _____.");
  assert.equal(mascarar("Faça o check in; F1-score.", ["check-in", "F1 score"]), "Faça o _____; _____.");
  assert.equal(mascarar("mostrar e showroom", ["show"]), "mostrar e showroom");
});
