# Fase 2: piloto de geração (100 sentidos A1 a B1, semente 42)

| Modelo | Aprovadas | Sem o lema | Longas | JSON inválido | PT ok | PT divergente | PT ausente no grafo | Acima do nível | Tokens/s |
|---|---|---|---|---|---|---|---|---|---|
| gemma-4-12b-q8 | 99 | 1 | 0 | 0 | 72 | 14 | 14 | 14.2% | 27.5 |
| qwen3.5-9b-q8 | 99 | 1 | 0 | 0 | 67 | 19 | 14 | 17.2% | 33.9 |
| sonnet | 100 | 0 | 0 | 0 | 72 | 14 | 14 | 12.5% | - |
