"""Geração das frases de exemplo da Fase 2 (specs/DEFINE.md, R9, R10 e R12).
O LLM roda no Kaggle e o Neo4j é local, então há duas etapas: exportar o arquivo de GPU e carregar o resultado."""
import hashlib
import json
import random
import uuid
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import NamedTuple

from lexicity import validate

PILOT = Path(__file__).resolve().parent.parent / "pilot"
BUILD = PILOT.parent / "data" / "kaggle_generate.py"
REPORT = PILOT.parent / "eval" / "fase2_validacao.md"
AUDIT = REPORT.with_name("fase2_auditoria.md")
AUDIT_RESULT = REPORT.with_name("fase2_auditoria_resultado.md")  # escrito à mão, entra no relatório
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

Q_TARGETS = """
MATCH (w:Word {lang: 'en'})-[:HAS_SENSE]->(s:Sense)-[:IN_SYNSET]->(y:Synset)
WHERE any(l IN s.cefr WHERE l <= 'B1')
RETURN s.id AS sense_id, w.lemma AS lemma, y.pos AS pos, y.definition AS definition, s.cefr AS cefr
ORDER BY s.id
"""
# Sentidos com nível (na prática, B2 a C2) ou usados numa cena que ainda não têm frase.
Q_MISSING = """
MATCH (w:Word {lang: 'en'})-[:HAS_SENSE]->(s:Sense)-[:IN_SYNSET]->(y:Synset)
WHERE (size(s.cefr) > 0 OR EXISTS { (s)<-[:OF_SENSE]-(i:SceneItem) WHERE i.status IN ['aprovado', 'sem_nivel'] })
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
MATCH (w:Word)-[:HAS_SENSE]->(s:Sense)<-[:ILLUSTRATES]-(x:Example {prompt_version: $version})
MATCH (s)-[:IN_SYNSET]->(y:Synset)
RETURN x {.*} AS x, w.lemma AS lemma, y.definition AS definition ORDER BY x.id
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


def build_script(items: list[dict], models: dict, path: Path, task: Task = EXAMPLE) -> None:
    """Monta o arquivo único que sobe para o Kaggle: prompt, itens e modelos à frente do código de GPU."""
    header = (f"PROMPT = {(PILOT / task.prompt).read_text(encoding='utf-8')!r}\n"
              f"PROMPT_VERSION = {prompt_version(task)!r}\nTEMPERATURE = {task.temperature}\nMAX_TOKENS = {task.max_tokens}\n"
              f"SCHEMA = {task.schema!r}\nMODELS = {models!r}\nITEMS = {items!r}\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(header + (PILOT / "kaggle_body.py").read_text(encoding="utf-8"), encoding="utf-8")


def _row(driver, item: dict, defaults: dict) -> dict:
    """Valida um item gerado e o transforma no nó Example; reprovado também é gravado, com o motivo."""
    props = {k: item.get(k, v) for k, v in defaults.items()}
    if all(isinstance(item.get(k), str) for k in ("text", "pt", "word_pt")):
        props |= {k: item[k] for k in ("text", "pt", "word_pt")}
        props |= validate.example(driver, item["sense_id"], item["text"])
        props["pt_status"] = validate.pt_status(driver, item["sense_id"], item["word_pt"])
        props["pt_fora_da_frase"] = validate.pt_outside(item["word_pt"], item["pt"])
    else:
        props |= {"status": "reprovado", "motivo": "json_invalido", "raw": str(item.get("raw", ""))}
    key = f"{item['sense_id']}|{props['model']}|{props['prompt_version']}"
    return {"sense_id": item["sense_id"], "id": key, "props": props}


def load(driver, path: Path) -> int:
    """Valida e grava um .jsonl gerado (R10); MERGE pelo sentido, modelo e prompt permite recarregar.
    Os campos de proveniência vêm de cada item; o nome do arquivo e a hora atual são só o reserva."""
    defaults = {"model": path.stem, "model_revision": None, "prompt_version": prompt_version(),
                "run_id": str(uuid.uuid4()), "at": datetime.now(timezone.utc).isoformat()}
    items = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    driver.execute_query(Q_CONSTRAINT)
    written = 0
    for i in range(0, len(items), CHUNK):
        rows = [_row(driver, item, defaults) for item in items[i : i + CHUNK]]
        written += driver.execute_query(Q_EXAMPLES, rows=rows).records[0]["n"]
        print(f"[{datetime.now():%H:%M:%S}] {written}/{len(items)} itens gravados", flush=True)
    return written


def report(driver) -> None:
    """Grava as taxas de cada status (R11) e sorteia os itens da auditoria manual.
    A auditoria não é sobrescrita se já existir, porque recebe anotações à mão."""
    rows = [r.data() for r in driver.execute_query(Q_ALL, version=prompt_version(), routing_="r").records]
    total = len(rows)

    def table(title, key):
        counts = Counter(r["x"].get(key) for r in rows if r["x"].get(key))
        return [f"| {title} | Itens | % |", "|---|---|---|",
                *[f"| `{k}` | {n} | {100 * n / total:.1f}% |" for k, n in counts.most_common()], ""]

    above = [r["x"]["acima_do_nivel"] for r in rows if "acima_do_nivel" in r["x"]]
    first = rows[0]["x"]
    texts = Counter(r["x"]["text"] for r in rows if "text" in r["x"])
    shared = [n for n in texts.values() if n > 1]
    result = [AUDIT_RESULT.read_text(encoding="utf-8")] if AUDIT_RESULT.exists() else []
    REPORT.write_text("\n".join([
        "# Fase 2: validação das frases geradas", "",
        f"Gerado por `lexicity generate report`. {total} itens, modelo `{first['model']}`, "
        f"revisão `{first['model_revision']}`, prompt `{first['prompt_version']}`.", "",
        *table("Frase", "status"), *table("Motivo da reprovação", "motivo"), *table("Tradução da palavra", "pt_status"),
        f"Frases repetidas: {len(shared)} textos servem a mais de um sentido ({sum(shared)} itens).", "",
        f"Fração média de palavras acima do nível: {100 * sum(above) / len(above):.1f}%. Superestima: o nível de cada "
        "palavra é o menor entre os sentidos dela, sem saber qual a frase usou.", "",
        "`pt_divergente` não é erro comprovado (o PT do grafo é incompleto); a taxa corrigida sai da auditoria "
        f"em `{AUDIT.name}`. O validador não confere se a frase usa o sentido certo.", "",
        *result,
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
