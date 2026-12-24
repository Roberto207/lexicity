"""Notas de gramática das palavras funcionais e escolha entre a e an (specs/FASE_2B.md).
Existe porque o WordNet não tem artigos nem preposições, e são eles que mais erramos vindo do português."""
import re
import tomllib
from functools import lru_cache

from lexicity import ingest

NOTES = ingest.ZIP_PATH.parent.parent / "grammar.toml"
Q_CONSTRAINTS = [
    "CREATE CONSTRAINT grammarnote_id IF NOT EXISTS FOR (n:GrammarNote) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT functionword_lemma IF NOT EXISTS FOR (n:FunctionWord) REQUIRE n.lemma IS UNIQUE",
]
# Rótulo FunctionWord, e não Word, para não mudar a busca de lemas que valida as frases geradas.
Q_LOAD = """
UNWIND $rows AS r
MERGE (n:GrammarNote {id: r.id})
SET n = r.props
WITH n, r
OPTIONAL MATCH (n)-[old:ABOUT]->() DELETE old
WITH DISTINCT n, r UNWIND r.words AS w
MERGE (f:FunctionWord {lemma: w}) SET f.source = 'grammar.toml'
MERGE (n)-[:ABOUT]->(f)
RETURN count(DISTINCT n) AS n
"""
Q_NOTES = """
MATCH (:FunctionWord {lemma: $word})<-[:ABOUT]-(n:GrammarNote)
RETURN n {.*} AS note ORDER BY n.level_est, n.id
"""


def load(driver) -> int:
    """Grava as notas do grammar.toml no grafo; recarregar atualiza as existentes, para o arquivo ser a fonte única."""
    with NOTES.open("rb") as f:
        rows = [{"id": n["id"], "words": n["words"], "props": {k: v for k, v in n.items() if k != "words"}}
                for n in tomllib.load(f)["note"]]
    for q in Q_CONSTRAINTS:
        driver.execute_query(q)
    return driver.execute_query(Q_LOAD, rows=rows).records[0]["n"]


def notes(driver, word: str) -> list[dict]:
    """Notas ligadas a uma palavra funcional, da mais básica à mais avançada; vazio se não houver."""
    return [r["note"] for r in driver.execute_query(Q_NOTES, word=word.strip().lower(), routing_="r").records]


@lru_cache(maxsize=1)
def _first_sounds() -> dict[str, set[str]]:
    """Palavra -> primeiros fonemas das pronúncias dela no CMUdict, lido uma vez do arquivo baixado."""
    sounds: dict[str, set[str]] = {}
    for line in ingest.CMU_PATH.read_text(encoding="utf-8").splitlines():
        word, phoneme, *_ = line.split()
        sounds.setdefault(re.sub(r"\(\d+\)$", "", word), set()).add(phoneme)
    return sounds


def article(text: str) -> list[str]:
    """a ou an antes de uma palavra ou expressão, pelo som e não pela letra (an hour, a university).
    Devolve as duas formas se houver duas pronúncias (herb) e vazio se a palavra não estiver no dicionário."""
    word = text.lower().split()[0] if text.split() else ""
    sounds = _first_sounds()
    found = sounds.get(word) or sounds.get(word.split("-")[0], set())
    # No CMUdict só as vogais trazem o dígito de acento (AW1, EH2).
    return sorted({"an" if s[-1].isdigit() else "a" for s in found})
