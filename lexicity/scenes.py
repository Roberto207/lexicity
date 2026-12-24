"""Vocabulário das cenas (specs/DEFINE.md Fase 2, R5, R9, R10 e R12): o LLM propõe palavras e escolhe o
sentido de cada uma numa lista tirada do grafo. São duas idas ao Kaggle porque o Neo4j é local."""
import csv
import json
import re
import tomllib
import unicodedata
import uuid
from collections import Counter
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

from lexicity import generate, validate
from lexicity.queries import lemmas

ROOT = Path(__file__).resolve().parent.parent
SCENES = tomllib.loads((ROOT / "scenes.toml").read_text(encoding="utf-8"))
REVIEW = ROOT / "eval" / "fase2_cenas_revisao.tsv"  # revisão: scene, pos, lemma, sentido, motivo (ver load)
EXTRA = ROOT / "lexico_extra.jsonl"  # palavras que o WordNet não tem: scenes, pos, lemma, definition, pt, hypernym, cefr_est, model
POS = {"noun": "n", "verb": "v", "adv": "r", "conj": "c", "prep": "p"}  # cenas só usam noun e verb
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

# source = 'llm' separa estes nós dos do WordNet: é o que permite contá-los à parte e apagá-los de uma vez.
# cefr_est é estimativa do LLM e não vai para s.cefr, que só tem nível de fonte publicada.
Q_EXTRA = """
UNWIND $rows AS r
OPTIONAL MATCH (h:Synset {id: r.hypernym, pos: r.pos})
WITH r, h WHERE h IS NOT NULL OR NOT r.pos IN ['n', 'v']
MERGE (y:Synset {id: r.id}) SET y.pos = r.pos, y.definition = r.definition, y.source = 'llm', y.model = r.model
FOREACH (_ IN CASE WHEN h IS NULL THEN [] ELSE [1] END | MERGE (y)-[:HYPERNYM]->(h))
MERGE (w:Word {id: 'en|' + r.lemma + '|' + r.pos})
  ON CREATE SET w.lemma = r.lemma, w.lang = 'en', w.pos = r.pos, w.source = 'llm'
MERGE (s:Sense {id: r.id}) SET s.lang = 'en', s.source = 'llm', s.cefr_est = r.cefr_est
MERGE (w)-[:HAS_SENSE]->(s) MERGE (s)-[:IN_SYNSET]->(y)
WITH r, y UNWIND r.pt AS pt
MERGE (p:Word {id: 'pt|' + pt + '|' + r.pos})
  ON CREATE SET p.lemma = pt, p.lang = 'pt', p.pos = r.pos, p.source = 'llm'
MERGE (t:Sense {id: r.id + '|' + pt}) SET t.lang = 'pt', t.source = 'llm'
MERGE (p)-[:HAS_SENSE]->(t) MERGE (t)-[:IN_SYNSET]->(y)
RETURN count(DISTINCT y) AS n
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


def _bare(word: str) -> str:
    """Palavra sem caixa, acento, espaço, hífen nem ponto, para comparar grafias da mesma palavra."""
    return re.sub(r"[\s\-_.']", "", unicodedata.normalize("NFD", word).encode("ascii", "ignore").decode().lower())


@lru_cache(maxsize=None)
def _spellings(driver) -> dict[tuple[str, str], str]:
    """(classe, grafia reduzida) -> lema do WordNet, lido uma vez por conexão."""
    records = driver.execute_query(
        "MATCH (w:Word {lang: 'en'}) WHERE w.pos IN ['n', 'v'] AND w.source IS NULL "
        "RETURN w.pos AS pos, w.lemma AS lemma ORDER BY lemma DESC", routing_="r").records
    return {(r["pos"], _bare(r["lemma"])): r["lemma"] for r in records}


def proposed(driver, path: Path) -> list[tuple[str, str, str]]:
    """Palavras propostas, como (cena, classe, lema), sem repetição e na grafia do grafo quando ela existe lá
    (t-shirt -> T-shirt, checkin -> check in): sem isso, pareceriam faltar e seriam criadas em duplicata."""
    out = {}
    for r in _read(path):
        for word in r.get("words", []):
            w = word.strip().lower().replace("_", " ")
            if w and not candidates(driver, w, r["pos"]):
                w = _spellings(driver).get((POS[r["pos"]], _bare(w)), w)
            if w:
                out[r["scene"], r["pos"], w] = None
    return list(out)


def candidates(driver, lemma: str, pos: str) -> list[dict]:
    """Sentidos que o grafo tem para a palavra nessa classe: a lista fechada em que o LLM escolhe."""
    return [r.data() for r in driver.execute_query(
        Q_CANDIDATES, lemmas=lemmas(driver, lemma), pos=POS[pos], limit=MAX_SENSES, routing_="r").records]


def build_senses(driver, words: Path, path: Path) -> int:
    """Segunda ida: um pedido por palavra que existe no grafo, com os sentidos numerados."""
    items = []
    for scene, pos, lemma in proposed(driver, words):
        senses = candidates(driver, lemma, pos)
        if senses:
            listed = "\n".join(f"{n}) {s['definition'][:160]}" for n, s in enumerate(senses, 1))
            items.append({"key": {"scene": scene, "pos": pos, "lemma": lemma, "sense_ids": [s["id"] for s in senses]},
                          "user": f"{_place(scene)}\nWORD: {lemma}\nPART OF SPEECH: {pos}\n{listed}"})
    generate.build_script(items, generate.GEMMA, path, SENSE)
    return len(items)


def _extra() -> list[dict]:
    """Palavras novas do EXTRA, com o id que elas têm no grafo."""
    rows = _read(EXTRA) if EXTRA.exists() else []
    return [r | {"pos": POS[r["pos"]], "id": f"llm-{r['lemma'].replace(' ', '_')}-{POS[r['pos']]}"} for r in rows]


def load_extra(driver) -> int:
    """Grava no grafo as palavras que o WordNet não tem, escritas por LLM e revisadas, para cenas e frases poderem usá-las.
    Falha se faltar o hiperônimo de um substantivo ou verbo, porque a palavra ficaria de fora sem aviso."""
    rows = _extra()
    written = driver.execute_query(Q_EXTRA, rows=rows).records[0]["n"]
    if written != len(rows):
        raise SystemExit(f"{len(rows) - written} palavras com hiperônimo inexistente ou de outra classe em {EXTRA.name}")
    return written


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
    A revisão (REVIEW) é reaplicada aqui, para sobreviver a uma recarga. A coluna sentido diz o que fazer:
    vazia retira a palavra da cena, "-" anula o sentido escolhido, e um id o corrige ou acrescenta a palavra."""
    answers = {(a["scene"], a["pos"], a["lemma"]): a for a in _read(senses)}
    review = {}
    if REVIEW.exists():
        with REVIEW.open(encoding="utf-8") as f:
            review = {(r["scene"], r["pos"], r["lemma"]): r for r in csv.DictReader(f, delimiter="\t")}
    run = {"run_id": str(uuid.uuid4()), "at": datetime.now(timezone.utc).isoformat()}
    keys = proposed(driver, words)
    extra = {(c, r["pos"], r["lemma"]): r for r in _extra() for c in r["scenes"]}
    # Entram também as palavras novas que o LLM das cenas não propôs, nas cenas presentes no arquivo.
    present, names = {k[0] for k in keys}, {v: k for k, v in POS.items()}
    keys += [k for c, p, w in extra if c in present and (k := (c, names[p], w)) not in set(keys)]
    keys += [k for k, r in review.items() if k[0] in present and len(r["sentido"]) > 1 and k not in set(keys)]
    rows = []
    for key in keys:
        scene, pos, lemma = key
        status, sense_id = _status(driver, lemma, answers.get(key))
        fix = review.get(key)
        if fix and fix["sentido"] == "-":
            status, sense_id = "sem_sentido_na_cena", None
        elif fix and fix["sentido"]:
            status, sense_id = validate.scene_item(driver, lemma, fix["sentido"]), fix["sentido"]
        new = extra.get((scene, POS[pos], lemma)) if status in ("fora_do_lexico", "sem_sentido_na_cena") else None
        if new:
            sense_id = new["id"]
            status = validate.scene_item(driver, lemma, sense_id)
        if fix and not fix["sentido"]:
            status = "fora_da_cena"
        origin = {"model": new["model"]} if new else answers.get(key, {})
        props = {"pos": pos, "lemma": lemma, "status": status, "motivo": fix and fix["motivo"], **run,
                 **{k: origin[k] for k in ("model", "model_revision", "prompt_version", "run_id", "at") if k in origin}}
        info = SCENES.get(scene, {"name": scene, "anchor": None})
        rows.append({"scene": scene, "name": info["name"], "anchor": info["anchor"], "sense_id": sense_id, "props": props})
    for scene in {r["scene"] for r in rows}:
        driver.execute_query(Q_CLEAR, scene=scene)
    driver.execute_query(Q_ITEMS, rows=rows)
    return Counter((r["scene"], r["props"]["pos"], r["props"]["status"]) for r in rows)
