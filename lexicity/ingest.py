"""Baixa as fontes da Fase 1 e carrega o grafo léxico no Neo4j (specs/SHIPPED.md, R1 a R6).
Existe para que o grafo seja reconstruível do zero com dois comandos, a partir de fontes de versão fixa."""
import hashlib
import json
import subprocess
import time
import urllib.request
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import wn

# Versões fixas: trocar qualquer uma muda as contagens esperadas em specs/SHIPPED.md e nos testes.
EN, PT = "omw-en:1.4", "omw-pt:1.4"
ZENODO_URL = "https://zenodo.org/api/records/17395388/files/CEFR-Annotated%20WordNet.zip/content"
ZENODO_MD5 = "e92707225747f54dc15f943e2d9a9685"
ZIP_PATH = Path(__file__).resolve().parent.parent / "data" / "cefr_wordnet.zip"
CMU_URL = "https://raw.githubusercontent.com/cmusphinx/cmudict/0f8072f814306c5ee4fbf992ed853601b12c01f9/cmudict.dict"
CMU_MD5 = "5837aa6e49fd070d482b8ca0525f28ef"
CMU_PATH = ZIP_PATH.with_name("cmudict.dict")  # pronúncia, para escolher entre a e an (Fase 2b)
TSV_MEMBER = "data/wordnet_sensekey_cefr.tsv"
BATCH = 5000

CONSTRAINTS = [
    f"CREATE CONSTRAINT {label.lower()}_id IF NOT EXISTS FOR (n:{label}) REQUIRE n.id IS UNIQUE"
    for label in ("Word", "Sense", "Synset", "Ingest")
]
Q_SYNSETS = """
UNWIND $rows AS r
MERGE (y:Synset {id: r.id})
SET y.ili = r.ili, y.pos = r.pos, y.definition = r.definition
"""
Q_SENSES = """
UNWIND $rows AS r
MERGE (w:Word {id: r.word_id})
SET w.lemma = r.lemma, w.lang = r.lang, w.pos = r.pos,
    w.forms = CASE WHEN size(r.forms) > 0 THEN r.forms END
MERGE (s:Sense {id: r.id})
SET s.lang = r.lang, s.sense_key = r.sense_key, s.cefr = r.cefr
MERGE (w)-[:HAS_SENSE]->(s)
WITH s, r
MATCH (y:Synset {id: r.synset_id})
MERGE (s)-[:IN_SYNSET]->(y)
"""
Q_HYPERNYMS = """
UNWIND $rows AS r
MATCH (a:Synset {id: r.src}), (b:Synset {id: r.dst})
MERGE (a)-[:HYPERNYM]->(b)
"""
Q_ANTONYMS = """
UNWIND $rows AS r
MATCH (a:Sense {id: r.src}), (b:Sense {id: r.dst})
MERGE (a)-[:ANTONYM]->(b)
"""
Q_INGEST = """
MERGE (i:Ingest {id: 'current'})
SET i.run_id = $run_id, i.at = $at, i.git_sha = $git_sha, i.sources = $sources,
    i.counts = $counts, i.missing_cefr_keys = $missing
"""


def _log(msg: str) -> None:
    print(f"[{datetime.now():%H:%M:%S}] {msg}", flush=True)


def check_zip() -> None:
    """Aborta se o zip do Zenodo não for exatamente o publicado (R5): o CEFR só é confiável nessa versão."""
    digest = hashlib.md5(ZIP_PATH.read_bytes()).hexdigest() if ZIP_PATH.exists() else "arquivo ausente"
    if digest != ZENODO_MD5:
        raise SystemExit(f"MD5 de {ZIP_PATH} é {digest}, esperado {ZENODO_MD5}. Nada foi ingerido.")


def download() -> None:
    """Baixa os dois wordnets, o zip do CEFR e o CMUdict, se ainda não estiverem no disco, e confere o MD5."""
    for spec in (EN, PT):
        if not wn.lexicons(lexicon=spec):
            wn.download(spec)
    if not ZIP_PATH.exists():
        ZIP_PATH.parent.mkdir(parents=True, exist_ok=True)
        _log(f"baixando {ZENODO_URL}")
        urllib.request.urlretrieve(ZENODO_URL, ZIP_PATH)
    check_zip()
    if not CMU_PATH.exists():
        _log(f"baixando {CMU_URL}")
        urllib.request.urlretrieve(CMU_URL, CMU_PATH)
    if hashlib.md5(CMU_PATH.read_bytes()).hexdigest() != CMU_MD5:
        raise SystemExit(f"MD5 de {CMU_PATH} diferente do esperado; apague o arquivo e baixe de novo.")
    _log("fontes prontas")


def read_cefr() -> dict[str, list[str]]:
    """Lê o TSV sense_key → nível; uma chave pode ter mais de um nível (3% dos casos)."""
    check_zip()
    levels: dict[str, list[str]] = {}
    with zipfile.ZipFile(ZIP_PATH) as z:
        for line in z.read(TSV_MEMBER).decode("utf-8").splitlines():
            key, level = line.split("\t")
            levels.setdefault(key, []).append(level)
    return levels


def _write(driver, query: str, rows: list[dict], what: str) -> None:
    start = time.monotonic()
    for i in range(0, len(rows), BATCH):
        driver.execute_query(query, rows=rows[i : i + BATCH])
    _log(f"{what}: {len(rows)} linhas em {time.monotonic() - start:.0f}s")


def _sense_row(sense, lang: str, synset_id: str, sense_key=None, cefr=None) -> dict:
    word = sense.word()
    return {
        "id": sense.id, "word_id": f"{lang}|{word.lemma()}|{word.pos}", "lemma": word.lemma(),
        "pos": word.pos, "lang": lang, "synset_id": synset_id, "sense_key": sense_key, "cefr": cefr,
        # Formas irregulares que o WordNet lista para o lema (go → went, gone); só no inglês.
        "forms": word.forms()[1:] if lang == "en" else [],
    }


def counts(driver) -> dict[str, int]:
    """Contagem de nós por rótulo e de arestas por tipo: é o que R1 e R4 comparam."""
    nodes, _, _ = driver.execute_query("MATCH (n) WHERE n.source IS NULL RETURN labels(n)[0] AS k, count(*) AS c")
    rels, _, _ = driver.execute_query(
        "MATCH (a)-[r]->(b) WHERE a.source IS NULL AND b.source IS NULL RETURN type(r) AS k, count(*) AS c")
    # Fora da conta: palavras novas (source = llm), o registro da carga e o conteúdo da Fase 2, que não vem das fontes.
    skip = {"Ingest", "Example", "ILLUSTRATES", "Scene", "SceneItem", "HAS_ITEM", "OF_SENSE",
            "GrammarNote", "FunctionWord", "ABOUT"}
    return {rec["k"]: rec["c"] for rec in [*nodes, *rels] if rec["k"] not in skip}


def _git_sha() -> str | None:
    out = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                         cwd=Path(__file__).parent)
    return out.stdout.strip() or None


def ingest(driver) -> dict[str, int]:
    """Carrega EN, CEFR, PT e as arestas com MERGE (idempotente, R4) e registra a execução (R6)."""
    cefr = read_cefr()
    en, pt = wn.Wordnet(EN), wn.Wordnet(PT)
    for q in CONSTRAINTS:
        driver.execute_query(q)

    synsets = en.synsets()
    _write(driver, Q_SYNSETS, [
        {"id": y.id, "ili": y.ili, "pos": y.pos, "definition": y.definition()} for y in synsets
    ], "synsets EN")

    en_rows, found = [], set()
    for s in en.senses():
        key = (s.metadata() or {}).get("identifier")
        levels = cefr.get(key)
        if levels:
            found.add(key)
        en_rows.append(_sense_row(s, "en", s.synset().id, key, levels))
    _write(driver, Q_SENSES, en_rows, "sentidos EN")
    missing = sorted(set(cefr) - found)
    _log(f"CEFR: {len(found)} chaves gravadas, {len(missing)} sem sentido no {EN}: {missing}")

    # PT entra no synset inglês de mesmo ILI; o synset PT não vira nó (specs/SHIPPED.md).
    en_by_ili = {y.ili: y.id for y in synsets if y.ili}
    pt_rows = [
        _sense_row(s, "pt", en_by_ili[y.ili])
        for y in pt.synsets() if y.ili in en_by_ili
        for s in y.senses()
    ]
    _write(driver, Q_SENSES, pt_rows, "sentidos PT")

    # get_related("hypernym") e não hypernyms(), que também percorre instance_hypernym.
    _write(driver, Q_HYPERNYMS, [
        {"src": y.id, "dst": h.id} for y in synsets for h in y.get_related("hypernym")
    ], "arestas HYPERNYM")
    _write(driver, Q_ANTONYMS, [
        {"src": s.id, "dst": a.id} for s in en.senses() for a in s.get_related("antonym")
    ], "arestas ANTONYM")

    result = counts(driver)
    driver.execute_query(
        Q_INGEST, run_id=str(uuid.uuid4()), at=datetime.now(timezone.utc).isoformat(),
        git_sha=_git_sha(), sources=[EN, PT, f"zenodo:17395388 md5={ZENODO_MD5}"],
        counts=json.dumps(result), missing=missing,
    )
    _log(f"contagens: {result}")
    return result
