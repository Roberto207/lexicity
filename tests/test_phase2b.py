"""Testes da Fase 2b (specs/FASE_2B.md): notas de gramática, a/an e classes novas."""
import json

import pytest

from lexicity import generate, grammar, scenes, validate


@pytest.mark.parametrize("word, expected", [
    ("hour", ["an"]), ("university", ["a"]), ("apple", ["an"]), ("car", ["a"]), ("MRI", ["an"]),
    ("one-way street", ["a"]), ("herb", ["a", "an"]), ("xqzt", []), ("", [])])
def test_c12_article_follows_the_sound(word, expected):
    assert grammar.article(word) == expected


def test_c10_c11_notes_are_complete_and_linked(driver):
    n = grammar.load(driver)
    assert n == grammar.load(driver) >= 10  # recarregar não duplica
    fields = ("title", "level_est", "rule", "right", "wrong", "why", "sources")
    for word in ("a", "an", "the", "in", "on", "at", "An"):
        found = grammar.notes(driver, word)
        assert found and all(note[f] for note in found for f in fields)
    assert grammar.notes(driver, "kitchen") == []


def test_phrasal_verb_may_inflect_in_any_word(driver):
    contains = lambda text, lemma, pos="v": validate._contains(driver, text, validate.TOKEN.findall(text), lemma, pos)
    assert contains("She puts up with the noise.", "put up with")
    assert contains("We ran out of milk.", "run out of")
    assert not contains("She puts the box up.", "put up with")
    assert contains("I put his mistake down to a lack of experience.", "put down to")
    assert contains("I can't say it off the top of my head.", "off the top of your head", "r")
    assert contains("The F1 score is high.", "F1 score", "n")
    assert not contains("The living and dining rooms are big.", "living room", "n")  # objeto no meio só vale em verbo


def test_c13_extra_accepts_connectives_but_noun_and_verb_need_a_hypernym(driver, tmp_path, monkeypatch):
    row = ('{"scenes": [], "pos": "%s", "lemma": "%s", "definition": "d", "pt": ["teste-pt"], '
           '"hypernym": null, "cefr_est": "B1", "model": "m"}\n')
    monkeypatch.setattr(scenes, "EXTRA", tmp_path / "extra.jsonl")
    try:
        scenes.EXTRA.write_text(row % ("conj", "conector-de-teste"), encoding="utf-8")
        assert scenes.load_extra(driver) == 1
        missing = {t["lemma"]: t["pos"] for t in generate.targets(driver, generate.Q_MISSING)}
        assert missing["conector-de-teste"] == "c"  # recebe frase mesmo sem nível nem cena
        scenes.EXTRA.write_text(row % ("verb", "verbo-de-teste"), encoding="utf-8")
        with pytest.raises(SystemExit):
            scenes.load_extra(driver)
    finally:
        driver.execute_query("MATCH (n {source: 'llm'}) WHERE n.id CONTAINS '-de-teste' OR n.id CONTAINS 'teste-pt' "
                             "DETACH DELETE n")


def test_hand_fixes_survive_a_reload(driver, tmp_path):
    fix = json.loads(generate.FIXES.read_text(encoding="utf-8").splitlines()[0])
    bad = {"sense_id": fix["sense_id"], "text": "Frase errada.", "pt": "x", "word_pt": "x", "model": "teste-fix"}
    (tmp_path / "p.jsonl").write_text(json.dumps(bad), encoding="utf-8")
    try:
        generate.load(driver, tmp_path / "p.jsonl")
        got = driver.execute_query("MATCH (x:Example {model: 'teste-fix'}) RETURN x.text AS t, x.corrigida_por AS c").records[0]
        assert (got["t"], got["c"]) == (fix["text"], "claude")
    finally:
        driver.execute_query("MATCH (x:Example {model: 'teste-fix'}) DETACH DELETE x")
