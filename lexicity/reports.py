"""Reportes de frase mandados pelo app: baixa da Upstash e esconde os que passarem pela revisão à mão.
Existe porque qualquer visitante pode reportar, então nada é escondido automaticamente."""
import json
import os
import urllib.request
from pathlib import Path

from lexicity import generate, judge

FILE = generate.BUILD.with_name("reportes.jsonl")  # fora do git; apague as linhas que não procedem antes do --mark
KEY = "lex:reportes"


def _parse(line: str) -> dict | None:
    """Um reporte bem formado, ou None; existe porque o conteúdo vem de visitante anônimo."""
    try:
        item = json.loads(line)
    except (TypeError, ValueError):
        return None
    if not isinstance(item, dict) or not all(isinstance(item.get(k), str) and item[k] for k in ("sense_id", "text")):
        return None
    return {k: item.get(k) for k in ("sense_id", "text", "motivo", "at")}


def _upstash(command: str):
    """Um comando na API REST da Upstash; existe para baixar e depois esvaziar a lista com o mesmo acesso."""
    req = urllib.request.Request(f"{os.environ['KV_REST_API_URL'].rstrip('/')}/{command}",
                                 headers={"Authorization": f"Bearer {os.environ['KV_REST_API_TOKEN']}"})
    with urllib.request.urlopen(req, timeout=60) as reply:
        return json.load(reply)["result"]


def fetch(path: Path = FILE) -> int:
    """Acrescenta os reportes novos ao arquivo que será revisado à mão e os tira da lista, que tem teto."""
    raw = _upstash(f"lrange/{KEY}/0/-1")
    items = [r for r in map(_parse, raw) if r]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in items))
    if raw:  # os novos entram na frente da lista, então os baixados são os últimos
        _upstash(f"ltrim/{KEY}/0/-{len(raw) + 1}")
    return len(items)


def mark(driver, path: Path = FILE) -> int:
    """Esconde as frases dos reportes que restaram no arquivo, no mesmo formato dos juízes."""
    items = filter(None, map(_parse, path.read_text(encoding="utf-8").splitlines()))
    rows = [{"sense_id": s, "text": t, "rodada": 0, "avisos": ["reporte"]}  # rodada 0 fica fora da regeneração
            for s, t in dict.fromkeys((r["sense_id"], r["text"]) for r in items)]
    hidden = judge.hide_rows(driver, rows, "reporte")
    path.unlink()  # o que foi escondido já está em suspeitas.jsonl; o próximo download começa limpo
    return hidden
