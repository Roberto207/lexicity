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

## Resultado da auditoria

Feita em 2026-12-23. O Claude leu os 100 itens sorteados (`fase2_auditoria.md`) e marcou 7 (`fase2_auditoria_claude.md`). Roberto anotou os primeiros da seção A, conferiu os 7 marcados e concluiu que **nenhum é erro grave**. É um desvio do R11, que pede auditoria manual de 50 itens: os demais não foram conferidos um a um por uma pessoa.

| Medida | Resultado |
|---|---|
| `pt_divergente` com a tradução realmente errada | 0 de 50; taxa corrigida próxima de 0% |
| Frases marcadas pelo Claude como sentido diferente da definição | 5 de 100 (A17, A41, B11, B19, B48), nenhuma grave para Roberto |

Com 0 erros em 50, a taxa real de tradução errada entre os divergentes pode ser de até cerca de 6% (intervalo de 95%), o que seria cerca de 1% do total. A divergência vem quase toda do PT do grafo, curto ou estranho (`unpack` só tem `sacar`; `confused`, `perplexo`).
