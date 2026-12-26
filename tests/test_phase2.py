"""Testes da Fase 2 (specs/DEFINE.md). Os de banco exigem o grafo da Fase 1 ingerido."""
import json

import pytest

from lexicity import generate, ingest, judge, queries, scenes, validate
from lexicity.queries import clean_pt, word_info


def test_r1_clean_pt_lowercases_and_dedupes():
    assert clean_pt(["Nutrientes", "nutrientes", "Casualmente"], proper=False) == ["nutrientes", "casualmente"]
    assert clean_pt(["DNA", "ADN"], proper=False) == ["DNA", "ADN"]  # sigla fica como está
    assert clean_pt(["Terra", "Mundo"], proper=True) == ["Terra", "Mundo"]  # nome próprio também


def test_r1_r2_display_is_clean_but_graph_is_untouched(driver):
    pt = {r["sense_id"]: r["pt"] for r in word_info(driver, "nutrient")}
    assert pt["omw-en-nutrient-00021734-n"] == ["nutrientes", "nutriente"]
    # R2: o lema original continua gravado (busca pelo id, que tem índice).
    raw = driver.execute_query("MATCH (w:Word {id: 'pt|Nutrientes|n'}) RETURN count(w) AS n").records[0]["n"]
    assert raw == 1


FRIDGE, KITCHEN, COLANDER = "omw-en-fridge-03273913-n", "omw-en-kitchen-03619890-n", "omw-en-colander-03066849-n"


def test_r5_scene_item_statuses(driver):
    assert validate.scene_item(driver, "fridge", FRIDGE) == "aprovado"
    assert validate.scene_item(driver, "fridges", FRIDGE) == "aprovado"  # forma flexionada
    assert validate.scene_item(driver, "frigdeboard", FRIDGE) == "fora_do_lexico"
    assert validate.scene_item(driver, "fridge", KITCHEN) == "sentido_invalido"
    assert validate.scene_item(driver, "colander", COLANDER) == "sem_nivel"


def test_r6_lemmas_with_hyphen_or_dot_are_found(driver):
    ids = {w: word_info(driver, w)[0]["sense_id"] for w in ("well-known", "e-mail", "A.M.")}
    assert validate.example(driver, ids["well-known"], "Paris is a well-known city.")["status"] == "aprovado"
    assert validate.example(driver, ids["e-mail"], "I sent two e-mails today.")["status"] == "aprovado"
    assert validate.example(driver, ids["A.M."], "The class starts at 9 A.M.")["status"] == "aprovado"
    assert validate.example(driver, ids["well-known"], "Paris is well known.")["motivo"] == "sem_o_lema"


def test_r6_example_must_use_the_lemma_and_be_short(driver):
    assert validate.example(driver, FRIDGE, "The milk is in the fridges.")["status"] == "aprovado"
    assert validate.example(driver, FRIDGE, "Close the door, please.")["motivo"] == "sem_o_lema"
    long_text = "The fridge " + "is very very " * 7 + "cold."
    assert validate.example(driver, FRIDGE, long_text)["motivo"] == "longa"
    assert validate.example(driver, "omw-en-living_room-03679712-n", "We watch TV in the living rooms.")["status"] == "aprovado"


def test_r7_counts_words_above_the_sense_level(driver):
    assert validate.example(driver, KITCHEN, "The kitchen is small.")["acima_do_nivel"] == 0.0
    assert validate.example(driver, KITCHEN, "The kitchen is meticulous.")["acima_do_nivel"] > 0


def test_r8_pt_divergence_is_only_a_flag(driver):
    assert validate.pt_status(driver, KITCHEN, "Cozinha") == "pt_ok"
    assert validate.pt_status(driver, FRIDGE, "geladeira") == "pt_ok"
    assert validate.pt_status(driver, KITCHEN, "copa") == "pt_divergente"


def test_pt_outside_flags_a_word_translation_the_sentence_does_not_use():
    assert validate.pt_outside("compromisso", "Eles chegaram a um meio-termo que satisfez ambos os lados.")
    assert validate.pt_outside("perseguir", "Ela decidiu seguir uma carreira em direito.")
    assert not validate.pt_outside("lealdade", "A empresa valoriza a lealdade.")
    assert not validate.pt_outside("demitir", "A empresa teve que demiti-lo.")
    assert not validate.pt_outside("precisamente", "Descreva os eventos com precisão.")
    assert not validate.pt_outside("ficar", "Por favor, fique aqui.")


def test_scene_anchors_exist(driver):
    ids = [s["anchor"] for s in scenes.SCENES.values()]
    found = driver.execute_query("MATCH (y:Synset) WHERE y.id IN $ids RETURN count(y) AS n", ids=ids).records[0]["n"]
    assert len(ids) == 21 and found == 21


@pytest.fixture
def loaded(driver, tmp_path):
    """Carrega um item bom, um reprovado e um sem JSON sob um modelo de teste, e apaga os três no fim."""
    items = [
        {"sense_id": FRIDGE, "text": "The milk is in the fridge.", "pt": "O leite está na geladeira.", "word_pt": "geladeira"},
        {"sense_id": KITCHEN, "text": "Close the door, please.", "pt": "Feche a porta, por favor.", "word_pt": "cozinha"},
        {"sense_id": COLANDER, "raw": "{cortado"},
    ]
    path = tmp_path / "modelo-de-teste.jsonl"
    path.write_text("".join(json.dumps(i) + "\n" for i in items), encoding="utf-8")
    yield path, generate.load(driver, path)
    driver.execute_query("MATCH (x:Example {model: 'modelo-de-teste'}) DETACH DELETE x")


Q_TEST_EXAMPLES = "MATCH (x:Example {model: 'modelo-de-teste'})-[:ILLUSTRATES]->() RETURN x ORDER BY x.id"


def test_r10_load_records_provenance_and_is_idempotent(driver, loaded):
    path, written = loaded
    assert written == 3 and generate.load(driver, path) == 3
    nodes = [dict(r["x"]) for r in driver.execute_query(Q_TEST_EXAMPLES).records]
    assert len(nodes) == 3  # recarregar não duplica
    assert all(n["prompt_version"] == generate.prompt_version() and n["run_id"] and n["at"] for n in nodes)
    assert sorted(n.get("motivo") or n["status"] for n in nodes) == ["aprovado", "json_invalido", "sem_o_lema"]


def test_r12_only_approved_examples_are_shown(driver, loaded):
    shown = lambda word: [x["text"] for s in word_info(driver, word) for x in s["examples"]]
    assert "The milk is in the fridge." in shown("fridge")
    assert "Close the door, please." not in shown("kitchen")


def test_r5_r10_r12_scene_items(driver, tmp_path, monkeypatch):
    review = tmp_path / "revisao.tsv"
    review.write_text("scene\tpos\tlemma\tsentido\tmotivo\ncena-de-teste\tnoun\tkitchen\t\tnão pertence\n"
                      f"cena-de-teste\tnoun\tplate\t-\tsentido errado\ncena-de-teste\tnoun\tfridge\t{FRIDGE}\tcorrigido\n"
                      f"cena-de-teste\tnoun\tcolander\t{COLANDER}\tacrescentado\n", encoding="utf-8")
    monkeypatch.setattr(scenes, "REVIEW", review)
    base = {"scene": "cena-de-teste", "pos": "noun"}
    words, senses = tmp_path / "w.jsonl", tmp_path / "s.jsonl"
    words.write_text(json.dumps(base | {"words": ["Fridge", "fridge", "frigdeboard", "sink", "plate", "kitchen", "oven"]}), encoding="utf-8")
    answers = [("fridge", [KITCHEN], 1), ("sink", [KITCHEN], 0), ("plate", [KITCHEN], 1), ("oven", [KITCHEN], 7), ("kitchen", [KITCHEN], 1)]
    senses.write_text("\n".join(json.dumps(base | {"lemma": l, "sense_ids": i, "choice": c}) for l, i, c in answers), encoding="utf-8")
    try:
        for _ in range(2):  # recarregar troca o conteúdo, não duplica
            got = scenes.load(driver, words, senses)
        assert {status for _, _, status in got} == {
            "aprovado", "sem_nivel", "fora_do_lexico", "sem_sentido_na_cena", "sentido_invalido", "fora_da_cena"}
        assert [r["lemma"] for r in queries.scene(driver, "cena-de-teste")] == ["colander", "fridge"]
    finally:
        driver.execute_query("MATCH (c:Scene {id: 'cena-de-teste'}) OPTIONAL MATCH (c)-[:HAS_ITEM]->(i) DETACH DELETE c, i")


def test_scene_candidates_keep_only_the_part_of_speech(driver):
    assert FRIDGE in [c["id"] for c in scenes.candidates(driver, "fridge", "noun")]
    assert scenes.candidates(driver, "fridge", "verb") == []
    assert len(scenes.candidates(driver, "break", "verb")) == scenes.MAX_SENSES


def test_extra_words_enter_scene_and_stay_out_of_the_source_counts(driver, tmp_path, monkeypatch):
    extra, words, senses = (tmp_path / n for n in ("extra.jsonl", "w.jsonl", "s.jsonl"))
    entry = {"scenes": ["cena-de-teste"], "pos": "noun", "lemma": "zzfridge", "definition": "a test fridge",
             "pt": ["zzgeladeira"], "hypernym": driver.execute_query(
                 "MATCH (:Sense {id: $id})-[:IN_SYNSET]->(y) RETURN y.id AS id", id=FRIDGE).records[0]["id"],
             "cefr_est": "A2", "model": "teste"}
    extra.write_text(json.dumps(entry), encoding="utf-8")
    words.write_text(json.dumps({"scene": "cena-de-teste", "pos": "noun", "words": ["zzz"]}), encoding="utf-8")
    senses.write_text("", encoding="utf-8")
    monkeypatch.setattr(scenes, "EXTRA", extra)
    before = ingest.counts(driver)
    try:
        assert [scenes.load_extra(driver) for _ in range(2)] == [1, 1]
        assert ingest.counts(driver) == before
        scenes.load(driver, words, senses)
        (item,) = queries.scene(driver, "cena-de-teste")
        assert (item["lemma"], item["pt"], item["cefr"]) == ("zzfridge", ["zzgeladeira"], None)
        extra.write_text(json.dumps(entry | {"hypernym": "omw-en-inexistente"}), encoding="utf-8")
        with pytest.raises(SystemExit):
            scenes.load_extra(driver)
    finally:
        driver.execute_query("MATCH (c:Scene {id: 'cena-de-teste'}) OPTIONAL MATCH (c)-[:HAS_ITEM]->(i) DETACH DELETE c, i")
        driver.execute_query("MATCH (n) WHERE n.source = 'llm' AND n.id CONTAINS 'zz' DETACH DELETE n")


def test_proposed_uses_the_graph_spelling(driver, tmp_path):
    path = tmp_path / "w.jsonl"
    path.write_text(json.dumps({"scene": "x", "pos": "noun", "words": ["t-shirt", "hairdryer", "Sink", "zzz"]}), encoding="utf-8")
    assert [w for _, _, w in scenes.proposed(driver, path)] == ["T-shirt", "hair dryer", "sink", "zzz"]
    assert validate.scene_item(driver, "T-shirt", scenes.candidates(driver, "T-shirt", "noun")[0]["id"]) == "sem_nivel"


def test_judge_rule_is_stricter_in_the_first_round():
    one_sense, both_sense, other = [{"sense_ok"}, set()], [{"sense_ok"}, {"sense_ok"}], [set(), {"pt_ok"}]
    assert [judge.hide(f, False) for f in (one_sense, both_sense, other, [set(), set()])] == [True, True, True, False]
    assert [judge.hide(f, True) for f in (one_sense, both_sense, other, [set(), set()])] == [False, True, True, False]


def test_suspect_sentence_is_hidden_and_survives_reload(driver, tmp_path, monkeypatch):
    suspects, answers, asked = tmp_path / "suspeitas.jsonl", tmp_path / "juizes", tmp_path / "itens.jsonl"
    monkeypatch.setattr(generate, "SUSPECTS", suspects)
    text = "The zzz milk is in the fridge."
    path = tmp_path / "modelo-de-teste.jsonl"
    path.write_text(json.dumps({"sense_id": FRIDGE, "text": text, "pt": "O leite.", "word_pt": "geladeira"}), encoding="utf-8")
    asked.write_text(json.dumps({"n": 0, "sense_id": FRIDGE, "text": text}), encoding="utf-8")
    answers.mkdir()
    for model in judge.MODELS:
        (answers / f"{model}.jsonl").write_text(json.dumps({"n": 0} | {k: k != "pt_ok" for k in judge.CHECKS}), encoding="utf-8")
    shown = lambda: [x["text"] for s in word_info(driver, "fridge") for x in s["examples"]]
    try:
        generate.load(driver, path)
        assert text in shown()
        assert judge.mark(driver, asked, answers) == 1
        assert text not in shown()
        generate.load(driver, path)
        assert text not in shown()
    finally:
        driver.execute_query("MATCH (x:Example {model: 'modelo-de-teste'}) DETACH DELETE x")
