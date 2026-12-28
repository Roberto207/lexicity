"""Geração das frases de exemplo da Fase 2 (specs/DEFINE.md, R9, R10 e R12).
O LLM roda no Kaggle e o Neo4j é local, então há duas etapas: exportar o arquivo de GPU e carregar o resultado."""
import base64
import hashlib
import json
import lzma
import random
import uuid
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import NamedTuple

from lexicity import queries, validate

PILOT = Path(__file__).resolve().parent.parent / "pilot"
BUILD = PILOT.parent / "data" / "kaggle_generate.py"
REPORT = PILOT.parent / "eval" / "fase2_validacao.md"
FIXES = PILOT.parent / "correcoes_frases.jsonl"  # frases reescritas depois da leitura: sense_id, text, pt, word_pt
SUSPECTS = PILOT.parent / "suspeitas.jsonl"  # frases que os juízes reprovaram: sense_id, text, rodada, avisos
AUDIT = REPORT.with_name("fase2_auditoria.md")
AUDIT_RESULT = REPORT.with_name("fase2_auditoria_resultado.md")  # escrito à mão, entra no relatório
READING = REPORT.with_name("fase2_leitura_b2c2.md")  # idem, leitura de 100 frases de B2 a C2
FINAL_READING = REPORT.with_name("fase2_leitura_final.md")  # idem, 100 frases aprovadas depois da correção
MAX_INLINE = 900_000  # caracteres de itens que ainda vão legíveis no notebook
CHUNK = 200  # itens por gravação: uma carga interrompida mantém o que já validou
# Nome -> (repositório, arquivo, commit no Hugging Face). O commit fixo mantém os pesos reproduzíveis.
GEMMA = {"gemma-4-12b-q8": ("unsloth/gemma-4-12b-it-GGUF", "gemma-4-12b-it-Q8_0.gguf",
                            "fc034cfff751157913579611efad8462ac1be606")}


class Task(NamedTuple):
    """O que muda de uma tarefa de LLM para outra; existe para o prompt, a temperatura e o formato
    ficarem num lugar só, fora do código que chama o modelo."""
    prompt: str  # arquivo em pilot/
    temperature: float
    max_tokens: int
    schema: dict | None  # None quando cada item traz o seu


EXAMPLE = Task("prompt.txt", 0.7, 300, {
    "type": "object", "additionalProperties": False, "required": ["text", "pt", "word_pt"],
    "properties": {k: {"type": "string"} for k in ("text", "pt", "word_pt")}})
# Prompt próprio dá outra prompt_version, então a frase nova vira outro nó e a suspeita não é apagada.
REGEN = EXAMPLE._replace(prompt="prompt_regen.txt")

# Temperatura baixa: tradução de definição não pede variedade.
DEFINITION = Task("prompt_def.txt", 0.2, 300, {
    "type": "object", "additionalProperties": False, "required": ["d_pt"], "properties": {"d_pt": {"type": "string"}}})
# Um pedido por synset ainda sem português; o lema e a classe desambiguam a definição.
Q_DEFINITIONS = queries.Q_SHOWN + """AND y.definition_pt IS NULL
RETURN y.id AS synset_id, min(w.lemma) AS lemma, y.pos AS pos, y.definition AS definition ORDER BY synset_id
"""
Q_ENGLISH = "MATCH (y:Synset) WHERE y.id IN $ids RETURN y.id AS id, y.definition AS definition"
Q_SAVE_DEFINITIONS = """
UNWIND $rows AS r
MATCH (y:Synset {id: r.synset_id})
SET y.definition_pt = r.d_pt
RETURN count(y) AS n
"""

Q_TARGETS = """
MATCH (w:Word {lang: 'en'})-[:HAS_SENSE]->(s:Sense)-[:IN_SYNSET]->(y:Synset)
WHERE any(l IN s.cefr WHERE l <= 'B1')
RETURN s.id AS sense_id, w.lemma AS lemma, y.pos AS pos, y.definition AS definition, s.cefr AS cefr
ORDER BY s.id
"""
# Sentidos com nível (na prática, B2 a C2), usados numa cena ou escritos por LLM que ainda não têm frase.
Q_MISSING = """
MATCH (w:Word {lang: 'en'})-[:HAS_SENSE]->(s:Sense)-[:IN_SYNSET]->(y:Synset)
WHERE (size(s.cefr) > 0 OR s.source = 'llm' OR EXISTS { (s)<-[:OF_SENSE]-(i:SceneItem) WHERE i.status IN ['aprovado', 'sem_nivel'] })
  AND NOT EXISTS { (s)<-[:ILLUSTRATES]-(:Example) }
RETURN s.id AS sense_id, w.lemma AS lemma, y.pos AS pos, y.definition AS definition, s.cefr AS cefr
ORDER BY sense_id
"""
Q_CONSTRAINT = "CREATE CONSTRAINT example_id IF NOT EXISTS FOR (n:Example) REQUIRE n.id IS UNIQUE"
Q_EXAMPLES = """
UNWIND $rows AS r
MATCH (s:Sense {id: r.sense_id})
MERGE (x:Example {id: r.id})
SET x += r.props
MERGE (x)-[:ILLUSTRATES]->(s)
RETURN count(x) AS n
"""


Q_ALL = """
MATCH (w:Word)-[:HAS_SENSE]->(s:Sense)<-[:ILLUSTRATES]-(x:Example) WHERE x.prompt_version IN $versions
MATCH (s)-[:IN_SYNSET]->(y:Synset)
RETURN x {.*} AS x, w.lemma AS lemma, y.definition AS definition, s.cefr AS cefr ORDER BY x.id
"""


def prompt_version(task: Task = EXAMPLE) -> str:
    """Identifica o texto do prompt que gerou um item (R10), para saber o que refazer se ele mudar."""
    return hashlib.sha256((PILOT / task.prompt).read_text(encoding="utf-8").encode()).hexdigest()[:12]


def targets(driver, query: str = Q_TARGETS) -> list[dict]:
    """Sentidos que recebem frase (R9): A1 a B1, ou os que faltam (Q_MISSING); o nível mandado ao LLM é o mais baixo.
    Sentido sem nível pede vocabulário de A2, sem gravar isso como nível dele."""
    rows = [r.data() for r in driver.execute_query(query, routing_="r").records]
    for r in rows:
        r["cefr"] = min(r["cefr"]) if r["cefr"] else "unrated, write for A2"
    return rows


def example_items(senses: list[dict]) -> list[dict]:
    """Um pedido de frase por sentido, no formato que o código do Kaggle espera."""
    return [{"key": {"sense_id": s["sense_id"]}, "user": f"lemma: {s['lemma']}\npart of speech: {s['pos']}\n"
             f"definition: {s['definition']}\nCEFR level: {s['cefr']}"} for s in senses]


def definition_items(driver) -> list[dict]:
    """Um pedido de tradução por synset do dicionário que ainda não tem definição em português."""
    rows = driver.execute_query(Q_DEFINITIONS, routing_="r").records
    return [{"key": {"synset_id": r["synset_id"]},
             "user": f"lemma: {r['lemma']}\npart of speech: {r['pos']}\ndefinition: {r['definition']}"} for r in rows]


def load_definitions(driver, paths: list[Path]) -> int:
    """Grava Synset.definition_pt a partir dos .jsonl do Kaggle, para o app mostrar o português.
    Rejeita vazio, cópia do inglês e texto absurdamente longo; o rejeitado volta no próximo export."""
    items = [i for p in paths for i in read_jsonl(p)]
    found = driver.execute_query(Q_ENGLISH, ids=[i["synset_id"] for i in items], routing_="r").records
    english = {r["id"]: r["definition"] for r in found}
    rows = []
    for i in items:
        text, source = i.get("d_pt"), english.get(i["synset_id"])
        text = text.strip() if isinstance(text, str) else ""
        if source and text and text.rstrip(".").casefold() != source.rstrip(".").casefold() and len(text) <= 3 * len(source) + 60:
            rows.append({"synset_id": i["synset_id"], "d_pt": text})
    written = driver.execute_query(Q_SAVE_DEFINITIONS, rows=rows).records[0]["n"]
    print(f"{written} definições gravadas, {len(items) - len(rows)} rejeitadas")
    return written


def build_script(items: list[dict], models: dict, path: Path, task: Task = EXAMPLE) -> None:
    """Monta o arquivo único que sobe para o Kaggle: prompt, itens e modelos à frente do código de GPU.
    Lote grande vai comprimido, porque o Kaggle recusa notebook com mais de 1 MB."""
    listed = repr(items)
    if len(listed) > MAX_INLINE:
        packed = base64.b85encode(lzma.compress(json.dumps(items, ensure_ascii=False).encode())).decode()
        listed = f"__import__('json').loads(__import__('lzma').decompress(__import__('base64').b85decode({packed!r})))"
    header = (f"PROMPT = {(PILOT / task.prompt).read_text(encoding='utf-8')!r}\n"
              f"PROMPT_VERSION = {prompt_version(task)!r}\nTEMPERATURE = {task.temperature}\nMAX_TOKENS = {task.max_tokens}\n"
              f"SCHEMA = {task.schema!r}\nMODELS = {models!r}\nITEMS = {listed}\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(header + (PILOT / "kaggle_body.py").read_text(encoding="utf-8"), encoding="utf-8")


def read_jsonl(path: Path) -> list[dict]:
    """Lê um .jsonl inteiro; existe porque carga, juiz e regeneração leem o mesmo formato."""
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def _row(driver, item: dict, defaults: dict, suspects: dict) -> dict:
    """Valida um item gerado e o transforma no nó Example; reprovado também é gravado, com o motivo."""
    props = {k: item.get(k, v) for k, v in defaults.items()} | {"corrigida_por": item.get("corrigida_por")}
    if all(isinstance(item.get(k), str) for k in ("text", "pt", "word_pt")):
        props |= {k: item[k] for k in ("text", "pt", "word_pt")}
        props |= validate.example(driver, item["sense_id"], item["text"])
        props["pt_status"] = validate.pt_status(driver, item["sense_id"], item["word_pt"])
        props["pt_fora_da_frase"] = validate.pt_outside(item["word_pt"], item["pt"])
        if props["status"] == "aprovado" and (item["sense_id"], item["text"]) in suspects:
            props |= {"status": "suspeito", "motivo": suspects[item["sense_id"], item["text"]]}
    else:
        props |= {"status": "reprovado", "motivo": "json_invalido", "raw": str(item.get("raw", ""))}
    key = f"{item['sense_id']}|{props['model']}|{props['prompt_version']}"
    return {"sense_id": item["sense_id"], "id": key, "props": props}


def load(driver, path: Path) -> int:
    """Valida e grava um .jsonl gerado (R10); MERGE pelo sentido, modelo e prompt permite recarregar.
    Os campos de proveniência vêm de cada item; o nome do arquivo e a hora atual são só o reserva.
    As correções de FIXES e as marcas de SUSPECTS são reaplicadas, para sobreviverem a uma recarga."""
    defaults = {"model": path.stem, "model_revision": None, "prompt_version": prompt_version(),
                "run_id": str(uuid.uuid4()), "at": datetime.now(timezone.utc).isoformat()}
    fixes = {f["sense_id"]: f | {"corrigida_por": "claude"} for f in read_jsonl(FIXES)}
    items = [i | fixes.get(i["sense_id"], {}) for i in read_jsonl(path)]
    suspects = {(s["sense_id"], s["text"]): "reporte" if "reporte" in s.get("avisos", []) else "juiz"
                for s in read_jsonl(SUSPECTS)} if SUSPECTS.exists() else {}
    driver.execute_query(Q_CONSTRAINT)
    written = 0
    for i in range(0, len(items), CHUNK):
        rows = [_row(driver, item, defaults, suspects) for item in items[i : i + CHUNK]]
        written += driver.execute_query(Q_EXAMPLES, rows=rows).records[0]["n"]
        print(f"[{datetime.now():%H:%M:%S}] {written}/{len(items)} itens gravados", flush=True)
    return written


def report(driver) -> None:
    """Grava as taxas de cada status (R11), por faixa de nível, e sorteia os itens da auditoria manual.
    A auditoria não é sobrescrita se já existir, porque recebe anotações à mão."""
    rows = [r.data() for r in driver.execute_query(Q_ALL, versions=[prompt_version(), prompt_version(REGEN)], routing_="r").records]
    bands = {"A1 a B1": [r for r in rows if r["cefr"] and min(r["cefr"]) <= "B1"],
             "B2 a C2": [r for r in rows if r["cefr"] and min(r["cefr"]) > "B1"],
             "sem nível (cenas e palavras novas)": [r for r in rows if not r["cefr"]]}

    def band(title, rows):
        def table(head, key):
            counts = Counter(str(r["x"][key]) for r in rows if r["x"].get(key) is not None)
            return [f"| {head} | Itens | % |", "|---|---|---|",
                    *[f"| `{k}` | {n} | {100 * n / len(rows):.1f}% |" for k, n in counts.most_common()], ""]
        above = [r["x"]["acima_do_nivel"] for r in rows if "acima_do_nivel" in r["x"]]
        return [f"## Frases {title}: {len(rows)}", "", *table("Frase", "status"), *table("Motivo da reprovação", "motivo"),
                *table("Tradução da palavra no grafo", "pt_status"), *table("Tradução da palavra fora da frase", "pt_fora_da_frase"),
                *([f"Fração média de palavras acima do nível: {100 * sum(above) / len(above):.1f}%.", ""] if rows[0]["cefr"] else [])]

    first = rows[0]["x"]
    texts = Counter(r["x"]["text"] for r in rows if "text" in r["x"])
    shared = [n for n in texts.values() if n > 1]
    items = driver.execute_query("MATCH (i:SceneItem) RETURN i.status AS s, count(*) AS n ORDER BY n DESC").records
    count = lambda q: driver.execute_query(q).records[0][0]
    n_scenes = count("MATCH (c:Scene) RETURN count(c)")
    n_new = count("MATCH (s:Sense {lang: 'en', source: 'llm'}) RETURN count(s)")
    n_created = count("MATCH (w:Word {lang: 'en', source: 'llm'}) RETURN count(w)")
    n_senses = count("MATCH (:Example)-[:ILLUSTRATES]->(s) RETURN count(DISTINCT s)")
    n_shown = count("MATCH (:Example {status: 'aprovado'})-[:ILLUSTRATES]->(s) RETURN count(DISTINCT s)")
    REPORT.write_text("\n".join([
        "# Fase 2: validação do conteúdo gerado", "",
        f"Gerado por `lexicity generate report`. {len(rows)} frases (as reescritas contam junto com as originais), modelo `{first['model']}`, "
        f"revisão `{first['model_revision']}`, prompt `{first['prompt_version']}`.", "",
        f"**No app:** {n_shown} de {n_senses} sentidos com frase têm uma aprovada, contando as escritas à mão.", "",
        "**Quem revisou:** as cenas, as palavras novas e uma amostra de 100 frases de B2 a C2 foram revisadas pelo Claude, "
        "não por uma pessoa. A leitura humana (Roberto) foi a do piloto e a conferência de 100 itens de A1 a B1.", "",
        *[line for title, group in bands.items() if group for line in band(title, group)],
        "## Como ler", "",
        "- `pt_divergente` não é erro comprovado: o português do grafo é incompleto.",
        "- `pt_fora_da_frase` verdadeiro quase sempre é sinônimo; serve para achar incoerências, não para reprovar.",
        "- A fração acima do nível superestima: o nível de cada palavra é o menor entre os sentidos dela.",
        "- O validador não confere se a frase usa o sentido certo; isso fica com os juízes e a leitura.",
        "- `suspeito`: reprovada pelos juízes (`suspeitas.jsonl`); fica no grafo, mas não aparece na consulta nem no app.",
        f"- Frases repetidas: {len(shared)} textos servem a mais de um sentido ({sum(shared)} itens).", "",
        f"## Cenas: {n_scenes}, com {sum(r['n'] for r in items)} itens", "",
        "| Status | Itens |", "|---|---|", *[f"| `{r['s']}` | {r['n']} |" for r in items], "",
        f"## Palavras e sentidos novos: {n_new}", "",
        f"Sentidos com `source = llm` (`lexico_extra.jsonl`), com nível estimado. {n_created} são de palavras que o "
        f"WordNet não tem; os outros {n_new - n_created} são sentidos novos de palavras que ele já tinha.", "",
        *[f.read_text(encoding="utf-8") for f in (AUDIT_RESULT, READING, FINAL_READING) if f.exists()],
    ]), encoding="utf-8")
    if AUDIT.exists():
        return
    rng = random.Random(42)
    groups = [("A. Tradução da palavra marcada como divergente", [r for r in rows if r["x"].get("pt_status") == "pt_divergente"]),
              ("B. Aprovados em geral", [r for r in rows if r["x"]["status"] == "aprovado" and r["x"].get("pt_status") != "pt_divergente"])]
    lines = ["# Fase 2: auditoria manual", "",
             "Anote depois de cada item, após `->`: `ok`, `pt` (tradução da palavra errada), `sentido` "
             "(a frase usa outro sentido) ou `portugues` (tradução da frase ruim). Pode combinar.", ""]
    for title, pool in groups:
        lines += [f"## {title} (50 de {len(pool)})", ""]
        for n, r in enumerate(rng.sample(pool, min(50, len(pool))), 1):
            x = r["x"]
            lines += [f"{n}. **{r['lemma']}**: {r['definition']}",
                      f"   [{x['word_pt']}] {x['text']} / {x['pt']} -> ", ""]
    AUDIT.write_text("\n".join(lines), encoding="utf-8")
