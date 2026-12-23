"""Sorteia 100 sentidos A1-B1 (semente 42) e monta o arquivo único que sobe para o Kaggle.
Existe para que os três geradores do piloto recebam exatamente os mesmos itens e o mesmo prompt."""
import json
import random
from pathlib import Path

from lexicity import cli

HERE = Path(__file__).parent
QUERY = """
MATCH (w:Word {lang: 'en'})-[:HAS_SENSE]->(s:Sense)-[:IN_SYNSET]->(y:Synset)
WHERE any(l IN s.cefr WHERE l <= 'B1')
RETURN s.id AS sense_id, w.lemma AS lemma, y.pos AS pos, y.definition AS definition, s.cefr AS cefr
ORDER BY s.id
"""

with cli.driver() as d:
    rows = [r.data() for r in d.execute_query(QUERY, routing_="r").records]
sample = random.Random(42).sample(rows, 100)
for r in sample:
    r["cefr"] = min(r["cefr"])
(HERE / "out/senses.jsonl").write_text("".join(json.dumps(r) + "\n" for r in sample), encoding="utf-8")
header = f"PROMPT = {(HERE / 'prompt.txt').read_text()!r}\nSENSES = {sample!r}\n"
(HERE / "out/kaggle_pilot.py").write_text(header + (HERE / "kaggle_body.py").read_text(), encoding="utf-8")
print(len(rows), "sentidos A1-B1; amostra de", len(sample))
