"""Testes da Fase 2 (specs/DEFINE.md). Os de banco exigem o grafo da Fase 1 ingerido."""
import tomllib
from pathlib import Path

from lexicity import validate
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


def test_scene_anchors_exist(driver):
    scenes = tomllib.loads((Path(__file__).parents[1] / "scenes.toml").read_text())
    ids = [s["anchor"] for s in scenes.values()]
    found = driver.execute_query("MATCH (y:Synset) WHERE y.id IN $ids RETURN count(y) AS n", ids=ids).records[0]["n"]
    assert len(scenes) == 10 and found == 10
