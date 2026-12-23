# Fase 2: leitura humana às cegas do piloto

Leitura de Roberto em 2026-12-23: 30 sentidos, três geradores por sentido, sem saber qual era qual (90 itens). As anotações estão em `pilot/out/leitura.md`.

| Itens com problema, em 30 | Gemma 4 12B | Qwen3.5-9B | Sonnet |
|---|---|---|---|
| Total | **2** | **6** | 2 |
| Quais | 3, 8 | 2, 5, 11, 12, 16, 30 | 7, 16 |

"Problema" é nota médio, indefinido, ruim ou muito ruim. Os itens 5 (tradução sem "perigosamente"), 11 ("um metro" no lugar de "cem centímetros"), 16 ("cacho" no lugar de "cachorro", já na saída do modelo) e 30 (sentido trocado) passaram por uma revisão posterior do Claude, **não cega**, decidida caso a caso por Roberto.

**Decisão: Gemma 4 12B.** Com 30 itens a diferença ainda pode ser acaso; ela vai na mesma direção das métricas automáticas (`fase2_piloto.md`).

**Prompt de frases mantido.** O DEFINE pede `/prompt-engineering` antes do lote. Desvio: o Gemma não teve erro grave na leitura (os dois problemas são de estilo), então o piloto de 100 itens vale como o teste desse prompt. O prompt de cenas, que ainda não existe, segue a regra.
