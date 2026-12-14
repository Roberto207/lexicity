"""Testes da Fase 2 (specs/DEFINE.md). Os de banco exigem o grafo da Fase 1 ingerido."""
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
