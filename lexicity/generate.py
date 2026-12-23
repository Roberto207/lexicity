"""Geração das frases de exemplo da Fase 2 (specs/DEFINE.md, R9, R10 e R12).
O LLM roda no Kaggle e o Neo4j é local, então há duas etapas: exportar o arquivo de GPU e carregar o resultado."""
import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from lexicity import validate

PILOT = Path(__file__).resolve().parent.parent / "pilot"
BUILD = PILOT.parent / "data" / "kaggle_generate.py"
CHUNK = 200  # itens por gravação: uma carga interrompida mantém o que já validou
# Nome -> (repositório, arquivo, commit no Hugging Face). O commit fixo mantém os pesos reproduzíveis.
GEMMA = {"gemma-4-12b-q8": ("unsloth/gemma-4-12b-it-GGUF", "gemma-4-12b-it-Q8_0.gguf",
                            "fc034cfff751157913579611efad8462ac1be606")}

Q_TARGETS = """
MATCH (w:Word {lang: 'en'})-[:HAS_SENSE]->(s:Sense)-[:IN_SYNSET]->(y:Synset)
WHERE any(l IN s.cefr WHERE l <= 'B1')
RETURN s.id AS sense_id, w.lemma AS lemma, y.pos AS pos, y.definition AS definition, s.cefr AS cefr
ORDER BY s.id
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


def prompt_version() -> str:
    """Identifica o texto do prompt que gerou um item (R10), para saber o que refazer se ele mudar."""
    return hashlib.sha256((PILOT / "prompt.txt").read_text(encoding="utf-8").encode()).hexdigest()[:12]


def targets(driver) -> list[dict]:
    """Sentidos A1 a B1, os que recebem frase (R9); o nível mandado ao LLM é o mais baixo do sentido."""
    rows = [r.data() for r in driver.execute_query(Q_TARGETS, routing_="r").records]
    for r in rows:
        r["cefr"] = min(r["cefr"])
    return rows


def build_script(senses: list[dict], models: dict, path: Path) -> None:
    """Monta o arquivo único que sobe para o Kaggle: prompt, itens e modelos à frente do código de GPU."""
    header = (f"PROMPT = {(PILOT / 'prompt.txt').read_text(encoding='utf-8')!r}\n"
              f"PROMPT_VERSION = {prompt_version()!r}\nMODELS = {models!r}\nSENSES = {senses!r}\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(header + (PILOT / "kaggle_body.py").read_text(encoding="utf-8"), encoding="utf-8")


def _row(driver, item: dict, defaults: dict) -> dict:
    """Valida um item gerado e o transforma no nó Example; reprovado também é gravado, com o motivo."""
    props = {k: item.get(k, v) for k, v in defaults.items()}
    if all(isinstance(item.get(k), str) for k in ("text", "pt", "word_pt")):
        props |= {k: item[k] for k in ("text", "pt", "word_pt")}
        props |= validate.example(driver, item["sense_id"], item["text"])
        props["pt_status"] = validate.pt_status(driver, item["sense_id"], item["word_pt"])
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
