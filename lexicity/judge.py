"""Juiz das frases geradas (specs/CORRECAO_FRASES.md): um LLM lê cada frase e diz que sentido ela usa.
Existe porque o validador só confere se a palavra aparece, e não se a frase ilustra o sentido certo."""
import csv
import json
import random
from pathlib import Path

from lexicity import generate

ITEMS = generate.BUILD.with_name("juiz_itens.jsonl")  # o que cada número de item perguntou; fica fora do git
LABELS = generate.REPORT.with_name("frases_lidas.tsv")  # frases já lidas e classificadas, para medir o juiz
MAX_SENSES, MAX_DEFINITION = 12, 130  # cabem, com o prompt, nos 1.024 tokens de cada vaga do servidor
MODELS = {"qwen3.5-9b-q8": ("unsloth/Qwen3.5-9B-GGUF", "Qwen3.5-9B-Q8_0.gguf",
                            "3885219b6810b007914f3a7950a8d1b469d598a5"), **generate.GEMMA}
JUDGE = generate.Task("prompt_judge.txt", 0.0, 120, {
    "type": "object", "additionalProperties": False, "required": ["best", "fits", "word_pt_ok", "pt_ok", "english_ok"],
    "properties": {"best": {"type": "integer"}, "fits": {"type": "array", "items": {"type": "integer"}, "maxItems": 6},
                   **{k: {"type": "boolean"} for k in ("word_pt_ok", "pt_ok", "english_ok")}}})
POS = {"n": "noun", "v": "verb", "a": "adjective", "s": "adjective", "r": "adverb", "c": "conjunction", "p": "preposition"}

Q_SENTENCES = """
MATCH (w:Word)-[:HAS_SENSE]->(s:Sense)<-[:ILLUSTRATES]-(x:Example) WHERE x.text IS NOT NULL
CALL (w) { MATCH (w)-[:HAS_SENSE]->(o:Sense)-[:IN_SYNSET]->(y:Synset)
           RETURN collect({id: o.id, definition: y.definition}) AS senses }
RETURN s.id AS sense_id, w.lemma AS lemma, w.pos AS pos, x.text AS text, x.pt AS pt, x.word_pt AS word_pt, senses
ORDER BY sense_id
"""


def items(driver) -> list[dict]:
    """Um pedido por frase, com os sentidos da palavra embaralhados e sem dizer qual era o pretendido.
    Entram também as frases lidas que foram trocadas depois, porque os rótulos valem para o texto antigo."""
    rows = {r["sense_id"]: r.data() for r in driver.execute_query(Q_SENTENCES, routing_="r").records}
    todo = list(rows.values())
    with LABELS.open(encoding="utf-8") as f:
        todo += [rows[r["sense_id"]] | {k: r[k] for k in ("text", "pt", "word_pt")} for r in csv.DictReader(f, delimiter="\t")
                 if r["sense_id"] in rows and r["text"] != rows[r["sense_id"]]["text"]]
    out = []
    for r in todo:
        rng = random.Random(r["sense_id"])  # ordem fixa por sentido, para o arquivo ser reproduzível
        target = [s for s in r["senses"] if s["id"] == r["sense_id"]]
        others = [s for s in r["senses"] if s["id"] != r["sense_id"]]
        senses = target + rng.sample(others, min(len(others), MAX_SENSES - 1))
        rng.shuffle(senses)
        listed = "\n".join(f"{n}) {s['definition'][:MAX_DEFINITION]}" for n, s in enumerate(senses, 1))
        out.append({"sense_id": r["sense_id"], "text": r["text"], "sense_ids": [s["id"] for s in senses],
                    "user": f"WORD: {r['lemma']} ({POS[r['pos']]})\nSENTENCE: {r['text']}\nPT: {r['pt']}\n"
                            f"WORD_PT: {r['word_pt']}\nDEFINITIONS:\n{listed}"})
    return out


def build(driver) -> list[Path]:
    """Monta dois arquivos do Kaggle, cada um com metade das frases e os dois juízes, para rodarem em paralelo.
    Só o número do item sobe; o resto fica em ITEMS, porque o grafo pode mudar antes de o resultado voltar."""
    todo, paths = items(driver), []
    ITEMS.write_text("".join(json.dumps({"n": n} | r, ensure_ascii=False) + "\n" for n, r in enumerate(todo)), encoding="utf-8")
    asked = [{"key": {"n": n}, "user": r["user"]} for n, r in enumerate(todo)]
    for half in (0, 1):
        paths.append(ITEMS.with_name(f"kaggle_juiz_parte{half + 1}.py"))
        generate.build_script(asked[half::2], MODELS, paths[-1], JUDGE)
    print(f"{len(todo)} frases; importe no Kaggle: {', '.join(map(str, paths))}")
    return paths
