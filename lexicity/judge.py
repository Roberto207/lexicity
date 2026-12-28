"""Juiz das frases geradas (specs/CORRECAO_FRASES.md): um LLM lê cada frase e confere sentido, classe, traduções e inglês.
Existe porque o validador só confere se a palavra aparece, e não se a frase ilustra o sentido certo."""
import csv
import json
import random
from pathlib import Path

from lexicity import generate

ITEMS = generate.BUILD.with_name("juiz_itens.jsonl")  # o que cada número de item perguntou; fica fora do git
REGEN_ITEMS = ITEMS.with_name("juiz_itens_regen.jsonl")  # idem, da segunda rodada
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
MATCH (w:Word)-[:HAS_SENSE]->(s:Sense)<-[:ILLUSTRATES]-(x:Example) WHERE x.text IS NOT NULL AND CASE WHEN $version IS NULL THEN x.status <> 'suspeito' ELSE x.prompt_version = $version END
CALL (w) { MATCH (w)-[:HAS_SENSE]->(o:Sense)-[:IN_SYNSET]->(y:Synset)
           RETURN collect({id: o.id, definition: y.definition}) AS senses }
RETURN s.id AS sense_id, w.lemma AS lemma, w.pos AS pos, x.text AS text, x.pt AS pt, x.word_pt AS word_pt, senses
ORDER BY sense_id
"""


# Marca só o par que ainda é a frase do grafo; o que foi reescrito depois do julgamento fica de fora.
Q_MARK = """
UNWIND $rows AS r
MATCH (:Sense {id: r.sense_id})<-[:ILLUSTRATES]-(x:Example {text: r.text})
SET x += CASE WHEN x.status = 'aprovado' THEN {status: 'suspeito', motivo: $motivo} ELSE {} END
RETURN DISTINCT r.sense_id AS sense_id, r.text AS text
"""
# Os outros sentidos da palavra, para o gerador saber o que evitar.
Q_REGEN = """
MATCH (w:Word)-[:HAS_SENSE]->(s:Sense)-[:IN_SYNSET]->(y:Synset) WHERE s.id IN $ids
CALL (w, s) { MATCH (w)-[:HAS_SENSE]->(o:Sense)-[:IN_SYNSET]->(z:Synset) WHERE o <> s
              RETURN collect(z.definition) AS others }
RETURN s.id AS sense_id, w.lemma AS lemma, y.pos AS pos, y.definition AS definition, s.cefr AS cefr, others
ORDER BY sense_id
"""


def items(driver, version: str | None = None) -> list[dict]:
    """Um pedido por frase, com os sentidos da palavra embaralhados e o número do pretendido.
    Entram também as frases lidas que foram trocadas depois, porque os rótulos valem para o texto antigo."""
    rows = {r["sense_id"]: r.data() for r in driver.execute_query(Q_SENTENCES, version=version, routing_="r").records}
    todo = list(rows.values())
    if version is None:
        with LABELS.open(encoding="utf-8") as f:
            todo += [rows[r["sense_id"]] | {k: r[k] for k in ("text", "pt", "word_pt")}
                     for r in csv.DictReader(f, delimiter="\t")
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


def build_again(driver) -> Path:
    """Monta um arquivo do Kaggle que julga só as frases regeneradas, para a segunda rodada caber num notebook."""
    todo = items(driver, generate.prompt_version(generate.REGEN))
    REGEN_ITEMS.write_text("".join(json.dumps({"n": n} | r, ensure_ascii=False) + "\n" for n, r in enumerate(todo)),
                           encoding="utf-8")
    path = ITEMS.with_name("kaggle_juiz_regen.py")
    generate.build_script([{"key": {"n": n}, "user": r["user"]} for n, r in enumerate(todo)], MODELS, path, JUDGE)
    print(f"{len(todo)} frases; importe no Kaggle: {path}")
    return path


def hide(flags: list[set], again: bool) -> bool:
    """Decide se os avisos dos juízes (um conjunto de checks falsos por juiz) tornam a frase suspeita.
    Na segunda rodada, sense_ok de um juiz só não basta: ele confunde sentidos vizinhos (decisão de 2026-12-26)."""
    if not again:
        return any(flags)
    return bool(set().union(*flags) - {"sense_ok"}) or all("sense_ok" in f for f in flags)


def mark(driver, items_file: Path, answers: Path, again: bool = False) -> int:
    """Grava em SUSPECTS e no grafo as frases reprovadas, para saírem da consulta e do app sem serem apagadas."""
    flags = {}
    for path in sorted(answers.rglob("*.jsonl")):
        for r in generate.read_jsonl(path):
            flags.setdefault(r["n"], {})[path.stem] = {k for k in CHECKS if not r[k]}
    asked = generate.read_jsonl(items_file)
    missing = [r["n"] for r in asked if len(flags.get(r["n"], {})) != len(MODELS)]
    if missing:  # sem a resposta dos dois juízes, a frase passaria sem ter sido conferida
        raise SystemExit(f"{len(missing)} itens sem resposta dos {len(MODELS)} juízes")
    read_by_hand = {(f["sense_id"], f["text"]) for f in generate.read_jsonl(generate.FIXES)}
    rows = [{"sense_id": r["sense_id"], "text": r["text"], "rodada": 1 + again,
             "avisos": sorted(set().union(*flags[r["n"]].values()))}
            for r in asked if hide(list(flags[r["n"]].values()), again) and (r["sense_id"], r["text"]) not in read_by_hand]
    return hide_rows(driver, rows, "juiz")


def hide_rows(driver, rows: list[dict], motivo: str) -> int:
    """Marca no grafo e acrescenta a SUSPECTS os pares (sense_id, text) que ainda são frase do grafo.
    Existe porque juízes e reportes de visitantes escondem a frase do mesmo jeito."""
    found = {(r["sense_id"], r["text"]) for r in driver.execute_query(Q_MARK, rows=rows, motivo=motivo).records}
    old = generate.read_jsonl(generate.SUSPECTS) if generate.SUSPECTS.exists() else []
    known = {(r["sense_id"], r["text"]) for r in old}
    new = [r for r in rows if (r["sense_id"], r["text"]) in found - known]
    generate.SUSPECTS.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in old + new), encoding="utf-8")
    print(f"{len(found)} frases suspeitas no grafo ({len(new)} novas em {generate.SUSPECTS.name})")
    return len(found)


def build_regen(driver) -> Path:
    """Monta o arquivo do Kaggle que reescreve as suspeitas da primeira rodada, citando os sentidos a evitar."""
    ids = sorted({s["sense_id"] for s in generate.read_jsonl(generate.SUSPECTS) if s["rodada"] == 1})
    rows = [r.data() for r in driver.execute_query(Q_REGEN, ids=ids, routing_="r").records]
    for r in rows:
        r["cefr"] = min(r["cefr"]) if r["cefr"] else "unrated, write for A2"
    asked = generate.example_items(rows)
    for item, r in zip(asked, rows):
        if r["others"]:
            item["user"] += "\nother senses, do not use: " + "; ".join(d[:MAX_DEFINITION] for d in r["others"][:MAX_SENSES - 1])
    path = ITEMS.with_name("kaggle_regen.py")
    generate.build_script(asked, generate.GEMMA, path, generate.REGEN)
    print(f"{len(asked)} sentidos; importe no Kaggle: {path}")
    return path
