"""Exporta o grafo para os JSON que o app web lê (specs/MAPA.md).
Existe porque o app publicado não tem servidor nem Neo4j: o celular só lê arquivos."""
import json
import tomllib
from pathlib import Path

from lexicity import grammar, queries, scenes

OUT = Path(__file__).resolve().parent.parent / "web" / "data"  # fora do git (dados de terceiros, ver NOTICE)

# Todo sentido que já teve frase ou está numa cena; só a frase aprovada mais recente sai junto.
Q_DICTIONARY = """
MATCH (w:Word {lang: 'en'})-[:HAS_SENSE]->(s:Sense)-[:IN_SYNSET]->(y:Synset)
WHERE EXISTS { (s)<-[:ILLUSTRATES]-(:Example) }
   OR EXISTS { (s)<-[:OF_SENSE]-(i:SceneItem) WHERE i.status IN ['aprovado', 'sem_nivel'] }
RETURN s.id AS id, w.lemma AS w, y.pos AS p, y.definition AS d, s.cefr AS c,
       EXISTS { MATCH (y)<-[:IN_SYNSET]-(:Sense)<-[:HAS_SENSE]-(e:Word {lang: 'en'}) WHERE e.lemma =~ '[A-Z].*' } AS proper,
       COLLECT { MATCH (y)<-[:IN_SYNSET]-(:Sense)<-[:HAS_SENSE]-(x:Word {lang: 'pt'}) RETURN DISTINCT x.lemma } AS pt,
       head(COLLECT { MATCH (s)<-[:ILLUSTRATES]-(x:Example {status: 'aprovado'})
                      RETURN x {.text, .pt, .word_pt} ORDER BY x.at DESC }) AS ex
ORDER BY toLower(w), id
"""


def dictionary(driver) -> list[dict]:
    """Um verbete por sentido, com o PT normalizado; é o que a busca, os lugares e a revisão mostram."""
    out = []
    for record in driver.execute_query(Q_DICTIONARY, routing_="r").records:
        row = record.data()
        row["pt"] = queries.clean_pt(row["pt"], row.pop("proper"))
        out.append(row)
    return out


def places(driver) -> list[dict]:
    """Os lugares do mapa com os mesmos itens de queries.scene, só por referência ao dicionário."""
    return [{"id": key, "nome": s["name_pt"], "name": s["name"],
             "itens": [[r["lemma"], r["sense_id"]] for r in queries.scene(driver, key)]}
            for key, s in scenes.SCENES.items()]


def export(driver, out: Path = OUT) -> dict[str, int]:
    """Grava lugares, dicionário e gramática; rodar de novo é o que leva as frases corrigidas ao app."""
    with grammar.NOTES.open("rb") as f:
        notes = tomllib.load(f)["note"]
    files = {"lugares": places(driver), "dicionario": dictionary(driver), "gramatica": notes}
    out.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (out / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return {name: len(data) for name, data in files.items()}
