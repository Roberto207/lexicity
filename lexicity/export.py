"""Exporta o grafo para os JSON que o app web lê (specs/MAPA.md).
Existe porque o app publicado não tem servidor nem Neo4j: o celular só lê arquivos."""
import json
from pathlib import Path

from lexicity import grammar, queries, scenes

WEB = Path(__file__).resolve().parent.parent / "web"
OUT = WEB / "data"  # fora do git (dados de terceiros, ver NOTICE)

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


def check_scenes(places: list[dict], path: Path = WEB / "cenarios.json") -> None:
    """Falha se um cenário citar palavra fora do lugar ou arte que não existe; no app isso seria um objeto quebrado."""
    words = {p["id"]: {lemma for lemma, _ in p["itens"]} for p in places}
    errors = []
    for place, views in json.loads(path.read_text(encoding="utf-8")).items():
        for view in views:
            objects = view["objetos"]
            errors += [f"{place}: palavra {o['palavra']}" for o in objects if o["palavra"] not in words.get(place, ())]
            errors += [f"{place}: arte {a}" for a in [view["fundo"], *(o["arte"] for o in objects)]
                       if not (WEB / "arte" / f"{a}.svg").exists()]
    if errors:
        raise ValueError("cenarios.json inválido: " + "; ".join(errors))


def export(driver, out: Path = OUT) -> dict[str, int]:
    """Grava lugares, dicionário e gramática; rodar de novo é o que leva as frases corrigidas ao app."""
    files = {"lugares": places(driver), "dicionario": dictionary(driver), "gramatica": grammar.read()}
    check_scenes(files["lugares"])
    out.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (out / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return {name: len(data) for name, data in files.items()}
