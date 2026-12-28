"""Testes da lacuna, das definições em português e dos reportes. Não precisam do Neo4j."""
import json
from types import SimpleNamespace

from lexicity import generate, reports, validate


class FakeDriver:
    """Grafo de mentira: devolve registros prontos por consulta e guarda os parâmetros recebidos."""

    def __init__(self, records):
        self.records, self.calls = records, {}

    def execute_query(self, query, **params):
        self.calls[query] = params
        return SimpleNamespace(records=self.records(query, params))


def test_gap_positions_of_inflected_and_separated_forms(monkeypatch):
    forms = {"rooms": ["room"], "puts": ["put"]}
    monkeypatch.setattr(validate, "lemmas", lambda driver, form: forms.get(form, []))
    cut = lambda text, lemma, pos="": [text[a:b] for a, b in validate.positions(None, text, lemma, pos)]
    assert cut("We watch TV in the living rooms.", "living room", "n") == ["living rooms"]
    assert cut("She puts his mistake down to stress.", "put down to", "v") == ["puts", "down to"]
    assert cut("Paris is a well-known city.", "well-known") == ["well-known"]
    assert cut("Close the door.", "fridge") == []


def test_definition_load_rejects_empty_english_and_huge(tmp_path):
    answers = {"a": " uma sala. ", "b": "", "c": "A room.", "d": "x" * 500, "e": None}
    path = tmp_path / "defs.jsonl"
    path.write_text("".join(json.dumps({"synset_id": k, "d_pt": v}) + "\n" for k, v in answers.items()), encoding="utf-8")
    driver = FakeDriver(lambda q, p: [{"id": k, "definition": "a room"} for k in p["ids"]] if q == generate.Q_ENGLISH
                        else [{"n": len(p["rows"])}])
    assert generate.load_definitions(driver, [path]) == 1
    assert driver.calls[generate.Q_SAVE_DEFINITIONS]["rows"] == [{"synset_id": "a", "d_pt": "uma sala."}]


def test_report_mark_keeps_only_valid_lines_still_in_the_graph(tmp_path, monkeypatch):
    monkeypatch.setattr(generate, "SUSPECTS", tmp_path / "suspeitas.jsonl")
    path = tmp_path / "reportes.jsonl"
    good, gone = {"sense_id": "s1", "text": "Zzz."}, {"sense_id": "s2", "text": "Old."}
    path.write_text("\n".join([json.dumps(good), json.dumps(good), "lixo", "[1]", json.dumps({"sense_id": 1, "text": "x"}),
                               json.dumps(gone)]), encoding="utf-8")
    driver = FakeDriver(lambda q, p: [r for r in p["rows"] if r["sense_id"] == "s1"])
    assert reports.mark(driver, path) == 1
    (call,) = driver.calls.values()
    assert [r["sense_id"] for r in call["rows"]] == ["s1", "s2"] and call["motivo"] == "reporte"
    assert generate.read_jsonl(generate.SUSPECTS) == [good | {"rodada": 0, "avisos": ["reporte"]}]


def test_baixar_reportes_acrescenta_e_tira_so_o_baixado(tmp_path, monkeypatch):
    calls = []
    item = '{"sense_id": "s", "text": "t"}'
    monkeypatch.setattr(reports, "_upstash", lambda c: calls.append(c) or ([item, "lixo"] if c.startswith("lrange") else "OK"))
    path = tmp_path / "reportes.jsonl"
    reports.fetch(path), reports.fetch(path)
    assert len(path.read_text(encoding="utf-8").splitlines()) == 2
    assert calls[1] == f"ltrim/{reports.KEY}/0/-3"
