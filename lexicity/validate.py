"""Validação determinística do conteúdo gerado por LLM contra o grafo (specs/DEFINE.md Fase 2, R5 a R8).
Existe para que nenhum item gerado chegue ao aluno sem passar pelo léxico, e para medir a taxa de erro."""
import re
import unicodedata
from os.path import commonprefix

from lexicity.queries import clean_pt, lemmas

MAX_WORDS = 20
MAX_GAP = 3  # palavras entre o verbo e a partícula: put [his mistake] down to
POSSESSIVES = {"my", "your", "his", "her", "its", "our", "their"}
TOKEN = re.compile(r"[A-Za-z]+(?:'[a-z]+)?")

Q_SENSE = """
MATCH (w:Word)-[:HAS_SENSE]->(s:Sense {id: $sense_id})-[:IN_SYNSET]->(y:Synset)
RETURN w.lemma AS lemma, w.pos AS pos, s.cefr AS cefr,
       EXISTS { MATCH (y)<-[:IN_SYNSET]-(:Sense)<-[:HAS_SENSE]-(e:Word {lang: 'en'}) WHERE e.lemma =~ '[A-Z].*' } AS proper,
       COLLECT { MATCH (y)<-[:IN_SYNSET]-(:Sense)<-[:HAS_SENSE]-(p:Word {lang: 'pt'}) RETURN DISTINCT p.lemma } AS pt
"""
Q_SENSES_OF = """
UNWIND $lemmas AS l
MATCH (w:Word)-[:HAS_SENSE]->(s:Sense) WHERE w.id STARTS WITH 'en|' + l + '|'
RETURN collect(s.id) AS ids
"""
# Nível mais baixo de cada lema; lema sem nenhum sentido com CEFR não entra no cálculo.
Q_MIN_LEVEL = """
UNWIND $lemmas AS l
MATCH (w:Word)-[:HAS_SENSE]->(s:Sense) WHERE w.id STARTS WITH 'en|' + l + '|' AND s.cefr IS NOT NULL
UNWIND s.cefr AS c
RETURN l AS lemma, min(c) AS level
"""


def _sense(driver, sense_id: str) -> dict | None:
    """Lema, níveis e PT de um sentido; None se o ID não existe no grafo."""
    records = driver.execute_query(Q_SENSE, sense_id=sense_id, routing_="r").records
    return records[0].data() if records else None


def scene_item(driver, lemma: str, sense_id: str) -> str:
    """Status de uma palavra proposta para uma cena (R5): o lema existe, o sentido é dele e tem nível CEFR?
    O sentido vem de uma lista fechada tirada do grafo, então um ID fora dela é erro do LLM, não ambiguidade."""
    found = lemmas(driver, lemma.strip().replace("_", " "))
    if not found:
        return "fora_do_lexico"
    ids = driver.execute_query(Q_SENSES_OF, lemmas=found, routing_="r").records[0]["ids"]
    if sense_id not in ids:
        return "sentido_invalido"
    return "aprovado" if _sense(driver, sense_id)["cefr"] else "sem_nivel"


def pt_status(driver, sense_id: str, pt: str) -> str:
    """Confere a tradução PT proposta contra os lemas PT normalizados do synset (R8).
    Só marca: o PT do grafo é incompleto e ruidoso, então divergir não prova alucinação."""
    sense = _sense(driver, sense_id)
    graph_pt = {p.lower() for p in clean_pt(sense["pt"], sense["proper"])}
    if not graph_pt:
        return "pt_ausente_no_grafo"
    return "pt_ok" if pt.strip().lower() in graph_pt else "pt_divergente"


def _pt_words(text: str) -> list[str]:
    """Palavras em minúsculas e sem acento e com qu = c, para comparar formas do português (ficar, fique)."""
    plain = unicodedata.normalize("NFD", text.lower()).encode("ascii", "ignore").decode()
    return re.findall(r"[a-z]+", plain.replace("qu", "c"))


def pt_outside(word_pt: str, pt: str) -> bool:
    """A tradução da palavra está ausente da tradução da frase? Pega incoerência que o grafo não vê
    (compromise: frase com "meio-termo", palavra "compromisso"). Só marca: verbo irregular dá alarme falso."""
    words = [w for w in _pt_words(word_pt) if len(w) > 2] or _pt_words(word_pt)
    # Mesmo radical = começo igual em 60% da palavra, no máximo 5 letras (demitir / demiti-lo).
    return not any(len(commonprefix([w, t])) >= min(5, max(2, -(-len(w) * 6 // 10)))
                   for w in words for t in _pt_words(pt))


def positions(driver, text: str, lemma: str, pos: str = "", lemmas_of=None) -> list[list[int]]:
    """Pares [início, fim] de onde o lema aparece na frase, com uma palavra dele podendo estar flexionada (living rooms).
    Existe para o validador aceitar a frase e o app abrir a lacuna no lugar certo; vazio se não achar."""
    # Lema com hífen, ponto ou número (well-known, A.M., F1 score) não sobrevive à separação em tokens: procura no texto.
    if re.search(r"[-.\d]", lemma):
        found = re.finditer(rf"(?<![A-Za-z]){re.escape(lemma)}(?:e?s)?(?![A-Za-z])", text, re.IGNORECASE)
        return [list(m.span()) for m in found]
    lemmas_of = lemmas_of or (lambda word: lemmas(driver, word))
    parts = lemma.lower().split()
    tokens = list(TOKEN.finditer(text))
    words = [t.group().lower() for t in tokens]
    # Aceita outro possessivo (off the top of my head) e, em verbo, o objeto no meio (put his mistake down to).
    for gap in range(MAX_GAP + 1 if pos == "v" and len(parts) > 1 else 1):
        spans = []
        for i in range(len(words) - len(parts) - gap + 1):
            used = [i, *range(i + 1 + gap, i + gap + len(parts))]
            changed = [(words[j], p) for j, p in zip(used, parts) if words[j] != p and not {words[j], p} <= POSSESSIVES]
            if not changed or (len(changed) == 1 and changed[0][1] in lemmas_of(changed[0][0])):
                # Objeto no meio parte o lema em dois trechos, para a lacuna não esconder o objeto.
                split = [used[:1], used[1:]] if gap else [used]
                spans += [[tokens[g[0]].start(), tokens[g[-1]].end()] for g in split]
        if spans:
            return spans
    return []


def _contains(driver, text: str, lemma: str, pos: str = "") -> bool:
    """A frase usa o lema? Existe para o validador reprovar a frase que não tem a palavra."""
    return bool(positions(driver, text, lemma, pos))


def example(driver, sense_id: str, text: str) -> dict:
    """Status de uma frase de exemplo para um sentido (R6) e a fração de palavras acima do nível dele (R7).
    A fração não reprova: palavra difícil às vezes é inevitável, mas o número mostra se o gerador exagera."""
    sense = _sense(driver, sense_id)
    tokens = TOKEN.findall(text)
    if len(tokens) > MAX_WORDS:
        status, reason = "reprovado", "longa"
    elif not _contains(driver, text, sense["lemma"], sense["pos"]):
        status, reason = "reprovado", "sem_o_lema"
    else:
        status, reason = "aprovado", None
    level = min(sense["cefr"]) if sense["cefr"] else None
    token_lemmas = {t.lower(): (lemmas(driver, t.lower()) or [None])[0] for t in tokens}
    known = [l for l in token_lemmas.values() if l and l != sense["lemma"].lower()]
    levels = {r["lemma"]: r["level"] for r in driver.execute_query(Q_MIN_LEVEL, lemmas=known, routing_="r").records}
    rated = [levels[l] for l in known if l in levels]
    above = sum(1 for lv in rated if level and lv > level) / len(rated) if rated else 0.0
    return {"status": status, "motivo": reason, "acima_do_nivel": round(above, 3)}
