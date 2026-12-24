"""Sorteia 100 sentidos A1-B1 (semente 42) e monta o arquivo único que sobe para o Kaggle.
Existe para que os três geradores do piloto recebam exatamente os mesmos itens e o mesmo prompt."""
import json
import random
from pathlib import Path

from lexicity import cli, generate

HERE = Path(__file__).parent
MODELS = {"qwen3.5-9b-q8": ("unsloth/Qwen3.5-9B-GGUF", "Qwen3.5-9B-Q8_0.gguf", "main"), **generate.GEMMA}

with cli.driver() as d:
    rows = generate.targets(d)
sample = random.Random(42).sample(rows, 100)
(HERE / "out/senses.jsonl").write_text("".join(json.dumps(r) + "\n" for r in sample), encoding="utf-8")
generate.build_script(generate.example_items(sample), MODELS, HERE / "out/kaggle_pilot.py")
print(len(rows), "sentidos A1-B1; amostra de", len(sample))
