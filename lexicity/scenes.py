"""Vocabulário das cenas (specs/DEFINE.md Fase 2, R5, R9, R10 e R12): o LLM propõe palavras e escolhe o
sentido de cada uma numa lista tirada do grafo. São duas idas ao Kaggle porque o Neo4j é local."""
import csv
import json
import tomllib
import uuid
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from lexicity import generate, validate
from lexicity.queries import lemmas

ROOT = Path(__file__).resolve().parent.parent
SCENES = tomllib.loads((ROOT / "scenes.toml").read_text(encoding="utf-8"))
REVIEW = ROOT / "eval" / "fase2_cenas_revisao.tsv"  # palavras que não pertencem à cena: scene, pos, lemma, motivo
POS = {"noun": "n", "verb": "v"}
ASKED = {"noun": 45, "verb": 35}  # pedidos por cena; a meta é sobrarem ao menos 30 de cada (R9)
MAX_SENSES = 20  # 39 palavras do WordNet têm mais que isso; as com CEFR vêm primeiro

WORDS = generate.Task("prompt_scene_words.txt", 0.7, 700, None)  # o schema depende da classe: vai em cada item
SENSE = generate.Task("prompt_scene_sense.txt", 0.0, 20, {
    "type": "object", "additionalProperties": False, "required": ["choice"], "properties": {"choice": {"type": "integer"}}})

Q_CANDIDATES = """
UNWIND range(0, size($lemmas) - 1) AS i
MATCH (w:Word)-[:HAS_SENSE]->(s:Sense)-[:IN_SYNSET]->(y:Synset) WHERE w.id = 'en|' + $lemmas[i] + '|' + $pos
RETURN s.id AS id, y.definition AS definition
ORDER BY s.cefr IS NULL, i, s.id LIMIT $limit
"""
Q_CLEAR = "MATCH (:Scene {id: $scene})-[:HAS_ITEM]->(i:SceneItem) DETACH DELETE i"
# O item é um nó próprio, e não uma aresta cena -> sentido, porque palavra rejeitada não tem sentido a ligar.
Q_ITEMS = """
UNWIND $rows AS r
MERGE (c:Scene {id: r.scene}) SET c.name = r.name, c.anchor = r.anchor
CREATE (c)-[:HAS_ITEM]->(i:SceneItem) SET i = r.props
WITH i, r MATCH (s:Sense {id: r.sense_id})
CREATE (i)-[:OF_SENSE]->(s)
"""


def _read(path: Path) -> list[dict]:
    """Itens de um .jsonl baixado do Kaggle."""
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def _place(scene: str) -> str:
    """Descrição da cena como o LLM a recebe; focus dirige o vocabulário quando o nome do lugar não basta."""
    s = SCENES[scene]
    return f"PLACE: {s['name']}" + (f"\nFOCUS: {s['focus']}" if "focus" in s else "")


def build_words(path: Path) -> int:
    """Primeira ida: um pedido por cena e classe, com a quantidade de palavras imposta pelo schema."""
    items = []
    for scene in SCENES:
        for pos, n in ASKED.items():
            schema = {"type": "object", "additionalProperties": False, "required": ["words"], "properties": {
                "words": {"type": "array", "items": {"type": "string"}, "minItems": n, "maxItems": n}}}
            items.append({"key": {"scene": scene, "pos": pos}, "schema": schema,
                          "user": f"{_place(scene)}\nPART OF SPEECH: {pos}\nNumber of words: {n}"})
    generate.build_script(items, generate.GEMMA, path, WORDS)
    return len(items)


def proposed(path: Path) -> list[tuple[str, str, str]]:
    """Palavras propostas, como (cena, classe, lema), sem repetição e com a grafia normalizada."""
    return list(dict.fromkeys((r["scene"], r["pos"], w.strip().lower().replace("_", " "))
                              for r in _read(path) for w in r.get("words", []) if w.strip()))


def candidates(driver, lemma: str, pos: str) -> list[dict]:
    """Sentidos que o grafo tem para a palavra nessa classe: a lista fechada em que o LLM escolhe."""
    return [r.data() for r in driver.execute_query(
        Q_CANDIDATES, lemmas=lemmas(driver, lemma), pos=POS[pos], limit=MAX_SENSES, routing_="r").records]


def build_senses(driver, words: Path, path: Path) -> int:
    """Segunda ida: um pedido por palavra que existe no grafo, com os sentidos numerados."""
    items = []
    for scene, pos, lemma in proposed(words):
        senses = candidates(driver, lemma, pos)
        if senses:
            listed = "\n".join(f"{n}) {s['definition'][:160]}" for n, s in enumerate(senses, 1))
            items.append({"key": {"scene": scene, "pos": pos, "lemma": lemma, "sense_ids": [s["id"] for s in senses]},
                          "user": f"{_place(scene)}\nWORD: {lemma}\nPART OF SPEECH: {pos}\n{listed}"})
    generate.build_script(items, generate.GEMMA, path, SENSE)
    return len(items)


def _status(driver, lemma: str, answer: dict | None) -> tuple[str, str | None]:
    """Status (R5) e sentido de uma palavra, a partir da resposta do LLM; None = não havia sentido a escolher."""
    if answer is None:
        return "fora_do_lexico", None
    choice, ids = answer.get("choice"), answer["sense_ids"]
    if not isinstance(choice, int):
        return "json_invalido", None
    if choice == 0:
        return "sem_sentido_na_cena", None
    if not 1 <= choice <= len(ids):
        return "sentido_invalido", None
    return validate.scene_item(driver, lemma, ids[choice - 1]), ids[choice - 1]


def load(driver, words: Path, senses: Path) -> Counter:
    """Valida e grava as cenas (R10), trocando o conteúdo anterior das cenas presentes no arquivo.
    A revisão de pertinência (REVIEW) é reaplicada aqui, para sobreviver a uma recarga."""
    answers = {(a["scene"], a["pos"], a["lemma"]): a for a in _read(senses)}
    removed = {}
    if REVIEW.exists():
        with REVIEW.open(encoding="utf-8") as f:
            removed = {(r["scene"], r["pos"], r["lemma"]): r["motivo"] for r in csv.DictReader(f, delimiter="\t")}
    run = {"run_id": str(uuid.uuid4()), "at": datetime.now(timezone.utc).isoformat()}
    rows = []
    for key in proposed(words):
        scene, pos, lemma = key
        status, sense_id = _status(driver, lemma, answers.get(key))
        if key in removed:
            status = "fora_da_cena"
        origin = answers.get(key, {})
        props = {"pos": pos, "lemma": lemma, "status": status, "motivo": removed.get(key), **run,
                 **{k: origin[k] for k in ("model", "model_revision", "prompt_version", "run_id", "at") if k in origin}}
        info = SCENES.get(scene, {"name": scene, "anchor": None})
        rows.append({"scene": scene, "name": info["name"], "anchor": info["anchor"], "sense_id": sense_id, "props": props})
    for scene in {r["scene"] for r in rows}:
        driver.execute_query(Q_CLEAR, scene=scene)
    driver.execute_query(Q_ITEMS, rows=rows)
    return Counter((r["scene"], r["props"]["pos"], r["props"]["status"]) for r in rows)
