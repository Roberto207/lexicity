"""Juiz das frases geradas (specs/CORRECAO_FRASES.md): um LLM lê cada frase e confere sentido, classe, traduções e inglês.
Existe porque o validador só confere se a palavra aparece, e não se a frase ilustra o sentido certo."""
import csv
import json
import random
from pathlib import Path

from lexicity import generate

ITEMS = generate.BUILD.with_name("juiz_itens.jsonl")  # o que cada número de item perguntou; fica fora do git
LABELS = generate.REPORT.with_name("frases_lidas.tsv")  # frases já lidas e classificadas, para medir o juiz
MAX_SENSES, MAX_DEFINITION = 12, 130  # cabem, com o prompt, no contexto de cada vaga do servidor (kaggle_body.py)
# Mistura de especialistas: só parte dos parâmetros roda por token, então são rápidos para o tamanho. Cabem nas duas T4.
MODELS = {"gemma-4-26b-a4b-q5": ("unsloth/gemma-4-26B-A4B-it-GGUF", "gemma-4-26B-A4B-it-UD-Q5_K_M.gguf",
                                 "c099eb48e663fd284577b04978a94ffccb261841"),
          "qwen3.6-35b-a3b-q4": ("unsloth/Qwen3.6-35B-A3B-GGUF", "Qwen3.6-35B-A3B-UD-Q4_K_S.gguf",
                                 "a483e9e6cbd595906af30beda3187c2663a1118c")}
CHECKS = ("sense_ok", "pos_ok", "word_pt_ok", "pt_ok", "english_ok")
# "note" vem primeiro para o modelo escrever o motivo antes de decidir.
JUDGE = generate.Task("prompt_judge.txt", 0.0, 200, {
    "type": "object", "additionalProperties": False, "required": ["note", *CHECKS, "verdict"],
    "properties": {"note": {"type": "string", "maxLength": 240}, **{k: {"type": "boolean"} for k in CHECKS},
                   "verdict": {"type": "string", "enum": ["ok", "minor", "serious"]}}})
POS = {"n": "noun", "v": "verb", "a": "adjective", "s": "adjective", "r": "adverb", "c": "conjunction", "p": "preposition"}

Q_SENTENCES = """
MATCH (w:Word)-[:HAS_SENSE]->(s:Sense)<-[:ILLUSTRATES]-(x:Example) WHERE x.text IS NOT NULL
CALL (w) { MATCH (w)-[:HAS_SENSE]->(o:Sense)-[:IN_SYNSET]->(y:Synset)
           RETURN collect({id: o.id, definition: y.definition}) AS senses }
RETURN s.id AS sense_id, w.lemma AS lemma, w.pos AS pos, x.text AS text, x.pt AS pt, x.word_pt AS word_pt, senses
ORDER BY sense_id
"""


def items(driver) -> list[dict]:
    """Um pedido por frase, com os sentidos da palavra embaralhados e o número do pretendido.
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
                            f"WORD_PT: {r['word_pt']}\nDEFINITIONS:\n{listed}\n"
                            f"TARGET: {senses.index(target[0]) + 1}"})
    return out


def build(driver, calibration: bool = False) -> list[Path]:
    """Monta dois arquivos do Kaggle, cada um com metade das frases e os dois juízes, para rodarem em paralelo.
    Com calibration, é um arquivo só, com as frases já lidas, para medir os juízes antes de gastar GPU no lote. Só o número do item sobe; o resto fica em ITEMS, porque o grafo pode mudar antes de o resultado voltar."""
    todo, paths = items(driver), []
    ITEMS.write_text("".join(json.dumps({"n": n} | r, ensure_ascii=False) + "\n" for n, r in enumerate(todo)), encoding="utf-8")
    asked = [{"key": {"n": n}, "user": r["user"]} for n, r in enumerate(todo)]
    if calibration:
        with LABELS.open(encoding="utf-8") as f:
            read = {(r["sense_id"], r["text"]) for r in csv.DictReader(f, delimiter="\t")}
        asked = [a for a, r in zip(asked, todo) if (r["sense_id"], r["text"]) in read]
        paths.append(ITEMS.with_name("kaggle_juiz_calibracao.py"))
        generate.build_script(asked, MODELS, paths[0], JUDGE)
    for half in () if calibration else (0, 1):
        paths.append(ITEMS.with_name(f"kaggle_juiz_parte{half + 1}.py"))
        generate.build_script(asked[half::2], MODELS, paths[-1], JUDGE)
    print(f"{len(asked)} frases; importe no Kaggle: {', '.join(map(str, paths))}")
    return paths
