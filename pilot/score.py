"""Pontua os jsonl de pilot/out com o validador e grava eval/fase2_piloto.md e a planilha de leitura.
Existe para comparar os geradores do piloto pela mesma régua, contra o grafo."""
import json
import random
from collections import Counter
from pathlib import Path

from lexicity import cli, validate

ROOT = Path(__file__).parent.parent
OUT = ROOT / "pilot/out"
read = lambda p: [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines()]
senses = {s["sense_id"]: s for s in read(OUT / "senses.jsonl")}
models = {p.stem: {i["sense_id"]: i for i in read(p)} for p in sorted(OUT.glob("*.jsonl")) if p.stem != "senses"}

lines = ["# Fase 2: piloto de geração (100 sentidos A1 a B1, semente 42)", "",
         "| Modelo | Aprovadas | Sem o lema | Longas | JSON inválido | PT ok | PT divergente | PT ausente no grafo | Acima do nível | Tokens/s |",
         "|---|---|---|---|---|---|---|---|---|---|"]
with cli.driver() as d:
    for name, items in models.items():
        status, pt, above = Counter(), Counter(), []
        for sense_id in senses:
            item = items.get(sense_id, {})
            if not all(k in item for k in ("text", "pt", "word_pt")):
                status["json"] += 1
                continue
            r = validate.example(d, sense_id, item["text"])
            status[r["motivo"] or "aprovado"] += 1
            above.append(r["acima_do_nivel"])
            pt[validate.pt_status(d, sense_id, item["word_pt"])] += 1
        meta = OUT / f"{name}.meta.json"
        speed = "-"
        if meta.exists():
            m = json.loads(meta.read_text())
            speed = f"{m['tokens'] / m['seconds']:.1f}"
        lines.append(f"| {name} | {status['aprovado']} | {status['sem_o_lema']} | {status['longa']} | {status['json']} "
                     f"| {pt['pt_ok']} | {pt['pt_divergente']} | {pt['pt_ausente_no_grafo']} "
                     f"| {100 * sum(above) / max(len(above), 1):.1f}% | {speed} |")
(ROOT / "eval/fase2_piloto.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))

# Leitura humana às cegas: 30 sentidos, modelos como A, B, C em ordem embaralhada por item.
rng, review, key = random.Random(7), [], []
for n, sense_id in enumerate(rng.sample(list(senses), 30), 1):
    s = senses[sense_id]
    order = rng.sample(list(models), len(models))
    review.append(f"## {n}. {s['lemma']} ({s['cefr']}): {s['definition']}\n")
    for letter, name in zip("ABC", order):
        i = models[name].get(sense_id, {})
        review.append(f"- **{letter}** [{i.get('word_pt')}] {i.get('text')} / {i.get('pt')}")
    review.append("")
    key.append(f"{n}: " + ", ".join(f"{l}={m}" for l, m in zip("ABC", order)))
(OUT / "leitura.md").write_text("\n".join(review), encoding="utf-8")
(OUT / "gabarito.txt").write_text("\n".join(key) + "\n", encoding="utf-8")
