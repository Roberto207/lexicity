"""Testes do export para o app web (specs/MAPA.md, M1 e M2). Exigem o grafo da Fase 1 ingerido."""
import json

import pytest

from lexicity import export, generate, grammar, queries, scenes

FRIDGE, KITCHEN = "omw-en-fridge-03273913-n", "omw-en-kitchen-03619890-n"
SUSPECT = {"sense_id": "omw-en-room-04105893-n", "text": "The zzz room is empty.", "pt": "O quarto está vazio.", "word_pt": "quarto"}


@pytest.fixture
def exported(driver, tmp_path, monkeypatch):
    """Exporta com uma frase aprovada, uma reprovada e uma suspeita de um modelo de teste, apagadas no fim."""
    items = [{"sense_id": FRIDGE, "text": "The zzz milk is in the fridge.", "pt": "O leite.", "word_pt": "geladeira"},
             {"sense_id": KITCHEN, "text": "Zzz close the door.", "pt": "Feche a porta.", "word_pt": "cozinha"}, SUSPECT]
    monkeypatch.setattr(generate, "SUSPECTS", tmp_path / "suspeitas.jsonl")
    generate.SUSPECTS.write_text(json.dumps(SUSPECT) + "\n", encoding="utf-8")
    # O vocabulário dos lugares é gerado em GPU e não existe no grafo do CI; sem ele, cenarios.json falha com razão.
    if not any(p["itens"] for p in export.places(driver)):
        monkeypatch.setattr(export, "check_scenes", lambda places: None)
    path = tmp_path / "modelo-de-teste.jsonl"
    path.write_text("".join(json.dumps(i) + "\n" for i in items), encoding="utf-8")
    try:
        generate.load(driver, path)
        counts = export.export(driver, tmp_path / "data")
        read = {n: json.loads((tmp_path / "data" / f"{n}.json").read_text(encoding="utf-8")) for n in counts}
        yield read
    finally:
        driver.execute_query("MATCH (x:Example {model: 'modelo-de-teste'}) DETACH DELETE x")


def test_m1_places_dictionary_and_notes(driver, exported):
    assert [p["id"] for p in exported["lugares"]] == list(scenes.SCENES) and len(exported["lugares"]) == 21
    for place in exported["lugares"]:
        assert [i[1] for i in place["itens"]] == [r["sense_id"] for r in queries.scene(driver, place["id"])]
    ids = {e["id"] for e in exported["dicionario"]}
    assert {FRIDGE, KITCHEN} <= ids and {i[1] for p in exported["lugares"] for i in p["itens"]} <= ids
    assert exported["gramatica"] == grammar.read()


def test_m2_only_approved_sentences_leave_the_graph(driver, exported):
    approved = {r["t"] for r in driver.execute_query("MATCH (x:Example {status: 'aprovado'}) RETURN x.text AS t").records}
    texts = {e["ex"]["text"] for e in exported["dicionario"] if e["ex"]}
    assert texts <= approved and "Zzz close the door." not in texts
    assert next(e for e in exported["dicionario"] if e["id"] == KITCHEN) is not None


def test_c4_suspect_sentence_is_hidden_from_cli_and_app(driver, exported):
    (status,) = driver.execute_query("MATCH (x:Example {text: $t}) RETURN x.status AS s", t=SUSPECT["text"]).records
    assert status["s"] == "suspeito"
    assert SUSPECT["text"] not in {x["text"] for s in queries.word_info(driver, "room") for x in s["examples"]}
    assert SUSPECT["text"] not in {e["ex"]["text"] for e in exported["dicionario"] if e["ex"]}


@pytest.mark.parametrize("change", [{"palavra": "zzz"}, {"arte": "zzz"}])
def test_v5_scene_with_unknown_word_or_art_fails(tmp_path, change):
    views = json.loads((export.WEB / "cenarios.json").read_text(encoding="utf-8"))
    places = [{"id": k, "itens": [[o["palavra"], ""] for v in vs for o in v["objetos"]]} for k, vs in views.items()]
    export.check_scenes(places)  # o arquivo real passa
    views["forest"][0]["objetos"][0].update(change)
    path = tmp_path / "cenarios.json"
    path.write_text(json.dumps(views), encoding="utf-8")
    with pytest.raises(ValueError, match="zzz"):
        export.check_scenes(places, path)
