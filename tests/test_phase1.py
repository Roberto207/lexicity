"""Testes de aceite da Fase 1 contra um Neo4j já ingerido (specs/SHIPPED.md, R1 a R9 e R11).
Travam as contagens das fontes de versão fixa: se uma fonte ou a ingestão mudar, o CI quebra."""
import pytest

from lexicity import cli, ingest, queries

EXPECTED_COUNTS = {  # R1 (medido no wn) e arestas da primeira ingestão de 2026-12-13
    "Synset": 117659, "Word": 156584 + 54932, "Sense": 206978 + 74012,
    "HAS_SENSE": 280990, "IN_SYNSET": 280990, "HYPERNYM": 89089, "ANTONYM": 7979,
}
ROOM = "omw-en-04105893-n"


@pytest.fixture(scope="module")
def driver():
    with cli.driver() as d:
        yield d


def _one(driver, query):
    return driver.execute_query(query).records[0][0]


def test_r1_counts(driver):
    assert ingest.counts(driver) == EXPECTED_COUNTS
    assert _one(driver, "MATCH (s:Sense) WHERE NOT (s)-[:IN_SYNSET]->() RETURN count(s)") == 0


def test_r2_cefr_on_senses(driver):
    # 10.642 chaves; Earth/earth e Sun/sun compartilham chave, por isso 10.644 sentidos.
    assert _one(driver, "MATCH (s:Sense) WHERE s.cefr IS NOT NULL RETURN count(DISTINCT s.sense_key)") == 10642
    assert _one(driver, "MATCH (s:Sense) WHERE s.cefr IS NOT NULL RETURN count(s)") == 10644


def test_r3_r6_ingest_record(driver):
    rec = dict(_one(driver, "MATCH (i:Ingest) RETURN i"))
    assert rec["missing_cefr_keys"] == ["earth%1:17:02::", "sun%1:17:02::"]
    assert rec["sources"] == [ingest.EN, ingest.PT, f"zenodo:17395388 md5={ingest.ZENODO_MD5}"]
    assert rec["run_id"] and rec["at"]


@pytest.mark.slow
def test_r4_ingest_is_idempotent(driver):
    before = ingest.counts(driver)
    assert ingest.ingest(driver) == before


def test_r5_bad_md5_aborts(tmp_path, monkeypatch):
    bad = tmp_path / "cefr.zip"
    bad.write_bytes(b"not the zenodo file")
    monkeypatch.setattr(ingest, "ZIP_PATH", bad)
    with pytest.raises(SystemExit):
        ingest.read_cefr()


def test_r7_word_info(driver):
    hot = next(s for s in queries.word_info(driver, "hot") if s["sense_key"] == "hot%3:00:01::")
    assert hot["cefr"] == ["A1"] and "cold" in hot["antonyms"]
    (kitchen,) = queries.word_info(driver, "kitchen")
    assert kitchen["cefr"] == ["A1"] and kitchen["hypernyms"] == ["room"] and "cozinha" in kitchen["pt"]
    assert "kitchen" not in kitchen["synonyms"]


def test_inflected_forms_find_their_lemmas(driver):
    assert queries.lemmas(driver, "went") == ["go"]        # irregular, via Word.forms
    assert queries.lemmas(driver, "children") == ["child"]
    assert queries.lemmas(driver, "kitchens") == ["kitchen"]  # regular, via regra do Morphy
    assert queries.lemmas(driver, "better")[0] == "better"
    assert {"good", "well"} <= set(queries.lemmas(driver, "better"))
    assert queries.lemmas(driver, "the") == []
    assert {s["lemma"] for s in queries.word_info(driver, "went")} == {"go"}


def test_r8_no_level_is_not_inferred(driver):
    unlabeled = [s for s in queries.word_info(driver, "hot") if s["cefr"] is None]
    assert unlabeled
    assert queries.fmt_levels(unlabeled[0]["cefr"]) == "sem nível"


def test_r9_hyponyms_of_room(driver):
    rows = queries.hyponyms(driver, ROOM, depth=2, max_level="B1")
    assert len(rows) == 13
    assert {"kitchen", "bathroom", "bedroom", "classroom", "restroom", "cabin"} <= {r["lemma"] for r in rows}
    assert all(min(r["cefr"]) <= "B1" for r in rows)
    with pytest.raises(ValueError):
        queries.hyponyms(driver, ROOM, depth=9, max_level="B1")


def test_r11_report(driver, tmp_path):
    s = queries.stats(driver)
    assert (s["com_cefr"], s["com_traducao_pt"], s["com_antonimo"], s["com_hiperonimo"]) == (10644, 8281, 1457, 7365)
    report = tmp_path / "fase1_cobertura.md"
    queries.write_report(s, report)
    assert "| Com nível CEFR | 10644 |" in report.read_text(encoding="utf-8")
