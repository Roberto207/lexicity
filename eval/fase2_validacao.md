# Fase 2: validação das frases geradas

Gerado por `lexicity generate report`. 4032 itens, modelo `gemma-4-12b-q8`, revisão `fc034cfff751157913579611efad8462ac1be606`, prompt `e8b1da76fb8d`.

| Frase | Itens | % |
|---|---|---|
| `aprovado` | 4001 | 99.2% |
| `reprovado` | 31 | 0.8% |

| Motivo da reprovação | Itens | % |
|---|---|---|
| `sem_o_lema` | 31 | 0.8% |

| Tradução da palavra | Itens | % |
|---|---|---|
| `pt_ok` | 2604 | 64.6% |
| `pt_ausente_no_grafo` | 741 | 18.4% |
| `pt_divergente` | 687 | 17.0% |

Frases repetidas: 170 textos servem a mais de um sentido (368 itens).

Fração média de palavras acima do nível: 14.5%. Superestima: o nível de cada palavra é o menor entre os sentidos dela, sem saber qual a frase usou.

`pt_divergente` não é erro comprovado (o PT do grafo é incompleto); a taxa corrigida sai da auditoria em `fase2_auditoria.md`. O validador não confere se a frase usa o sentido certo.
