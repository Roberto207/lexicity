"""Consultas da Fase 1 sobre o grafo léxico (specs/SHIPPED.md, R7 a R9 e R11).
Existe para que o CLI e o Streamlit chamem exatamente a mesma lógica, sem Cypher espalhado nas interfaces."""
from functools import lru_cache
from pathlib import Path

from wn.morphy import Morphy

LEVELS = ("A1", "A2", "B1", "B2", "C1", "C2")
MAX_DEPTH = 5
# Morphy sem wordnet: só as regras regulares (kitchens → kitchen), instantâneo. Os candidatos
# inexistentes (running → runn) somem na consulta ao grafo; os irregulares vêm de Word.forms.
_REGULAR = Morphy()

# O que entra no dicionário do app: todo sentido que já teve frase ou está numa cena.
Q_SHOWN = """
MATCH (w:Word {lang: 'en'})-[:HAS_SENSE]->(s:Sense)-[:IN_SYNSET]->(y:Synset)
WHERE (EXISTS { (s)<-[:ILLUSTRATES]-(:Example) }
   OR EXISTS { (s)<-[:OF_SENSE]-(i:SceneItem) WHERE i.status IN ['aprovado', 'sem_nivel'] })
"""
Q_LEMMAS = """
UNWIND $candidates AS c
MATCH (w:Word) WHERE w.id STARTS WITH 'en|' + c + '|'
RETURN w.lemma AS lemma
"""
Q_FORMS = """
MATCH (w:Word {lang: 'en'}) WHERE w.forms IS NOT NULL
UNWIND w.forms AS form
RETURN form, collect(w.lemma) AS lemmas
"""
# COLLECT { } (subconsulta) evita o produto cartesiano de vários OPTIONAL MATCH.
Q_WORD = """
UNWIND range(0, size($lemmas) - 1) AS i
MATCH (w:Word)-[:HAS_SENSE]->(s:Sense)-[:IN_SYNSET]->(y:Synset)
WHERE w.id STARTS WITH 'en|' + $lemmas[i] + '|'
RETURN i, w.lemma AS lemma, s.id AS sense_id, s.sense_key AS sense_key, y.id AS synset_id,
       y.pos AS pos, y.definition AS definition, s.cefr AS cefr,
       COLLECT { MATCH (y)<-[:IN_SYNSET]-(:Sense)<-[:HAS_SENSE]-(o:Word {lang: 'en'})
                 WHERE toLower(o.lemma) <> toLower(w.lemma) RETURN DISTINCT o.lemma } AS synonyms,
       COLLECT { MATCH (s)-[:ANTONYM]-(:Sense)<-[:HAS_SENSE]-(a:Word) RETURN DISTINCT a.lemma } AS antonyms,
       COLLECT { MATCH (y)-[:HYPERNYM]->(:Synset)<-[:IN_SYNSET]-(:Sense)<-[:HAS_SENSE]-(h:Word {lang: 'en'})
                 RETURN DISTINCT h.lemma } AS hypernyms,
       EXISTS { MATCH (y)<-[:IN_SYNSET]-(:Sense)<-[:HAS_SENSE]-(e:Word {lang: 'en'}) WHERE e.lemma =~ '[A-Z].*' } AS proper,
       COLLECT { MATCH (y)<-[:IN_SYNSET]-(:Sense)<-[:HAS_SENSE]-(p:Word {lang: 'pt'})
                 RETURN DISTINCT p.lemma } AS pt,
       COLLECT { MATCH (s)<-[:ILLUSTRATES]-(x:Example {status: 'aprovado'}) RETURN x {.text, .pt} ORDER BY x.at DESC } AS examples
ORDER BY i, s.id
"""
# A profundidade entra no texto (validada): Cypher não aceita parâmetro no limite de caminho variável.
Q_HYPONYMS = """
MATCH p = (:Synset {{id: $root}})<-[:HYPERNYM*1..{depth}]-(y:Synset)
WITH y, min(length(p)) AS depth
MATCH (y)<-[:IN_SYNSET]-(s:Sense {{lang: 'en'}})<-[:HAS_SENSE]-(w:Word)
WHERE any(l IN s.cefr WHERE l <= $max_level)
RETURN w.lemma AS lemma, s.id AS sense_id, s.cefr AS cefr, depth,
       EXISTS {{ MATCH (y)<-[:IN_SYNSET]-(:Sense)<-[:HAS_SENSE]-(e:Word {{lang: 'en'}}) WHERE e.lemma =~ '[A-Z].*' }} AS proper,
       COLLECT {{ MATCH (y)<-[:IN_SYNSET]-(:Sense)<-[:HAS_SENSE]-(p:Word {{lang: 'pt'}})
                 RETURN DISTINCT p.lemma }} AS pt
ORDER BY depth, lemma, sense_id
"""
Q_COVERAGE = """
MATCH (s:Sense {lang: 'en'})-[:IN_SYNSET]->(y) WHERE s.cefr IS NOT NULL
RETURN count(s) AS com_cefr,
       count(CASE WHEN EXISTS { (y)<-[:IN_SYNSET]-(:Sense {lang: 'pt'}) } THEN 1 END) AS com_traducao_pt,
       count(CASE WHEN EXISTS { (s)-[:ANTONYM]-() } THEN 1 END) AS com_antonimo,
       count(CASE WHEN EXISTS { (y)-[:HYPERNYM]->() } THEN 1 END) AS com_hiperonimo
"""
Q_BY_LEVEL = """
MATCH (s:Sense {lang: 'en'}) WHERE s.cefr IS NOT NULL
UNWIND s.cefr AS nivel
RETURN nivel, count(*) AS sentidos ORDER BY nivel
"""


Q_SCENE = """
MATCH (:Scene {id: $scene})-[:HAS_ITEM]->(i:SceneItem)-[:OF_SENSE]->(s:Sense)-[:IN_SYNSET]->(y:Synset)
WHERE i.status IN ['aprovado', 'sem_nivel'] AND (s.cefr IS NULL OR any(l IN s.cefr WHERE l <= $max_level))
RETURN i.lemma AS lemma, i.pos AS pos, s.id AS sense_id, s.cefr AS cefr, y.definition AS definition,
       EXISTS { MATCH (y)<-[:IN_SYNSET]-(:Sense)<-[:HAS_SENSE]-(e:Word {lang: 'en'}) WHERE e.lemma =~ '[A-Z].*' } AS proper,
       COLLECT { MATCH (y)<-[:IN_SYNSET]-(:Sense)<-[:HAS_SENSE]-(p:Word {lang: 'pt'}) RETURN DISTINCT p.lemma } AS pt,
       COLLECT { MATCH (s)<-[:ILLUSTRATES]-(x:Example {status: 'aprovado'})
                 RETURN x {.text, .pt, .word_pt} ORDER BY x.at DESC LIMIT 1 } AS examples
ORDER BY pos, lemma
"""


def clean_pt(lemmas: list[str], proper: bool) -> list[str]:
    """Lemas PT para exibição: sem duplicata de caixa e sem maiúscula indevida (Fase 2, R1).
    Existe porque 13% dos lemas do OpenWN-PT vêm capitalizados; o grafo mantém o original (R2)."""
    out, seen = [], set()
    for lemma in lemmas:
        # Só baixa a inicial de palavra capitalizada ("Nutrientes"), nunca de sigla ("DNA").
        if not proper and len(lemma) > 1 and lemma[0].isupper() and lemma[1].islower():
            lemma = lemma[0].lower() + lemma[1:]
        if lemma.lower() not in seen:
            seen.add(lemma.lower())
            out.append(lemma)
    return out


def _with_clean_pt(record) -> dict:
    """Linha de resultado pronta para exibir: sem colunas auxiliares e com o PT normalizado (R1)."""
    row ={k: v for k, v in record.data().items() if k not in ("i", "proper")}
    row["pt"] = clean_pt(row["pt"], record["proper"])
    return row


def fmt_levels(cefr: list[str] | None) -> str:
    """Texto do nível para exibição; sentido sem rótulo no TSV aparece como 'sem nível' (R8), nunca inferido."""
    return ", ".join(cefr) if cefr else "sem nível"


def word_info(driver, word: str) -> list[dict]:
    """Tudo o que o grafo sabe de uma palavra inglesa, um dicionário por sentido (R7).
    Aceita forma flexionada (went): busca todos os lemas que lemmas() encontrar."""
    found = lemmas(driver, word)
    if not found:
        return []
    records, _, _ = driver.execute_query(Q_WORD, lemmas=found, routing_="r")
    return [_with_clean_pt(r) for r in records]


@lru_cache(maxsize=None)
def _irregular(driver) -> dict[str, list[str]]:
    """Forma irregular -> lemas, lida uma vez por conexão: procurar em Word.forms a cada palavra varre
    o grafo inteiro, o que dominava o tempo da carga das frases."""
    return {r["form"]: r["lemmas"] for r in driver.execute_query(Q_FORMS, routing_="r").records}


def lemmas(driver, form: str) -> list[str]:
    """Lemas do grafo para uma palavra possivelmente flexionada (went → go; better → better, good, well).
    Existe porque o WordNet guarda só a forma de dicionário; a própria forma vem primeiro se for lema."""
    candidates = sorted({c for group in _REGULAR(form).values() for c in group})
    records, _, _ = driver.execute_query(Q_LEMMAS, candidates=candidates, routing_="r")
    found = {r["lemma"] for r in records} | set(_irregular(driver).get(form, ()))
    return [form] * (form in found) + sorted(found - {form})


def hyponyms(driver, synset_id: str, depth: int, max_level: str) -> list[dict]:
    """Sentidos abaixo de um synset até `depth` níveis, com algum nível CEFR <= max_level (R9)."""
    if not 1 <= depth <= MAX_DEPTH:
        raise ValueError(f"depth deve estar entre 1 e {MAX_DEPTH}")
    if max_level not in LEVELS:
        raise ValueError(f"max_level deve ser um de {LEVELS}")
    # Os rótulos A1 < A2 < B1 < ... < C2 já ficam em ordem na comparação de strings.
    records, _, _ = driver.execute_query(
        Q_HYPONYMS.format(depth=depth), root=synset_id, max_level=max_level, routing_="r"
    )
    return [_with_clean_pt(r) for r in records]


def scene(driver, scene_id: str, max_level: str = "C2") -> list[dict]:
    """Vocabulário de uma cena para exibir: só itens válidos (R12), com PT e uma frase quando houver.
    Palavra sem nível CEFR aparece sempre, porque o arquivo de CEFR omite palavras básicas como computer."""
    records, _, _ = driver.execute_query(Q_SCENE, scene=scene_id, max_level=max_level, routing_="r")
    return [_with_clean_pt(r) for r in records]


def stats(driver) -> dict:
    """Cobertura dos sentidos com CEFR: tradução PT, antônimo, hiperônimo e contagem por nível (R11)."""
    coverage = driver.execute_query(Q_COVERAGE, routing_="r").records[0].data()
    by_level = {r["nivel"]: r["sentidos"] for r in driver.execute_query(Q_BY_LEVEL, routing_="r").records}
    return {**coverage, "por_nivel": by_level}


def write_report(s: dict, path: Path) -> None:
    """Grava eval/fase1_cobertura.md: o resultado medido que a Fase 1 publica."""
    total = s["com_cefr"]
    pct = lambda n: f"{n} ({100 * n / total:.1f}%)"
    lines = [
        "# Fase 1: cobertura do grafo léxico",
        "",
        "Gerado por `lexicity stats`. Base: sentidos ingleses com nível CEFR (Zenodo 17395388).",
        "",
        "| Medida | Sentidos |",
        "|---|---|",
        f"| Com nível CEFR | {total} |",
        f"| Com tradução PT (omw-pt:1.4) | {pct(s['com_traducao_pt'])} |",
        f"| Com antônimo | {pct(s['com_antonimo'])} |",
        f"| Com hiperônimo | {pct(s['com_hiperonimo'])} |",
        "",
        "Por nível (um sentido com dois rótulos conta nos dois):",
        "",
        "| Nível | Sentidos |",
        "|---|---|",
        *[f"| {lvl} | {n} |" for lvl, n in s["por_nivel"].items()],
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
