"""Benchmark grafo vs busca vetorial em perguntas estruturais do léxico (specs/DEFINE.md Fase 2, R3 e R4).
Existe para medir a hipótese H1 com número: quanto a busca por similaridade perde quando a resposta é uma relação."""
import random
from pathlib import Path

import numpy as np

SEED, PER_TYPE, MODEL = 42, 50, "sentence-transformers/all-MiniLM-L6-v2"

Q_CORPUS = """
MATCH (w:Word {lang: 'en'})-[:HAS_SENSE]->(s:Sense)-[:IN_SYNSET]->(y:Synset) WHERE s.cefr IS NOT NULL
RETURN s.id AS id, w.lemma AS lemma, y.definition AS definition ORDER BY s.id
"""
# Gabarito = a resposta do grafo. Sinônimos excluem a mesma palavra em outra caixa (Earth/earth).
Q_GOLD = {
    "hipônimos": """
        MATCH (s:Sense)-[:IN_SYNSET]->(y) WHERE s.cefr IS NOT NULL
        MATCH (y)<-[:HYPERNYM*1..2]-(:Synset)<-[:IN_SYNSET]-(t:Sense) WHERE t.cefr IS NOT NULL
        WITH s, collect(DISTINCT t.id) AS gold WHERE size(gold) >= 3
        RETURN s.id AS anchor, gold ORDER BY anchor""",
    "sinônimos": """
        MATCH (sw:Word)-[:HAS_SENSE]->(s:Sense)-[:IN_SYNSET]->(y)<-[:IN_SYNSET]-(t:Sense {lang: 'en'})<-[:HAS_SENSE]-(tw:Word)
        WHERE s.cefr IS NOT NULL AND t.cefr IS NOT NULL AND toLower(sw.lemma) <> toLower(tw.lemma)
        RETURN s.id AS anchor, collect(DISTINCT t.id) AS gold ORDER BY anchor""",
    "antônimos": """
        MATCH (s:Sense)-[:ANTONYM]-(t:Sense) WHERE s.cefr IS NOT NULL AND t.cefr IS NOT NULL
        RETURN s.id AS anchor, collect(DISTINCT t.id) AS gold ORDER BY anchor""",
}
TEMPLATE = {
    "hipônimos": "kinds of {lemma}: {definition}",
    "sinônimos": "words that mean the same as {lemma}: {definition}",
    "antônimos": "the opposite of {lemma}: {definition}",
}


def run(driver, report: Path) -> dict:
    """Sorteia âncoras, responde por vetor e mede contra o gabarito do grafo; grava o relatório (R4)."""
    from sentence_transformers import SentenceTransformer  # pesado: só carrega quando o bench roda

    corpus = [r.data() for r in driver.execute_query(Q_CORPUS, routing_="r").records]
    ids = [c["id"] for c in corpus]
    by_id = {c["id"]: c for c in corpus}
    model = SentenceTransformer(MODEL, device="cpu")
    docs = model.encode([f"{c['lemma']}: {c['definition']}" for c in corpus],
                        normalize_embeddings=True, batch_size=256)

    results = {}
    for qtype, query in Q_GOLD.items():
        gold_rows = [r.data() for r in driver.execute_query(query, routing_="r").records]
        anchors = random.Random(SEED).sample(gold_rows, min(PER_TYPE, len(gold_rows)))
        texts = [TEMPLATE[qtype].format(**by_id[a["anchor"]]) for a in anchors]
        q = model.encode(texts, normalize_embeddings=True)
        r_prec, rec20 = [], []
        for row, vec in zip(anchors, q):
            gold = set(row["gold"]) - {row["anchor"]}
            order = [ids[i] for i in np.argsort(-(docs @ vec)) if ids[i] != row["anchor"]]
            r_prec.append(len(gold & set(order[: len(gold)])) / len(gold))
            rec20.append(len(gold & set(order[:20])) / len(gold))
        results[qtype] = {"âncoras": len(anchors), "candidatas": len(gold_rows),
                          "r_precision": float(np.mean(r_prec)), "recall@20": float(np.mean(rec20))}
    _write(results, len(corpus), report)
    return results


def _write(results: dict, corpus_size: int, path: Path) -> None:
    """Grava o relatório em Markdown, com o aviso de que o gabarito vem do próprio WordNet (R4)."""
    lines = [
        "# Fase 2: grafo vs busca vetorial em perguntas estruturais",
        "",
        f"Gerado por `lexicity bench`. Corpus vetorial: {corpus_size} sentidos com CEFR, texto \"lema: definição\", "
        f"embeddings `{MODEL}` (CPU). Âncoras sorteadas com semente {SEED}.",
        "",
        "O gabarito são as arestas do WordNet, então a consulta ao grafo acerta 100% por construção. "
        "O que a tabela mede é quanto a busca vetorial recupera dessas relações sem conhecer as arestas.",
        "",
        "| Pergunta | Âncoras (de candidatas) | Grafo | Vetor: R-precision | Vetor: recall@20 |",
        "|---|---|---|---|---|",
        *[f"| {t} | {r['âncoras']} (de {r['candidatas']}) | 100% | {100 * r['r_precision']:.1f}% "
          f"| {100 * r['recall@20']:.1f}% |" for t, r in results.items()],
        "",
        "R-precision: das k respostas certas, quantas aparecem entre os k primeiros resultados do vetor "
        "(k = tamanho do gabarito daquela âncora).",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
